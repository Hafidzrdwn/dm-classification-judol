"""YouTube Data API v3 comment fetching, reply pagination, and author hashing."""

import hashlib
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from scraping.youtube.pengaturan import SCRAPING
from scraping.youtube.api_retry import (
    CommentsUnavailableError,
    QuotaExceededError,
    QuotaTracker,
    build_youtube_service,
    execute_with_retry,
)
from scraping.youtube.video_discovery import discover_videos
from scraping.file_io import get_logger

logger = get_logger(__name__)

__all__ = [
    "CommentsUnavailableError",
    "QuotaExceededError",
    "QuotaTracker",
    "VideoContext",
    "build_youtube_service",
    "discover_videos",
    "fetch_comments",
    "hash_author_id",
    "utc_now_iso",
]


@dataclass(frozen=True)
class VideoContext:
    """Video metadata propagated onto each scraped comment record."""

    video_id: str
    title: str = ""
    channel_id: str = ""
    category: str = ""


@dataclass(frozen=True)
class _FetchOptions:
    """Internal runtime options bundled to keep helper signatures compact."""

    salt: str
    tracker: QuotaTracker
    fetch_replies: bool
    sleep_fn: Callable[[float], None]


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def hash_author_id(author_channel_id: str | None, salt: str) -> str:
    """Return a SHA-256 hex digest of the salted author channel ID."""
    if not salt:
        raise ValueError("AUTHOR_HASH_SALT must be non-empty.")
    raw_id = author_channel_id or "anonymous_channel"
    payload = f"{salt}:{raw_id}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _build_comment_row(
    comment: dict[str, Any],
    context: VideoContext,
    salt: str,
    is_reply: bool,
    scraped_at: str,
    reply_count: int = 0,
) -> dict[str, Any]:
    """Convert a YouTube comment resource into the immutable 13-column raw schema."""
    snippet = comment.get("snippet", {})
    author_channel = (snippet.get("authorChannelId") or {}).get("value")
    # Use textOriginal untouched to preserve original obfuscation and spacing.
    return {
        "comment_id": comment.get("id", ""),
        "video_id": context.video_id,
        "video_title": context.title,
        "channel_id": context.channel_id or snippet.get("channelId", ""),
        "video_category": context.category,
        "text_original": snippet.get("textOriginal", ""),
        "like_count": int(snippet.get("likeCount", 0) or 0),
        "reply_count": int(reply_count),
        "is_reply": bool(is_reply),
        "published_at": snippet.get("publishedAt", ""),
        "updated_at": snippet.get("updatedAt", ""),
        "author_hash": hash_author_id(author_channel, salt),
        "scraped_at": scraped_at,
    }


def _request_reply_page(
    service: Any,
    parent_id: str,
    batch_size: int,
    token: str | None,
    opts: _FetchOptions,
) -> dict[str, Any]:
    """Fetch one page of replies for a parent comment via comments.list."""
    req = service.comments().list(
        part="snippet",
        parentId=parent_id,
        textFormat="plainText",
        maxResults=batch_size,
        pageToken=token,
    )
    return execute_with_retry(
        req,
        "comments.list",
        SCRAPING.comments_list_quota_cost,
        opts.tracker,
        sleep_fn=opts.sleep_fn,
    )


def _fetch_extra_replies(
    service: Any,
    parent_id: str,
    seen_ids: set[str],
    limit: int,
    context: VideoContext,
    opts: _FetchOptions,
) -> list[dict[str, Any]]:
    """Paginate remaining replies for a thread when inline replies are truncated."""
    rows: list[dict[str, Any]] = []
    token: str | None = None
    while len(rows) < limit:
        batch = min(SCRAPING.comment_page_limit, limit - len(rows))
        resp = _request_reply_page(service, parent_id, batch, token, opts)
        now = utc_now_iso()
        for reply in resp.get("items", []):
            rid = reply.get("id", "")
            if rid and rid not in seen_ids:
                seen_ids.add(rid)
                rows.append(_build_comment_row(reply, context, opts.salt, True, now))
        token = resp.get("nextPageToken")
        if not token or not resp.get("items"):
            break
    return rows[:limit]


def _extract_thread_rows(
    item: dict[str, Any],
    service: Any,
    limit: int,
    context: VideoContext,
    opts: _FetchOptions,
) -> list[dict[str, Any]]:
    """Extract the top-level comment and its replies from one commentThread."""
    if limit <= 0:
        return []
    now = utc_now_iso()
    t_snippet = item.get("snippet", {})
    top = t_snippet.get("topLevelComment", {})
    total_replies = int(t_snippet.get("totalReplyCount", 0) or 0)
    channel_id = context.channel_id or t_snippet.get("channelId", "")
    ctx = VideoContext(context.video_id, context.title, channel_id, context.category)
    rows = [
        _build_comment_row(top, ctx, opts.salt, False, now, reply_count=total_replies)
    ]
    inline = item.get("replies", {}).get("comments", [])
    for reply in inline[: max(0, limit - len(rows))]:
        rows.append(_build_comment_row(reply, ctx, opts.salt, True, now))
    if opts.fetch_replies and total_replies > len(inline) and len(rows) < limit:
        seen = {r.get("id", "") for r in inline if r.get("id")}
        extra = _fetch_extra_replies(
            service, top["id"], seen, limit - len(rows), ctx, opts
        )
        rows.extend(extra)
    return rows


def _request_thread_page(
    service: Any,
    video_id: str,
    page_size: int,
    token: str | None,
    opts: _FetchOptions,
) -> dict[str, Any]:
    """Fetch one page of commentThreads for a video."""
    req = service.commentThreads().list(
        part="snippet,replies",
        videoId=video_id,
        textFormat="plainText",
        maxResults=page_size,
        pageToken=token,
    )
    return execute_with_retry(
        req,
        "commentThreads.list",
        SCRAPING.comment_threads_quota_cost,
        opts.tracker,
        sleep_fn=opts.sleep_fn,
    )


def _fetch_page_with_fallback(
    service: Any,
    video_id: str,
    page_size: int,
    token: str | None,
    opts: _FetchOptions,
    raise_on_disabled: bool,
) -> dict[str, Any] | None:
    """Fetch a thread page, returning None when comments are disabled."""
    try:
        return _request_thread_page(service, video_id, page_size, token, opts)
    except CommentsUnavailableError:
        logger.warning("Comments disabled or unavailable for video %s", video_id)
        if raise_on_disabled:
            raise
        return None


def fetch_comments(
    video_id: str,
    max_comments: int = SCRAPING.default_max_comments,
    *,
    service: Any,
    author_hash_salt: str,
    video_title: str = "",
    video_channel_id: str = "",
    video_category: str = "",
    tracker: QuotaTracker | None = None,
    fetch_remaining_replies: bool = True,
    raise_on_disabled: bool = False,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> list[dict[str, Any]]:
    """Fetch top-level comments and replies for a video via commentThreads.list."""
    opts = _FetchOptions(
        author_hash_salt, tracker or QuotaTracker(), fetch_remaining_replies, sleep_fn
    )
    ctx = VideoContext(video_id, video_title, video_channel_id, video_category)
    rows: list[dict[str, Any]] = []
    token: str | None = None
    while len(rows) < max_comments:
        page_size = min(SCRAPING.comment_page_limit, max_comments - len(rows))
        resp = _fetch_page_with_fallback(
            service, video_id, page_size, token, opts, raise_on_disabled
        )
        if resp is None:
            return rows
        for item in resp.get("items", []):
            rows.extend(
                _extract_thread_rows(item, service, max_comments - len(rows), ctx, opts)
            )
        token = resp.get("nextPageToken")
        if not token or not resp.get("items"):
            break
    return rows[:max_comments]
