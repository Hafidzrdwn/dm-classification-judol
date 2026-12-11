"""Unit tests for project configuration, utilities, and pipeline runner."""

from pathlib import Path

from scripts.run_all import PIPELINE_SEQUENCE, build_stage_command, main
from src.config import (
    LABELING_OPTIONS,
    PATHS,
    PIPELINE,
    PROJECT_ROOT,
    SCHEMA,
    SEED,
    TARGET_LABELS,
    UNCERTAIN_LABEL,
)
from src.utils.io import read_csv, read_json, write_csv, write_json
from src.utils.logging import get_logger


def test_seed_and_labels() -> None:
    """Verify fixed random seed and canonical label taxonomy."""
    assert SEED == 42
    assert PIPELINE.random_state == 42
    assert TARGET_LABELS == ("judol", "spam_lain", "normal")
    assert UNCERTAIN_LABEL == "ragu"
    assert LABELING_OPTIONS == ("judol", "spam_lain", "normal", "ragu")


def test_paths_are_anchored_to_project_root() -> None:
    """Ensure all configured paths resolve inside PROJECT_ROOT without hardcoding."""
    assert PROJECT_ROOT.exists()
    for field_name, value in PATHS.__dict__.items():
        assert isinstance(value, Path), f"{field_name} must be a Path"
        assert value.is_relative_to(PROJECT_ROOT), f"{field_name} escapes root"


def test_schema_and_pipeline_thresholds() -> None:
    """Verify baseline dataset schema fields and leakage-safe defaults."""
    assert SCHEMA.cluster_id == "cluster_id"
    assert "author_hash" in SCHEMA.raw_comment_columns
    assert "author_name" not in SCHEMA.raw_comment_columns
    assert PIPELINE.test_size == 0.20
    assert PIPELINE.cv_folds == 5
    assert PIPELINE.near_dup_threshold == 0.85


def test_logger_does_not_duplicate_handlers() -> None:
    """Verify repeated calls to get_logger keep a single stream handler."""
    logger_first = get_logger("tests.sample")
    logger_second = get_logger("tests.sample")
    assert logger_first is logger_second
    assert len(logger_first.handlers) == 1


def test_io_roundtrip_json_and_csv(tmp_path: Path) -> None:
    """Verify JSON and CSV helpers create parent dirs and preserve content."""
    import pandas as pd

    csv_path = tmp_path / "nested" / "sample.csv"
    df_in = pd.DataFrame({"comment_id": ["c1"], "label": ["normal"]})
    write_csv(df_in, csv_path)
    df_out = read_csv(csv_path)
    assert df_out.to_dict(orient="records") == [{"comment_id": "c1", "label": "normal"}]

    json_path = tmp_path / "nested" / "metrics.json"
    write_json({"f1_macro": 0.85}, json_path)
    assert read_json(json_path) == {"f1_macro": 0.85}


def test_run_all_dry_run_sequence() -> None:
    """Verify sequential orchestrator supports dry-run across batch stages."""
    assert PIPELINE_SEQUENCE == ("scrape", "prepare", "train", "evaluate")
    assert "streamlit" in build_stage_command("app")
    assert main(["--stage", "all", "--dry-run"]) == 0
