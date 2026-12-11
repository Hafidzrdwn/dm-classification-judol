"""Checkpoint management, credential loading, and incremental CSV persistence."""

import os
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv

from scraping.youtube.pengaturan import PATHS, SCHEMA, SCRAPING
from scraping.youtube.youtube_client import (
    CommentsUnavailableError,
    QuotaExceededError,
    QuotaTracker,
    discover_videos,
    fetch_comments,
    utc_now_iso,
)
from scraping.file_io import read_csv, read_json, write_csv, write_json
from scraping.file_io import get_logger

logger = get_logger(__name__)

_PLACEHOLDER_PREFIXES = ("your_", "replace_with_")


@dataclass(frozen=True)
class ScrapingCredentials:
    """Validated secrets loaded from .env for YouTube scraping and hashing."""

    api_key: str
    author_hash_salt: str


@dataclass
class ScrapeCheckpoint:
    """Persistent state allowing interrupted scraping runs to resume safely."""

    completed_queries: list[str] = field(default_factory=list)
    completed_video_ids: list[str] = field(default_factory=list)
    skipped_video_ids: list[str] = field(default_factory=list)
    quota_used_total: int = 0
    last_run_at: str = ""


def load_scraping_credentials(env_path: Path | None = None) -> ScrapingCredentials:
    """Load and validate YOUTUBE_API_KEY and AUTHOR_HASH_SALT from .env."""
    load_dotenv(dotenv_path=env_path, override=False)
    api_key = (os.getenv(SCRAPING.env_api_key_var) or "").strip()
    salt = (os.getenv(SCRAPING.env_salt_var) or "").strip()
    if not api_key or api_key.startswith(_PLACEHOLDER_PREFIXES):
        raise ValueError(f"Missing valid {SCRAPING.env_api_key_var} in environment.")
    if not salt or salt.startswith(_PLACEHOLDER_PREFIXES):
        raise ValueError(f"Missing valid {SCRAPING.env_salt_var} in environment.")
    return ScrapingCredentials(api_key=api_key, author_hash_salt=salt)


def load_checkpoint(path: Path = PATHS.scrape_checkpoint_json) -> ScrapeCheckpoint:
    """Load scraping checkpoint state or return an empty checkpoint if none exists."""
    if not path.exists():
        return ScrapeCheckpoint()
    raw = read_json(path)
    return ScrapeCheckpoint(
        completed_queries=list(raw.get("completed_queries", [])),
        completed_video_ids=list(raw.get("completed_video_ids", [])),
        skipped_video_ids=list(raw.get("skipped_video_ids", [])),
        quota_used_total=int(raw.get("quota_used_total", 0)),
        last_run_at=str(raw.get("last_run_at", "")),
    )


def save_checkpoint(
    checkpoint: ScrapeCheckpoint,
    path: Path = PATHS.scrape_checkpoint_json,
) -> Path:
    """Persist checkpoint state to JSON on disk."""
    checkpoint.last_run_at = utc_now_iso()
    return write_json(asdict(checkpoint), path)


def _record_quota_and_save(
    checkpoint: ScrapeCheckpoint,
    checkpoint_path: Path,
    tracker: QuotaTracker,
    prev_used: int,
) -> None:
    """Update cumulative quota delta on the checkpoint and flush to disk."""
    checkpoint.quota_used_total += tracker.used - prev_used
    save_checkpoint(checkpoint, checkpoint_path)


def merge_and_save_csv(
    csv_path: Path,
    new_rows: list[dict[str, Any]],
    key_col: str,
    columns: tuple[str, ...],
) -> int:
    """Append unseen records to a raw CSV without altering previously saved rows."""
    if not new_rows:
        return 0
    new_df = pd.DataFrame(new_rows).drop_duplicates(subset=[key_col], keep="first")
    if csv_path.exists():
        existing_df = read_csv(csv_path, dtype={key_col: str})
        existing_keys = set(existing_df[key_col].astype(str))
        unseen_df = new_df[~new_df[key_col].astype(str).isin(existing_keys)]
        combined_df = pd.concat([existing_df, unseen_df], ignore_index=True)
        added_count = len(unseen_df)
    else:
        combined_df = new_df
        added_count = len(new_df)
    write_csv(combined_df.reindex(columns=list(columns)), csv_path)
    return added_count


def _process_single_query(
    service: Any,
    category: str,
    query: str,
    per_query: int,
    videos_path: Path,
    checkpoint_path: Path,
    checkpoint: ScrapeCheckpoint,
    tracker: QuotaTracker,
) -> int:
    """Discover videos for one query and update the checkpoint."""
    prev_used = tracker.used
    try:
        rows = discover_videos(
            [(category, query)], per_query=per_query, service=service, tracker=tracker
        )
    except QuotaExceededError:
        _record_quota_and_save(checkpoint, checkpoint_path, tracker, prev_used)
        logger.error("Quota exhausted during discovery; checkpoint saved.")
        raise
    added = merge_and_save_csv(
        videos_path, rows, SCHEMA.video_id, SCHEMA.raw_video_columns
    )
    checkpoint.completed_queries.append(f"{category}::{query}")
    _record_quota_and_save(checkpoint, checkpoint_path, tracker, prev_used)
    return added


def _normalize_query_pairs(
    queries: dict[str, Sequence[str]] | Sequence[tuple[str, str]],
) -> list[tuple[str, str]]:
    """Convert mapping or tuple queries into a flat (category, query) list."""
    if isinstance(queries, dict):
        return [(cat, q) for cat, q_list in queries.items() for q in q_list]
    return list(queries)


def run_discovery(
    service: Any,
    queries: dict[str, Sequence[str]] | Sequence[tuple[str, str]],
    per_query: int = SCRAPING.default_per_query,
    *,
    videos_path: Path = PATHS.raw_videos_csv,
    checkpoint_path: Path = PATHS.scrape_checkpoint_json,
    tracker: QuotaTracker | None = None,
) -> int:
    """Discover videos per query with checkpointing and return new videos added."""
    active_tracker = tracker or QuotaTracker()
    checkpoint = load_checkpoint(checkpoint_path)
    total_added = 0
    for category, query in _normalize_query_pairs(queries):
        if f"{category}::{query}" in checkpoint.completed_queries:
            continue
        total_added += _process_single_query(
            service,
            category,
            query,
            per_query,
            videos_path,
            checkpoint_path,
            checkpoint,
            active_tracker,
        )
    return total_added


def _load_video_targets(
    videos_path: Path, video_ids: Sequence[str] | None
) -> list[dict[str, str]]:
    """Load video metadata dicts either from explicit IDs or discovered videos CSV."""
    if video_ids:
        return [
            {"video_id": vid, "title": "", "channel_id": "", "category": "manual"}
            for vid in video_ids
        ]
    df = read_csv(videos_path, dtype={"video_id": str, "channel_id": str})
    return df.fillna("").to_dict(orient="records")


def _process_single_video(
    service: Any,
    video: dict[str, str],
    salt: str,
    max_comments: int,
    comments_path: Path,
    checkpoint_path: Path,
    checkpoint: ScrapeCheckpoint,
    tracker: QuotaTracker,
) -> int:
    """Scrape comments for one video, append new rows, and save checkpoint."""
    vid = str(video["video_id"])
    prev_used = tracker.used
    try:
        rows = fetch_comments(
            vid,
            max_comments=max_comments,
            service=service,
            author_hash_salt=salt,
            video_title=str(video.get("title", "")),
            video_channel_id=str(video.get("channel_id", "")),
            video_category=str(video.get("category", "")),
            tracker=tracker,
            raise_on_disabled=True,
        )
    except CommentsUnavailableError:
        checkpoint.skipped_video_ids.append(vid)
        _record_quota_and_save(checkpoint, checkpoint_path, tracker, prev_used)
        return 0
    except QuotaExceededError:
        _record_quota_and_save(checkpoint, checkpoint_path, tracker, prev_used)
        logger.error("Quota exhausted on video %s; checkpoint saved.", vid)
        raise
    added = merge_and_save_csv(
        comments_path, rows, SCHEMA.comment_id, SCHEMA.raw_comment_columns
    )
    checkpoint.completed_video_ids.append(vid)
    _record_quota_and_save(checkpoint, checkpoint_path, tracker, prev_used)
    return added


def run_comment_collection(
    service: Any,
    author_hash_salt: str,
    max_comments: int = SCRAPING.default_max_comments,
    *,
    videos_path: Path = PATHS.raw_videos_csv,
    comments_path: Path = PATHS.raw_comments_csv,
    checkpoint_path: Path = PATHS.scrape_checkpoint_json,
    video_ids: Sequence[str] | None = None,
    tracker: QuotaTracker | None = None,
) -> int:
    """Collect comments for pending videos with per-video checkpoints and resume."""
    active_tracker = tracker or QuotaTracker()
    checkpoint = load_checkpoint(checkpoint_path)
    done_ids = set(checkpoint.completed_video_ids) | set(checkpoint.skipped_video_ids)
    total_added = 0
    for video in _load_video_targets(videos_path, video_ids):
        if str(video["video_id"]) in done_ids:
            continue
        total_added += _process_single_video(
            service,
            video,
            author_hash_salt,
            max_comments,
            comments_path,
            checkpoint_path,
            checkpoint,
            active_tracker,
        )
    return total_added
