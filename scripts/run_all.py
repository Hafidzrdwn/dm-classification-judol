"""Thin CLI orchestrator for running project pipeline stages sequentially."""

import argparse
import subprocess
import sys
from pathlib import Path

# Ensure repo root is importable when invoked directly as python scripts/run_all.py.
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.config import PROJECT_ROOT  # noqa: E402
from src.utils.logging import get_logger  # noqa: E402

logger = get_logger(__name__)

PIPELINE_SEQUENCE: tuple[str, ...] = ("scrape", "prepare", "train", "evaluate")
STAGE_TARGETS: dict[str, Path] = {
    "scrape": PROJECT_ROOT / "scripts" / "01_scrape.py",
    "labeling": PROJECT_ROOT / "scripts" / "02_labeling.py",
    "prepare": PROJECT_ROOT / "scripts" / "03_prepare.py",
    "train": PROJECT_ROOT / "scripts" / "04_train.py",
    "evaluate": PROJECT_ROOT / "scripts" / "05_evaluate.py",
    "app": PROJECT_ROOT / "app" / "streamlit_app.py",
}


def build_stage_command(stage: str) -> list[str]:
    """Build the subprocess command list for a named workflow stage."""
    target = STAGE_TARGETS[stage]
    if stage == "app":
        return [sys.executable, "-m", "streamlit", "run", str(target)]
    return [sys.executable, str(target)]


def run_stage(stage: str, dry_run: bool = False) -> None:
    """Execute one pipeline stage or log its command in dry-run mode."""
    target = STAGE_TARGETS[stage]
    command = build_stage_command(stage)
    if dry_run:
        logger.info("[DRY-RUN] %s -> %s", stage, " ".join(command))
        return
    if not target.exists():
        raise FileNotFoundError(
            f"Stage '{stage}' entry point is not implemented yet: {target}"
        )
    logger.info("Running stage '%s': %s", stage, " ".join(command))
    subprocess.run(command, cwd=PROJECT_ROOT, check=True)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for selecting pipeline stages."""
    choices = ("all", *STAGE_TARGETS.keys())
    parser = argparse.ArgumentParser(
        description="Run TikTok judol spam classification workflow stages."
    )
    parser.add_argument(
        "--stage",
        choices=choices,
        default="all",
        help="Pipeline stage to run (default: all batch stages in sequence).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Log commands in execution order without running stage scripts.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run selected pipeline stages sequentially and return an exit status."""
    args = parse_args(argv)
    stages = PIPELINE_SEQUENCE if args.stage == "all" else (args.stage,)
    for stage in stages:
        run_stage(stage, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
