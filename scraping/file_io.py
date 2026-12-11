"""Baca/tulis CSV-JSON dan logger, dipakai bersama arsip scraping YouTube dan TikTok."""

import json
import logging
import sys
from pathlib import Path
from typing import Any

import pandas as pd


def ensure_parent_dir(path: Path) -> Path:
    """Create the parent directory for a file path if it does not exist."""
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def read_csv(path: Path, **kwargs: Any) -> pd.DataFrame:
    """Load a CSV file into a DataFrame after verifying it exists."""
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")
    return pd.read_csv(path, **kwargs)


def write_csv(df: pd.DataFrame, path: Path, index: bool = False) -> Path:
    """Persist a DataFrame as CSV, ensuring the parent directory exists."""
    ensure_parent_dir(path)
    df.to_csv(path, index=index)
    return path


def append_new_rows(
    csv_path: Path,
    new_rows: list[dict[str, Any]],
    key_col: str,
    columns: tuple[str, ...],
) -> int:
    """Append rows whose key is not yet in the CSV; existing rows stay unchanged."""
    if not new_rows:
        return 0
    new_df = pd.DataFrame(new_rows).drop_duplicates(subset=[key_col], keep="first")
    if csv_path.exists():
        existing_df = read_csv(csv_path, dtype={key_col: str})
        known_keys = set(existing_df[key_col].astype(str))
        new_df = new_df[~new_df[key_col].astype(str).isin(known_keys)]
        combined_df = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        combined_df = new_df
    write_csv(combined_df.reindex(columns=list(columns)), csv_path)
    return len(new_df)


def read_json(path: Path) -> dict[str, Any]:
    """Load a JSON object from disk after verifying it exists."""
    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(data: dict[str, Any], path: Path, indent: int = 2) -> Path:
    """Serialize a dictionary as formatted UTF-8 JSON on disk."""
    ensure_parent_dir(path)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=indent, ensure_ascii=False)
    return path


def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Return a configured stream logger without adding duplicate handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.propagate = False
    return logger
