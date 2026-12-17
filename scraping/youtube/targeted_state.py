"""Persistent files and checkpoint state for targeted (probe then harvest) runs."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pandas as pd

from scraping.youtube.pengaturan import PATHS
from scraping.youtube.api_retry import QuotaTracker
from scraping.youtube.video_catalog import VideoStats
from scraping.youtube.youtube_client import utc_now_iso
from scraping.file_io import read_csv, read_json, write_json

_ID_DTYPES = {"video_id": str, "channel_id": str}


@dataclass(frozen=True)
class TargetedPaths:
    """Files read and written by a targeted scraping run."""

    candidates: Path = PATHS.targeted_candidates_csv
    probes: Path = PATHS.raw_video_probes_csv
    checkpoint: Path = PATHS.targeted_checkpoint_json
    videos: Path = PATHS.raw_videos_csv
    comments: Path = PATHS.raw_comments_csv
    main_checkpoint: Path = PATHS.scrape_checkpoint_json


@dataclass
class TargetedCheckpoint:
    """Progress of search and channel expansion, which are costly to repeat."""

    completed_searches: list[str] = field(default_factory=list)
    expanded_channel_ids: list[str] = field(default_factory=list)
    quota_used_total: int = 0
    last_run_at: str = ""


def load_targeted_checkpoint(path: Path) -> TargetedCheckpoint:
    """Load the targeted checkpoint or return an empty one if none exists."""
    if not path.exists():
        return TargetedCheckpoint()
    raw = read_json(path)
    return TargetedCheckpoint(
        completed_searches=list(raw.get("completed_searches", [])),
        expanded_channel_ids=list(raw.get("expanded_channel_ids", [])),
        quota_used_total=int(raw.get("quota_used_total", 0)),
        last_run_at=str(raw.get("last_run_at", "")),
    )


def save_targeted_checkpoint(checkpoint: TargetedCheckpoint, path: Path) -> Path:
    """Persist the targeted checkpoint to JSON."""
    checkpoint.last_run_at = utc_now_iso()
    return write_json(asdict(checkpoint), path)


@contextmanager
def track_progress(
    checkpoint: TargetedCheckpoint, path: Path, tracker: QuotaTracker
) -> Iterator[None]:
    """Record quota spent inside the block and save, even if quota runs out."""
    prev_used = tracker.used
    try:
        yield
    finally:
        checkpoint.quota_used_total += tracker.used - prev_used
        save_targeted_checkpoint(checkpoint, path)


def load_table(path: Path, columns: Sequence[str]) -> pd.DataFrame:
    """Load a CSV with string IDs, or an empty frame with the given columns."""
    if not path.exists():
        return pd.DataFrame(columns=list(columns))
    return read_csv(path, dtype=_ID_DTYPES)


def known_video_ids(videos_path: Path) -> set[str]:
    """Return IDs already queued in the raw videos file (harvested or pending)."""
    if not videos_path.exists():
        return set()
    return set(read_csv(videos_path, dtype=_ID_DTYPES)["video_id"])


def apply_video_statistics(
    candidates: pd.DataFrame, stats: dict[str, VideoStats]
) -> pd.DataFrame:
    """Fill missing counts; videos absent from videos.list get zero comments."""
    updated = candidates.copy()
    pending = updated["comment_count"].isna()
    for column in ("view_count", "comment_count"):
        updated.loc[pending, column] = updated.loc[pending, "video_id"].map(
            lambda video_id, col=column: stats.get(video_id, {}).get(col, 0)
        )
    return updated
