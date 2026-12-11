"""Unit tests for the judol indicator heuristics used to rank videos."""

import pytest

from src.config import PROBE
from src.scraping.judol_probe import (
    detect_signals,
    passes_threshold,
    summarize_comments,
)


def math_bold(text: str) -> str:
    """Render uppercase letters and digits as Mathematical Bold symbols."""
    styled = []
    for char in text:
        if char.isupper():
            styled.append(chr(0x1D400 + ord(char) - ord("A")))
        elif char.isdigit():
            styled.append(chr(0x1D7CE + ord(char) - ord("0")))
        else:
            styled.append(char)
    return "".join(styled)


JUDOL_TEXTS = [
    f"{math_bold('MAXWIN')} terus main di {math_bold('PULAU777')}",
    "g4c0rrr parah hari ini bang",
    "m a x w i n lagi gaes",
    "Baru coba DORA77 langsung jp",
    "cek bio aku ya kak dijamin wd",
    "Main di DОRА77, langsung menang",
    "Gak perlu alasan buat balik ke PULAUWIN.",
    f"Kontennya bikin semangat {math_bold('ML138')}",
    "gaсir banget sumpah",
]
NORMAL_TEXTS = [
    "Semoga timnas menang lawan Qatar U17 2026",
    "#MPLIDS16 mantap jiwa",
    "Judi online itu merusak keluarga, stop judol!",
    "Persib juara lagi musim ini",
    "Lagu ini bikin nangis \U0001f62d",
    "Erwin lucu banget di video ini",
]


@pytest.mark.parametrize("text", JUDOL_TEXTS)
def test_detect_signals_catches_obfuscated_promotions(text: str) -> None:
    """Styled letters, leetspeak, look-alikes, and site names are flagged."""
    assert detect_signals(text).flagged


@pytest.mark.parametrize("text", NORMAL_TEXTS)
def test_detect_signals_ignores_ordinary_comments(text: str) -> None:
    """Discussing judol, team names, and tags with digits are not flagged."""
    assert not detect_signals(text).flagged


def test_confusable_tables_align() -> None:
    """Every Cyrillic/Greek look-alike has exactly one Latin replacement."""
    assert len(PROBE.confusables_from) == len(PROBE.confusables_to)


def test_summary_threshold_requires_count_and_share() -> None:
    """A video passes only with enough flagged comments and a high enough share."""
    heavy = summarize_comments(JUDOL_TEXTS[:5] + NORMAL_TEXTS[:5])
    sparse = summarize_comments(JUDOL_TEXTS[:2] + NORMAL_TEXTS * 20)
    assert (heavy.probed_count, heavy.flagged_count, heavy.score) == (10, 5, 0.5)
    assert (heavy.math_alnum_count, heavy.brand_hit_count) == (1, 2)
    assert passes_threshold(heavy)
    assert not passes_threshold(sparse)
