"""Discover TikTok videos, probe their comments for judol density, keep dense ones."""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.parse import quote

from scraping.tiktok.pengaturan import SCHEMA, TIKTOK
from scraping.tiktok.probe_video import ProbeSummary, passes_threshold, summarize_comments
from scraping.tiktok.scrape_state import (
    ScrapePaths,
    load_checkpoint,
    load_table,
    pick_visit_targets,
    processed_video_ids,
    save_checkpoint,
)
from scraping.tiktok.tiktok_browser import PageLoadError
from scraping.tiktok.tiktok_parsing import (
    has_more_comments,
    parse_comment_page,
    parse_video_items,
    utc_now_iso,
)
from scraping.file_io import append_new_rows
from scraping.file_io import get_logger

logger = get_logger(__name__)

Row = dict[str, Any]


class BrowserLike(Protocol):
    """Browser operations the collector needs; a fake can stand in for tests."""

    def collect_listing(self, url: str, marker: str, scrolls: int) -> list[Row]: ...

    def iter_comment_pages(self, video_id: str) -> Iterator[Row]: ...

    def pause(self) -> None: ...


@dataclass(frozen=True)
class Source:
    """One search query or hashtag page used to discover videos."""

    key: str
    category: str
    url: str
    marker: str


@dataclass(frozen=True)
class CollectionOptions:
    """Per-run limits for discovery and comment collection."""

    max_videos: int = TIKTOK.max_videos_per_run
    probe_comments: int = TIKTOK.probe_comment_count
    max_comments: int = TIKTOK.max_comments_per_video
    min_comment_count: int = TIKTOK.min_comment_count
    discovery_scrolls: int = TIKTOK.discovery_scrolls


@dataclass(frozen=True)
class RunSummary:
    """Counts reported after a scraping run."""

    candidates_added: int
    videos_visited: int
    videos_kept: int
    comments_added: int


def build_sources(
    queries: dict[str, tuple[str, ...]], hashtags: dict[str, tuple[str, ...]]
) -> list[Source]:
    """List every search query and hashtag as a discovery source."""
    sources = [
        Source(
            f"search:{term}",
            category,
            TIKTOK.search_url.format(query=quote(term)),
            TIKTOK.search_api_marker,
        )
        for category, terms in queries.items()
        for term in terms
    ]
    sources += [
        Source(
            f"hashtag:{tag}",
            category,
            TIKTOK.hashtag_url.format(tag=quote(tag)),
            TIKTOK.hashtag_api_marker,
        )
        for category, tags in hashtags.items()
        for tag in tags
    ]
    return sources


def run_discovery(
    browser: BrowserLike,
    sources: list[Source],
    salt: str,
    paths: ScrapePaths,
    scrolls: int,
) -> int:
    """Collect candidate videos per source; empty sources are retried next run."""
    checkpoint = load_checkpoint(paths.checkpoint)
    added = 0
    for source in sources:
        if source.key in checkpoint.completed_sources:
            continue
        bodies = browser.collect_listing(source.url, source.marker, scrolls)
        rows = parse_video_items(bodies, source.category, source.key, salt)
        if not rows:
            logger.warning("No videos captured for %s; will retry later.", source.key)
            continue
        new = append_new_rows(
            paths.candidates, rows, SCHEMA.video_id, SCHEMA.raw_video_columns
        )
        added += new
        checkpoint.completed_sources.append(source.key)
        save_checkpoint(checkpoint, paths.checkpoint)
        logger.info("%s: %d videos listed, %d new", source.key, len(rows), new)
        browser.pause()
    return added


def collect_video_comments(
    browser: BrowserLike, video: Row, salt: str, options: CollectionOptions
) -> tuple[list[Row], ProbeSummary]:
    """Read comments, stopping after the probe sample if the video is not dense."""
    rows: list[Row] = []
    summary: ProbeSummary | None = None
    for body in browser.iter_comment_pages(str(video["video_id"])):
        rows.extend(parse_comment_page(body, video, salt))
        if summary is None and len(rows) >= options.probe_comments:
            sample = rows[: options.probe_comments]
            summary = summarize_comments(row["text_original"] for row in sample)
            if not passes_threshold(summary):
                break
        if len(rows) >= options.max_comments or not has_more_comments(body):
            break
    if summary is None:
        summary = summarize_comments(row["text_original"] for row in rows)
    return rows[: options.max_comments], summary


def build_probe_row(video: Row, summary: ProbeSummary, passed: bool) -> Row:
    """Record how judol-dense a video's first comments were."""
    return {
        "video_id": video["video_id"],
        "video_category": video.get("video_category", ""),
        "source": video.get("source", ""),
        "comment_count": video.get("comment_count"),
        "probe_status": "ok" if summary.probed_count else "no_comments",
        "probed_count": summary.probed_count,
        "flagged_count": summary.flagged_count,
        "brand_hit_count": summary.brand_hit_count,
        "math_alnum_count": summary.math_alnum_count,
        "probe_score": round(summary.score, 4),
        "passed_threshold": passed,
        "probed_at": utc_now_iso(),
    }


def process_video(
    browser: BrowserLike,
    video: Row,
    salt: str,
    options: CollectionOptions,
    paths: ScrapePaths,
) -> tuple[bool, int]:
    """Probe one video; keep its comments only if it passes the threshold."""
    rows, summary = collect_video_comments(browser, video, salt, options)
    passed = passes_threshold(summary)
    added = 0
    if passed:
        video_row = {key: video.get(key) for key in SCHEMA.raw_video_columns}
        append_new_rows(
            paths.videos, [video_row], SCHEMA.video_id, SCHEMA.raw_video_columns
        )
        added = append_new_rows(
            paths.comments, rows, SCHEMA.comment_id, SCHEMA.raw_comment_columns
        )
    # The probe row is written last because it marks the video as processed.
    append_new_rows(
        paths.probes,
        [build_probe_row(video, summary, passed)],
        SCHEMA.video_id,
        SCHEMA.video_probe_columns,
    )
    logger.info(
        "Video %s: score=%.3f kept=%s comments_added=%d",
        video["video_id"],
        summary.score,
        passed,
        added,
    )
    return passed, added


def run_comment_collection(
    browser: BrowserLike,
    salt: str,
    source_keys: list[str],
    options: CollectionOptions,
    paths: ScrapePaths,
) -> tuple[int, int, int]:
    """Visit unprocessed candidates; return (visited, kept, comments added)."""
    candidates = load_table(paths.candidates, SCHEMA.raw_video_columns)
    targets = pick_visit_targets(
        candidates,
        processed_video_ids(paths.probes),
        source_keys,
        options.min_comment_count,
        options.max_videos,
    )
    visited = kept = comments_added = 0
    for video in targets:
        try:
            passed, added = process_video(browser, video, salt, options, paths)
        except PageLoadError as error:
            logger.warning("Skipping video for now: %s", error)
            continue
        visited += 1
        kept += int(passed)
        comments_added += added
        browser.pause()
    return visited, kept, comments_added


def run_scrape(
    browser: BrowserLike,
    salt: str,
    sources: list[Source],
    mode: str,
    options: CollectionOptions = CollectionOptions(),
    paths: ScrapePaths = ScrapePaths(),
) -> RunSummary:
    """Run discovery and/or comment collection according to the mode."""
    found = 0
    if mode in ("all", "discover"):
        found = run_discovery(browser, sources, salt, paths, options.discovery_scrolls)
    visited = kept = added = 0
    if mode in ("all", "comments"):
        source_keys = [source.key for source in sources]
        visited, kept, added = run_comment_collection(
            browser, salt, source_keys, options, paths
        )
    return RunSummary(found, visited, kept, added)
