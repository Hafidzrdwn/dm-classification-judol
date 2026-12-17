"""Thin CLI entry point for collecting public TikTok comments with Playwright."""

import argparse
import sys
from pathlib import Path

# Ensure repo root is importable when invoked directly as python scraping/tiktok/jalankan_scraping.py.
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scraping.tiktok.pengaturan import TIKTOK  # noqa: E402
from scraping.tiktok.privacy import load_author_salt  # noqa: E402
from scraping.tiktok.tiktok_browser import CaptchaBlockedError, open_browser  # noqa: E402
from scraping.tiktok.tiktok_collector import (  # noqa: E402
    CollectionOptions,
    build_sources,
    run_scrape,
)
from scraping.file_io import read_json  # noqa: E402
from scraping.file_io import get_logger  # noqa: E402

logger = get_logger(__name__)


def load_sources_file(
    path: Path | None,
) -> tuple[dict[str, tuple[str, ...]], dict[str, tuple[str, ...]]]:
    """Load {"queries": {...}, "hashtags": {...}} from JSON or use the defaults."""
    if path is None:
        return TIKTOK.queries, TIKTOK.hashtags
    raw = read_json(path)

    def _as_tuples(section: dict[str, list[str]]) -> dict[str, tuple[str, ...]]:
        return {
            str(cat): tuple(str(v) for v in values) for cat, values in section.items()
        }

    return _as_tuples(raw.get("queries", {})), _as_tuples(raw.get("hashtags", {}))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI options for discovery and comment collection."""
    parser = argparse.ArgumentParser(
        description="Collect public TikTok comments (visible browser, polite pace)."
    )
    parser.add_argument(
        "--mode", choices=("all", "discover", "comments"), default="all"
    )
    parser.add_argument("--sources-file", type=Path, default=None)
    parser.add_argument("--max-videos", type=int, default=TIKTOK.max_videos_per_run)
    parser.add_argument(
        "--max-comments", type=int, default=TIKTOK.max_comments_per_video
    )
    parser.add_argument(
        "--probe-comments", type=int, default=TIKTOK.probe_comment_count
    )
    parser.add_argument("--min-comments", type=int, default=TIKTOK.min_comment_count)
    parser.add_argument("--scrolls", type=int, default=TIKTOK.discovery_scrolls)
    parser.add_argument("--headless", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the requested scraping mode and log a summary."""
    args = parse_args(argv)
    queries, hashtags = load_sources_file(args.sources_file)
    options = CollectionOptions(
        max_videos=args.max_videos,
        probe_comments=args.probe_comments,
        max_comments=args.max_comments,
        min_comment_count=args.min_comments,
        discovery_scrolls=args.scrolls,
    )
    salt = load_author_salt()
    try:
        with open_browser(headless=args.headless) as browser:
            summary = run_scrape(
                browser, salt, build_sources(queries, hashtags), args.mode, options
            )
    except CaptchaBlockedError as error:
        logger.warning("%s Progress is saved; rerun to resume.", error)
        return 1
    logger.info("Scraping summary: %s", summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
