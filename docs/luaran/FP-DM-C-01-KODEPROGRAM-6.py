"""Indikator heuristik komentar judol (indikator, bukan label), penanda teks tersamar, dan fungsi simpan hasil yang dipakai notebook 00-04."""

import re
import unicodedata
from pathlib import Path

KEYWORDS = tuple(
    "maxwin,gacor,gacir,scatter,jackpot,jepe,jp,wd,withdraw,depo,deposit,slot,"
    "togel,zeus,olympus,mahjong,rtp,bonus new member,link di bio,cek bio".split(",")
)
LEET_FROM = "43105@"
LEET_TO = "aeiosa"
CONFUSABLES_FROM = "АВЕКМНОРСТХЯЬІаеорсухіьмктвнΑΒΕΖΗΙΚΜΝΟΡΤΥΧαιοκτρυν"
CONFUSABLES_TO = "abekmhopctxrbiaeopcyxibmktbhabezhikmnoptyxaioktpuv"
# Repeated digits avoid ordinary tags such as mplids16 or covid19.
BRAND_PATTERN = r"\b[a-z]{3,}(?:(\d)\1{1,3}|4d|toto|togel|hoki|win|slot|bet\d*)\b"
COMPACT_KEYWORD_MIN_LENGTH = 5
MATH_ALPHANUMERIC_RANGE = (0x1D400, 0x1D7FF)
MATH_DIGIT_RANGE = (0x1D7CE, 0x1D7FF)
FULLWIDTH_PATTERN = re.compile(r"[\uff01-\uff5e]")
LATIN_PATTERN = re.compile(r"[a-zA-Z]")
CYRILLIC_GREEK_PATTERN = re.compile(r"[\u0370-\u03ff\u0400-\u04ff]")

ROOT_PROYEK = Path(__file__).resolve().parent.parent

POLA_HURUF_BERSPASI = re.compile(r"(?<!\S)(?:\w ){2,}\w(?!\S)")

_REPEATED_CHARS = re.compile(r"(.)\1+")
_NON_ALNUM = re.compile(r"[^0-9a-z]+")
_BRAND_REGEX = re.compile(BRAND_PATTERN)
_LEET_TABLE = str.maketrans(LEET_FROM, LEET_TO)
_CONFUSABLES_TABLE = str.maketrans(CONFUSABLES_FROM, CONFUSABLES_TO)


def _collapse_repeats(text: str) -> str:
    """Rapatkan huruf yang diulang, misalnya gaaacooor menjadi gacor."""
    return _REPEATED_CHARS.sub(r"\1", text)


_KEYWORD_LIST = tuple(_collapse_repeats(word) for word in KEYWORDS)
_KEYWORD_REGEX = re.compile(
    r"\b(?:" + "|".join(re.escape(word) for word in _KEYWORD_LIST) + r")\b"
)
_COMPACT_KEYWORDS = tuple(
    compact
    for compact in (word.replace(" ", "") for word in _KEYWORD_LIST)
    if len(compact) >= COMPACT_KEYWORD_MIN_LENGTH
)


def _fold(text: str) -> str:
    """Ubah huruf bergaya dan huruf mirip Sirilik/Yunani menjadi huruf Latin kecil."""
    folded = unicodedata.normalize("NFKC", text).translate(_CONFUSABLES_TABLE)
    return folded.casefold()


def _deleet_token(token: str) -> str:
    """Ganti karakter leetspeak hanya pada token yang juga berisi huruf."""
    has_letter = any(char.isalpha() for char in token)
    if not has_letter or not any(char in LEET_FROM for char in token):
        return token
    return token.translate(_LEET_TABLE)


def normalize_for_probe(text: str) -> str:
    """Seragamkan gaya unicode, huruf besar-kecil, leetspeak, dan huruf berulang."""
    tokens = (_deleet_token(token) for token in _fold(text).split())
    return _collapse_repeats(" ".join(tokens))


def _has_char_in_range(text: str, code_range: tuple[int, int]) -> bool:
    """Cek apakah ada karakter teks asli yang berada di rentang kode unicode."""
    low, high = code_range
    return any(low <= ord(char) <= high for char in text)


def detect_signals(text: str) -> dict[str, bool]:
    """Deteksi indikator kata kunci, nama situs, huruf bergaya, dan angka bergaya."""
    normalized = normalize_for_probe(text)
    compact = _NON_ALNUM.sub("", normalized)
    keyword_hit = bool(_KEYWORD_REGEX.search(normalized)) or any(
        word in compact for word in _COMPACT_KEYWORDS
    )
    brand_hit = bool(_BRAND_REGEX.search(_fold(text)))
    styled_digit = _has_char_in_range(text, MATH_DIGIT_RANGE)
    return {
        "keyword_hit": keyword_hit,
        "brand_hit": brand_hit,
        "math_alnum": _has_char_in_range(text, MATH_ALPHANUMERIC_RANGE),
        "styled_digit": styled_digit,
        "flagged": keyword_hit or brand_hit or styled_digit,
    }


def has_styled_chars(text: str) -> bool:
    """Cek huruf atau angka bergaya Unicode dan huruf lebar penuh."""
    signals = detect_signals(text)
    return signals["math_alnum"] or signals["styled_digit"] or bool(FULLWIDTH_PATTERN.search(text))


def has_mixed_script(text: str) -> bool:
    """Cek kata yang mencampur huruf Latin dengan huruf Sirilik atau Yunani yang mirip."""
    return any(LATIN_PATTERN.search(word) and CYRILLIC_GREEK_PATTERN.search(word) for word in text.split())


def _path_relatif(path: Path) -> str:
    return Path(path).resolve().relative_to(ROOT_PROYEK).as_posix()


def simpan_csv(data, path: Path, **opsi) -> None:
    data.to_csv(path, **opsi)
    jumlah = f"{len(data):,}".replace(",", ".")
    print(f"Tersimpan: {_path_relatif(path)} ({jumlah} baris)")


def simpan_gambar(fig, path: Path) -> None:
    fig.savefig(path)
    print(f"Tersimpan: {_path_relatif(path)}")


def normalisasi_teks(teks: str) -> str:
    """Normalisasi skenario S5: NFKC, huruf kecil, lalu gabung huruf tunggal berspasi ('m a x w i n' -> 'maxwin')."""
    teks = unicodedata.normalize("NFKC", teks).lower()
    return POLA_HURUF_BERSPASI.sub(lambda cocok: cocok.group().replace(" ", ""), teks)

