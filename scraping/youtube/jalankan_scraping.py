"""Thin CLI entry point for YouTube Data API v3 video discovery and scraping."""

import argparse
import sys
from pathlib import Path
from typing import Any

# Ensure repo root is importable when invoked directly as python scraping/youtube/jalankan_scraping.py.
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scraping.youtube.pengaturan import PATHS, SCRAPING, TARGETED  # noqa: E402
from scraping.youtube.collector import (  # noqa: E402
    ScrapeCheckpoint,
    ScrapingCredentials,
    load_scraping_credentials,
    run_comment_collection,
    run_discovery,
    save_checkpoint,
)
from scraping.youtube.targeted import (  # noqa: E402
    TargetedRunOptions,
    run_targeted_collection,
)
from scraping.youtube.video_discovery import SearchFilters  # noqa: E402
from scraping.youtube.youtube_client import (  # noqa: E402
    QuotaExceededError,
    QuotaTracker,
    build_youtube_service,
)
from scraping.file_io import read_json  # noqa: E402
from scraping.file_io import get_logger  # noqa: E402

logger = get_logger(__name__)


def load_queries(
    queries_file: Path | None, defaults: dict[str, tuple[str, ...]]
) -> dict[str, tuple[str, ...]]:
    """Load category-grouped search queries from JSON or fall back to defaults."""
    if queries_file is None:
        return defaults
    raw = read_json(queries_file)
    return {str(cat): tuple(str(q) for q in q_list) for cat, q_list in raw.items()}


def _add_targeted_args(parser: argparse.ArgumentParser) -> None:
    """Register options used only by --mode targeted."""
    parser.add_argument("--search-order", choices=SCRAPING.search_orders)
    parser.add_argument("--video-duration", choices=SCRAPING.video_durations)
    parser.add_argument("--event-type", choices=SCRAPING.event_types)
    parser.add_argument(
        "--expand-channels", type=int, default=TARGETED.expand_top_channels
    )
    parser.add_argument("--max-probe", type=int, default=TARGETED.max_probe_videos)
    parser.add_argument("--max-harvest", type=int, default=TARGETED.max_harvest_videos)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI options for discovering videos and fetching comments."""
    parser = argparse.ArgumentParser(
        description="Scrape Indonesian YouTube videos and comments via Data API v3."
    )
    parser.add_argument(
        "--mode", choices=("all", "discover", "comments", "targeted"), default="all"
    )
    parser.add_argument("--per-query", type=int, default=None)
    parser.add_argument("--max-comments", type=int, default=None)
    parser.add_argument("--queries-file", type=Path, default=None)
    parser.add_argument("--video-ids", nargs="+", default=None)
    parser.add_argument("--max-quota", type=int, default=SCRAPING.daily_quota_budget)
    parser.add_argument("--reset-checkpoint", action="store_true")
    _add_targeted_args(parser)
    return parser.parse_args(argv)


def _run_targeted(
    args: argparse.Namespace, service: Any, salt: str, tracker: QuotaTracker
) -> None:
    """Run the probe-then-harvest workflow aimed at judol-heavy videos."""
    options = TargetedRunOptions(
        per_query=args.per_query or TARGETED.per_query,
        filters=SearchFilters(args.search_order, args.video_duration, args.event_type),
        expand_top_channels=args.expand_channels,
        max_probe_videos=args.max_probe,
        max_harvest_videos=args.max_harvest,
        max_comments_per_video=args.max_comments or TARGETED.max_comments_per_video,
    )
    queries = load_queries(args.queries_file, TARGETED.queries)
    summary = run_targeted_collection(service, salt, queries, options, tracker=tracker)
    logger.info("Targeted run summary: %s", summary)


def _execute_scrape(
    args: argparse.Namespace,
    service: Any,
    creds: ScrapingCredentials,
    tracker: QuotaTracker,
) -> None:
    """Run discovery and/or comment collection according to CLI arguments."""
    if args.mode == "targeted":
        _run_targeted(args, service, creds.author_hash_salt, tracker)
        return
    queries = load_queries(args.queries_file, SCRAPING.default_queries)
    per_query = args.per_query or SCRAPING.default_per_query
    if args.mode in ("all", "discover") and not args.video_ids:
        added_videos = run_discovery(service, queries, per_query, tracker=tracker)
        logger.info("Added %d new videos to %s", added_videos, PATHS.raw_videos_csv)
    if args.mode in ("all", "comments"):
        added_comments = run_comment_collection(
            service,
            creds.author_hash_salt,
            max_comments=args.max_comments or SCRAPING.default_max_comments,
            video_ids=args.video_ids,
            tracker=tracker,
        )
        logger.info(
            "Added %d new comments to %s", added_comments, PATHS.raw_comments_csv
        )


def main(argv: list[str] | None = None) -> int:
    """Run the requested scraping mode and log quota usage summary."""
    args = parse_args(argv)
    if args.reset_checkpoint:
        save_checkpoint(ScrapeCheckpoint(), PATHS.scrape_checkpoint_json)
        logger.info("Cleared checkpoint at %s", PATHS.scrape_checkpoint_json)
    creds = load_scraping_credentials()
    service = build_youtube_service(creds.api_key)
    tracker = QuotaTracker(budget=args.max_quota)
    try:
        _execute_scrape(args, service, creds, tracker)
    except QuotaExceededError as error:
        logger.warning("%s Resume later using the saved checkpoint.", error)
        logger.info("Session quota consumed: %d units", tracker.used)
        return 1
    logger.info(
        "Scraping complete. Session quota consumed: %d units (%s)",
        tracker.used,
        tracker.calls_by_endpoint,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
