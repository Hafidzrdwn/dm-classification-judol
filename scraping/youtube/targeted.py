"""Targeted collection: probe many candidate videos, then harvest judol-heavy ones."""

from collections.abc import Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass, field
from typing import Any

from scraping.youtube.pengaturan import SCHEMA, TARGETED
from scraping.youtube.api_retry import CommentsUnavailableError, QuotaTracker
from scraping.youtube.collector import merge_and_save_csv, run_comment_collection
from scraping.youtube.judol_probe import ProbeSummary, passes_threshold, summarize_comments
from scraping.youtube.targeted_state import (
    TargetedCheckpoint,
    TargetedPaths,
    apply_video_statistics,
    known_video_ids,
    load_table,
    load_targeted_checkpoint,
    track_progress,
)
from scraping.youtube.targeted_selection import (
    pick_probe_targets,
    rank_channels_for_expansion,
    select_harvest_targets,
)
from scraping.youtube.video_catalog import fetch_video_statistics, list_channel_uploads
from scraping.youtube.video_discovery import (
    SearchFilters,
    discover_videos,
    iter_category_queries,
)
from scraping.youtube.youtube_client import fetch_comments, utc_now_iso
from scraping.file_io import write_csv
from scraping.file_io import get_logger

logger = get_logger(__name__)

_CANDIDATE_FIELDS_IN_PROBE = tuple(
    column
    for column in SCHEMA.video_probe_columns
    if column in SCHEMA.candidate_video_columns
)


@dataclass(frozen=True)
class TargetedRunOptions:
    """Per-run limits for the targeted probe-then-harvest workflow."""

    per_query: int = TARGETED.per_query
    filters: SearchFilters = field(default_factory=SearchFilters)
    expand_top_channels: int = TARGETED.expand_top_channels
    max_probe_videos: int = TARGETED.max_probe_videos
    max_harvest_videos: int = TARGETED.max_harvest_videos
    max_comments_per_video: int = TARGETED.max_comments_per_video


@dataclass(frozen=True)
class TargetedRunSummary:
    """Counts reported after a targeted run."""

    candidates_added: int
    videos_probed: int
    videos_queued: int
    comments_added: int


@dataclass
class _RunContext:
    """Shared handles for one targeted run, keeping stage signatures short."""

    service: Any
    salt: str
    options: TargetedRunOptions
    paths: TargetedPaths
    checkpoint: TargetedCheckpoint
    tracker: QuotaTracker

    def progress(self) -> AbstractContextManager[None]:
        """Return a block that books quota usage and saves the checkpoint."""
        return track_progress(self.checkpoint, self.paths.checkpoint, self.tracker)


def collect_search_candidates(
    ctx: _RunContext, queries: dict[str, Sequence[str]]
) -> int:
    """Run each query once per filter set and store new candidate videos."""
    signature = ctx.options.filters.signature()
    added = 0
    for category, query in iter_category_queries(queries):
        key = f"{category}::{query}::{signature}"
        if key in ctx.checkpoint.completed_searches:
            continue
        with ctx.progress():
            rows = discover_videos(
                [(category, query)],
                ctx.options.per_query,
                service=ctx.service,
                tracker=ctx.tracker,
                filters=ctx.options.filters,
            )
            added += merge_and_save_csv(
                ctx.paths.candidates,
                rows,
                SCHEMA.video_id,
                SCHEMA.candidate_video_columns,
            )
            ctx.checkpoint.completed_searches.append(key)
    return added


def enrich_candidate_statistics(ctx: _RunContext) -> int:
    """Fetch view and comment counts for candidates that have none yet."""
    candidates = load_table(ctx.paths.candidates, SCHEMA.candidate_video_columns)
    pending_ids = candidates.loc[candidates["comment_count"].isna(), "video_id"]
    if pending_ids.empty:
        return 0
    with ctx.progress():
        stats = fetch_video_statistics(
            ctx.service, pending_ids.tolist(), tracker=ctx.tracker
        )
    write_csv(apply_video_statistics(candidates, stats), ctx.paths.candidates)
    return len(pending_ids)


def _pending_probe_targets(ctx: _RunContext, limit: int) -> list[dict[str, Any]]:
    """Load candidates and skip videos already probed or queued."""
    candidates = load_table(ctx.paths.candidates, SCHEMA.candidate_video_columns)
    probes = load_table(ctx.paths.probes, SCHEMA.video_probe_columns)
    excluded = set(probes["video_id"]) | known_video_ids(ctx.paths.videos)
    return pick_probe_targets(candidates, excluded, TARGETED.min_comment_count, limit)


def _build_probe_row(
    video: dict[str, Any], summary: ProbeSummary, status: str
) -> dict[str, Any]:
    """Combine candidate metadata with indicator counts into one probe record."""
    return {
        **{key: video.get(key) for key in _CANDIDATE_FIELDS_IN_PROBE},
        "probe_status": status,
        "probed_count": summary.probed_count,
        "flagged_count": summary.flagged_count,
        "brand_hit_count": summary.brand_hit_count,
        "math_alnum_count": summary.math_alnum_count,
        "probe_score": round(summary.score, 4),
        "passed_threshold": passes_threshold(summary),
        "probed_at": utc_now_iso(),
    }


def _probe_one(ctx: _RunContext, video: dict[str, Any]) -> dict[str, Any]:
    """Score one page of recent comments; the comments themselves are discarded."""
    try:
        rows = fetch_comments(
            str(video["video_id"]),
            max_comments=TARGETED.probe_page_size,
            service=ctx.service,
            author_hash_salt=ctx.salt,
            tracker=ctx.tracker,
            fetch_remaining_replies=False,
            raise_on_disabled=True,
        )
        status = "ok"
    except CommentsUnavailableError:
        rows, status = [], "unavailable"
    summary = summarize_comments(row["text_original"] for row in rows)
    return _build_probe_row(video, summary, status)


def probe_candidates(ctx: _RunContext, limit: int) -> int:
    """Probe pending candidates and append each result to the probes file."""
    targets = _pending_probe_targets(ctx, limit)
    for index, video in enumerate(targets, start=1):
        with ctx.progress():
            row = _probe_one(ctx, video)
            merge_and_save_csv(
                ctx.paths.probes, [row], SCHEMA.video_id, SCHEMA.video_probe_columns
            )
        logger.info(
            "Probed %d/%d %s: score=%.3f flagged=%d",
            index,
            len(targets),
            row["video_id"],
            row["probe_score"],
            row["flagged_count"],
        )
    return len(targets)


def _expand_one_channel(ctx: _RunContext, channel_id: str, category: str) -> int:
    """Add a channel's recent uploads to the candidate pool."""
    try:
        rows = list_channel_uploads(
            ctx.service,
            channel_id,
            category,
            TARGETED.uploads_per_channel,
            tracker=ctx.tracker,
        )
    except (CommentsUnavailableError, ValueError) as error:
        logger.warning("Skipping channel %s expansion: %s", channel_id, error)
        return 0
    return merge_and_save_csv(
        ctx.paths.candidates, rows, SCHEMA.video_id, SCHEMA.candidate_video_columns
    )


def expand_top_channels(ctx: _RunContext) -> int:
    """Pull more videos from channels whose probed videos were judol-heavy."""
    probes = load_table(ctx.paths.probes, SCHEMA.video_probe_columns)
    channels = rank_channels_for_expansion(
        probes,
        set(ctx.checkpoint.expanded_channel_ids),
        ctx.options.expand_top_channels,
    )
    added = 0
    for channel_id, category in channels:
        with ctx.progress():
            added += _expand_one_channel(ctx, channel_id, str(category))
            ctx.checkpoint.expanded_channel_ids.append(channel_id)
    logger.info("Expanded %d channels into %d new candidates", len(channels), added)
    return added


def queue_harvest_targets(ctx: _RunContext) -> int:
    """Append selected videos, best first, to the raw videos file for harvesting."""
    probes = load_table(ctx.paths.probes, SCHEMA.video_probe_columns)
    selected = select_harvest_targets(
        probes, known_video_ids(ctx.paths.videos), ctx.options.max_harvest_videos
    )
    candidates = load_table(ctx.paths.candidates, SCHEMA.candidate_video_columns)
    rows = selected[["video_id"]].merge(candidates, on="video_id", how="inner")
    return merge_and_save_csv(
        ctx.paths.videos,
        rows.to_dict(orient="records"),
        SCHEMA.video_id,
        SCHEMA.raw_video_columns,
    )


def _enrich_and_probe(ctx: _RunContext, limit: int) -> int:
    """Fill statistics for new candidates, then probe up to limit videos."""
    enrich_candidate_statistics(ctx)
    return probe_candidates(ctx, limit)


def run_targeted_collection(
    service: Any,
    author_hash_salt: str,
    queries: dict[str, Sequence[str]],
    options: TargetedRunOptions = TargetedRunOptions(),
    *,
    paths: TargetedPaths = TargetedPaths(),
    tracker: QuotaTracker | None = None,
) -> TargetedRunSummary:
    """Search, probe, expand channels, re-probe, then harvest queued videos."""
    checkpoint = load_targeted_checkpoint(paths.checkpoint)
    active_tracker = tracker or QuotaTracker()
    ctx = _RunContext(
        service, author_hash_salt, options, paths, checkpoint, active_tracker
    )
    added = collect_search_candidates(ctx, queries)
    probed = _enrich_and_probe(ctx, options.max_probe_videos)
    added += expand_top_channels(ctx)
    probed += _enrich_and_probe(ctx, options.max_probe_videos - probed)
    queued = queue_harvest_targets(ctx)
    harvested = run_comment_collection(
        service,
        author_hash_salt,
        options.max_comments_per_video,
        videos_path=paths.videos,
        comments_path=paths.comments,
        checkpoint_path=paths.main_checkpoint,
        tracker=active_tracker,
    )
    return TargetedRunSummary(added, probed, queued, harvested)
