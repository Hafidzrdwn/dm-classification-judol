"""Cheap video enumeration via channel uploads and statistics via videos.list."""

import time
from collections.abc import Callable, Sequence
from datetime import datetime, timezone
from typing import Any

from scraping.youtube.pengaturan import SCRAPING, TARGETED
from scraping.youtube.api_retry import QuotaTracker, execute_with_retry

VideoStats = dict[str, int]


def uploads_playlist_id(channel_id: str) -> str:
    """Return the auto-generated uploads playlist ID of a YouTube channel."""
    if not channel_id.startswith("UC"):
        raise ValueError(f"Unexpected channel ID format: {channel_id}")
    # YouTube names every channel's uploads playlist by swapping "UC" for "UU".
    return "UU" + channel_id[2:]


def _parse_playlist_items(
    items: list[dict[str, Any]], channel_id: str, category: str
) -> list[dict[str, Any]]:
    """Transform playlistItems resources into the 6-column video metadata schema."""
    scraped_at = datetime.now(timezone.utc).isoformat()
    rows: list[dict[str, Any]] = []
    for item in items:
        snippet = item.get("snippet", {})
        video_id = snippet.get("resourceId", {}).get("videoId")
        if not video_id:
            continue
        rows.append(
            {
                "video_id": video_id,
                "title": snippet.get("title", ""),
                "channel_id": channel_id,
                "category": category,
                "query": f"{TARGETED.channel_uploads_query_prefix}{channel_id}",
                "scraped_at": scraped_at,
            }
        )
    return rows


def list_channel_uploads(
    service: Any,
    channel_id: str,
    category: str,
    max_videos: int,
    *,
    tracker: QuotaTracker,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> list[dict[str, Any]]:
    """List recent uploads of a channel at 1 quota unit per 50 videos."""
    rows: list[dict[str, Any]] = []
    token: str | None = None
    while len(rows) < max_videos:
        req = service.playlistItems().list(
            part="snippet",
            playlistId=uploads_playlist_id(channel_id),
            maxResults=min(SCRAPING.search_page_limit, max_videos - len(rows)),
            pageToken=token,
        )
        resp = execute_with_retry(
            req,
            "playlistItems.list",
            SCRAPING.playlist_items_quota_cost,
            tracker,
            sleep_fn=sleep_fn,
        )
        items = resp.get("items", [])
        rows.extend(_parse_playlist_items(items, channel_id, category))
        token = resp.get("nextPageToken")
        if not token or not items:
            break
    return rows[:max_videos]


def _parse_statistics(raw: dict[str, Any]) -> VideoStats:
    """Extract view and comment counts, treating hidden counts as zero."""
    return {
        "view_count": int(raw.get("viewCount", 0) or 0),
        "comment_count": int(raw.get("commentCount", 0) or 0),
    }


def fetch_video_statistics(
    service: Any,
    video_ids: Sequence[str],
    *,
    tracker: QuotaTracker,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> dict[str, VideoStats]:
    """Return view and comment counts per video via batched videos.list calls."""
    stats: dict[str, VideoStats] = {}
    batch_size = SCRAPING.videos_list_batch_size
    for start in range(0, len(video_ids), batch_size):
        chunk = list(video_ids[start : start + batch_size])
        req = service.videos().list(part="statistics", id=",".join(chunk))
        resp = execute_with_retry(
            req,
            "videos.list",
            SCRAPING.videos_list_quota_cost,
            tracker,
            sleep_fn=sleep_fn,
        )
        for item in resp.get("items", []):
            stats[item["id"]] = _parse_statistics(item.get("statistics", {}))
    return stats
