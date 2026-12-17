"""File locations and checkpoint state that let scraping runs resume safely."""

from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pandas as pd

from scraping.tiktok.pengaturan import PATHS
from scraping.tiktok.tiktok_parsing import utc_now_iso
from scraping.file_io import read_csv, read_json, write_json

_TEXT_DTYPES = {
    "video_id": str,
    "comment_id": str,
    "creator_hash": str,
    "video_desc": str,
}


@dataclass(frozen=True)
class ScrapePaths:
    """Files read and written by a scraping run."""

    candidates: Path = PATHS.candidates_csv
    probes: Path = PATHS.raw_video_probes_csv
    videos: Path = PATHS.raw_videos_csv
    comments: Path = PATHS.raw_comments_csv
    checkpoint: Path = PATHS.scrape_checkpoint_json


@dataclass
class ScrapeCheckpoint:
    """Discovery sources already listed, so reruns skip them."""

    completed_sources: list[str] = field(default_factory=list)
    last_run_at: str = ""


def load_checkpoint(path: Path) -> ScrapeCheckpoint:
    """Load the checkpoint or return an empty one if none exists."""
    if not path.exists():
        return ScrapeCheckpoint()
    raw = read_json(path)
    return ScrapeCheckpoint(
        completed_sources=list(raw.get("completed_sources", [])),
        last_run_at=str(raw.get("last_run_at", "")),
    )


def save_checkpoint(checkpoint: ScrapeCheckpoint, path: Path) -> Path:
    """Persist the checkpoint to JSON."""
    checkpoint.last_run_at = utc_now_iso()
    return write_json(asdict(checkpoint), path)


def load_table(path: Path, columns: Sequence[str]) -> pd.DataFrame:
    """Load a CSV with string IDs, or an empty frame with the given columns."""
    if not path.exists():
        return pd.DataFrame(columns=list(columns))
    return read_csv(path, dtype=_TEXT_DTYPES)


def processed_video_ids(probes_path: Path) -> set[str]:
    """Return IDs of videos whose comments were already read (probe row exists)."""
    if not probes_path.exists():
        return set()
    return set(read_csv(probes_path, dtype=_TEXT_DTYPES)["video_id"])


def pick_visit_targets(
    candidates: pd.DataFrame,
    excluded_ids: set[str],
    source_keys: Sequence[str],
    min_comments: int,
    limit: int,
) -> list[dict[str, object]]:
    """Pick unvisited candidates of this run's sources: source order, then busiest."""
    priority = {key: rank for rank, key in enumerate(source_keys)}
    ranked = candidates.assign(
        _priority=candidates["source"].map(priority),
        _comments=pd.to_numeric(candidates["comment_count"], errors="coerce"),
    )
    eligible = ranked[
        (ranked["_comments"] >= min_comments)
        & ~ranked["video_id"].isin(excluded_ids)
        & ranked["_priority"].notna()
    ]
    ordered = eligible.sort_values(["_priority", "_comments"], ascending=[True, False])
    ordered = ordered.drop(columns=["_priority", "_comments"]).fillna(
        {"video_desc": ""}
    )
    return ordered.head(max(limit, 0)).to_dict(orient="records")
