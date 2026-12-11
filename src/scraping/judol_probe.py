"""Heuristic judol indicators that rank videos for collection, never labels."""

import re
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass

from src.config import PROBE

_REPEATED_CHARS = re.compile(r"(.)\1+")
_NON_ALNUM = re.compile(r"[^0-9a-z]+")
_BRAND_PATTERN = re.compile(PROBE.brand_pattern)
_LEET_TABLE = str.maketrans(PROBE.leet_from, PROBE.leet_to)
_CONFUSABLES_TABLE = str.maketrans(PROBE.confusables_from, PROBE.confusables_to)


def _collapse_repeats(text: str) -> str:
    """Shrink stretched characters such as gaaacooor into gacor."""
    return _REPEATED_CHARS.sub(r"\1", text)


_KEYWORDS = tuple(_collapse_repeats(word) for word in PROBE.keywords)
_KEYWORD_PATTERN = re.compile(
    r"\b(?:" + "|".join(re.escape(word) for word in _KEYWORDS) + r")\b"
)
_COMPACT_KEYWORDS = tuple(
    compact
    for compact in (word.replace(" ", "") for word in _KEYWORDS)
    if len(compact) >= PROBE.compact_keyword_min_length
)


@dataclass(frozen=True)
class CommentSignals:
    """Judol indicators detected in a single comment."""

    keyword_hit: bool
    brand_hit: bool
    math_alnum: bool
    styled_digit: bool

    @property
    def flagged(self) -> bool:
        """Return True when the comment carries a promotion-style indicator."""
        return self.keyword_hit or self.brand_hit or self.styled_digit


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


def _fold(text: str) -> str:
    """Map styled letters and Cyrillic/Greek look-alikes to plain lowercase Latin."""
    folded = unicodedata.normalize("NFKC", text).translate(_CONFUSABLES_TABLE)
    return folded.casefold()


def _deleet_token(token: str) -> str:
    """Replace leetspeak characters only in tokens that also contain letters."""
    has_letter = any(char.isalpha() for char in token)
    if not has_letter or not any(char in PROBE.leet_from for char in token):
        return token
    return token.translate(_LEET_TABLE)


def normalize_for_probe(text: str) -> str:
    """Fold unicode styling, case, leetspeak, and stretched letters for matching."""
    tokens = (_deleet_token(token) for token in _fold(text).split())
    return _collapse_repeats(" ".join(tokens))


def _has_char_in_range(text: str, code_range: tuple[int, int]) -> bool:
    """Return True if any character of the raw text falls in the code range."""
    low, high = code_range
    return any(low <= ord(char) <= high for char in text)


def detect_signals(text: str) -> CommentSignals:
    """Detect keyword, site-name, and styled-letter indicators in one comment."""
    normalized = normalize_for_probe(text)
    compact = _NON_ALNUM.sub("", normalized)
    keyword_hit = bool(_KEYWORD_PATTERN.search(normalized)) or any(
        word in compact for word in _COMPACT_KEYWORDS
    )
    return CommentSignals(
        keyword_hit=keyword_hit,
        brand_hit=bool(_BRAND_PATTERN.search(_fold(text))),
        math_alnum=_has_char_in_range(text, PROBE.math_alphanumeric_range),
        # Styled digits (𝟳𝟳, 𝟭𝟯𝟴) are almost exclusive to site-name promotions.
        styled_digit=_has_char_in_range(text, PROBE.math_digit_range),
    )


def summarize_comments(texts: Iterable[str]) -> ProbeSummary:
    """Aggregate indicator counts across the probed comments of a video."""
    signals = [detect_signals(str(text)) for text in texts]
    return ProbeSummary(
        probed_count=len(signals),
        flagged_count=sum(signal.flagged for signal in signals),
        brand_hit_count=sum(signal.brand_hit for signal in signals),
        math_alnum_count=sum(signal.math_alnum for signal in signals),
    )


def passes_threshold(
    summary: ProbeSummary,
    min_flagged: int = PROBE.min_flagged_comments,
    min_score: float = PROBE.min_probe_score,
) -> bool:
    """Return True when a video looks judol-heavy enough to harvest fully."""
    return summary.flagged_count >= min_flagged and summary.score >= min_score
