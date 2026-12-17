"""Pure rules deciding which candidates to probe, expand, and harvest."""

from typing import Any

import pandas as pd


def is_true(series: pd.Series) -> pd.Series:
    """Interpret a CSV boolean column robustly, whether parsed or left as text."""
    return series.astype(str).str.lower() == "true"


def pick_probe_targets(
    candidates: pd.DataFrame,
    excluded_ids: set[str],
    min_comment_count: int,
    limit: int,
) -> list[dict[str, Any]]:
    """Pick unprobed, comment-rich candidates, busiest videos first."""
    counts = pd.to_numeric(candidates["comment_count"], errors="coerce")
    eligible = candidates[
        (counts >= min_comment_count) & ~candidates["video_id"].isin(excluded_ids)
    ]
    ranked = eligible.sort_values("comment_count", ascending=False)
    return ranked.head(max(limit, 0)).to_dict(orient="records")


def rank_channels_for_expansion(
    probes: pd.DataFrame, exclude: set[str], limit: int
) -> list[tuple[str, str]]:
    """Rank channels of judol-heavy videos by mean probe score."""
    passed = probes[is_true(probes["passed_threshold"]) & probes["channel_id"].notna()]
    passed = passed[~passed["channel_id"].isin(exclude)]
    if passed.empty:
        return []
    ranked = (
        passed.groupby("channel_id")
        .agg(score=("probe_score", "mean"), category=("category", "first"))
        .sort_values("score", ascending=False)
        .head(max(limit, 0))
    )
    return list(zip(ranked.index, ranked["category"]))


def select_harvest_targets(
    probes: pd.DataFrame, exclude_ids: set[str], limit: int
) -> pd.DataFrame:
    """Return the highest-scoring passed videos that are not queued yet."""
    passed = probes[
        is_true(probes["passed_threshold"]) & ~probes["video_id"].isin(exclude_ids)
    ]
    ranked = passed.sort_values(["probe_score", "flagged_count"], ascending=False)
    return ranked.head(max(limit, 0))
