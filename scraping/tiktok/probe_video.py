"""Ringkasan indikator per video untuk memilih video TikTok yang dipanen penuh (indikator, bukan label)."""

from collections.abc import Iterable
from dataclasses import dataclass

from src.utils import detect_signals

MIN_FLAGGED_COMMENTS = 3
MIN_PROBE_SCORE = 0.03


@dataclass(frozen=True)
class ProbeSummary:
    """Aggregated indicator counts over the probed comments of one video."""

    probed_count: int
    flagged_count: int
    brand_hit_count: int
    math_alnum_count: int

    @property
    def score(self) -> float:
        """Return the share of probed comments that carry an indicator."""
        if self.probed_count == 0:
            return 0.0
        return self.flagged_count / self.probed_count


def summarize_comments(texts: Iterable[str]) -> ProbeSummary:
    """Aggregate indicator counts across the probed comments of a video."""
    signals = [detect_signals(str(text)) for text in texts]
    return ProbeSummary(
        probed_count=len(signals),
        flagged_count=sum(signal["flagged"] for signal in signals),
        brand_hit_count=sum(signal["brand_hit"] for signal in signals),
        math_alnum_count=sum(signal["math_alnum"] for signal in signals),
    )


def passes_threshold(
    summary: ProbeSummary,
    min_flagged: int = MIN_FLAGGED_COMMENTS,
    min_score: float = MIN_PROBE_SCORE,
) -> bool:
    """Return True when a video looks judol-heavy enough to harvest fully."""
    return summary.flagged_count >= min_flagged and summary.score >= min_score
