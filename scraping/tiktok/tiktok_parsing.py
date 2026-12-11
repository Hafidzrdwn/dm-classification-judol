"""Pure parsers turning captured TikTok web API JSON into raw dataset rows."""

from collections.abc import Iterable
from datetime import datetime, timezone
from typing import Any

from scraping.tiktok.pengaturan import TIKTOK
from scraping.tiktok.privacy import hash_identifier

_ITEM_LIST_KEYS = ("item_list", "itemList")
_STAT_KEYS = ("stats", "statsV2")


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def epoch_to_iso(seconds: Any) -> str:
    """Convert a Unix timestamp to ISO-8601 UTC, or an empty string if invalid."""
    try:
        return datetime.fromtimestamp(int(seconds), tz=timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


def build_video_url(video_id: str) -> str:
    """Return a canonical video URL that does not reveal the creator handle."""
    return TIKTOK.video_url.format(video_id=video_id)


def extract_items(body: dict[str, Any]) -> list[dict[str, Any]]:
    """Return video items from a search or hashtag listing response."""
    for key in _ITEM_LIST_KEYS:
        items = body.get(key)
        if isinstance(items, list):
            return [item for item in items if isinstance(item, dict)]
    return []


def _read_stat(item: dict[str, Any], name: str) -> int:
    """Read a count from stats, falling back to the string-valued statsV2."""
    for key in _STAT_KEYS:
        value = (item.get(key) or {}).get(name)
        try:
            return int(value)
        except (TypeError, ValueError):
            continue
    return 0


def parse_video_item(
    item: dict[str, Any], category: str, source: str, salt: str
) -> dict[str, Any] | None:
    """Convert one listing item into the raw video schema, or None if it has no ID."""
    video_id = str(item.get("id") or "")
    if not video_id:
        return None
    author = item.get("author") or {}
    return {
        "video_id": video_id,
        "video_url": build_video_url(video_id),
        "video_desc": item.get("desc", ""),
        "creator_hash": hash_identifier(author.get("id") or author.get("secUid"), salt),
        "video_category": category,
        "source": source,
        "comment_count": _read_stat(item, "commentCount"),
        "play_count": _read_stat(item, "playCount"),
        "published_at": epoch_to_iso(item.get("createTime")),
        "scraped_at": utc_now_iso(),
    }


def parse_video_items(
    bodies: Iterable[dict[str, Any]], category: str, source: str, salt: str
) -> list[dict[str, Any]]:
    """Parse all listing responses captured for one search query or hashtag."""
    rows = []
    for body in bodies:
        for item in extract_items(body):
            row = parse_video_item(item, category, source, salt)
            if row is not None:
                rows.append(row)
    return rows


def _comment_row(
    comment: dict[str, Any], video: dict[str, Any], salt: str, parent_id: str | None
) -> dict[str, Any]:
    """Convert one comment resource into the raw comment schema, text untouched."""
    user = comment.get("user") or {}
    return {
        "comment_id": str(comment.get("cid", "")),
        "video_id": str(video["video_id"]),
        "video_url": video["video_url"],
        "video_desc": video.get("video_desc", ""),
        "creator_hash": video.get("creator_hash", ""),
        "video_category": video.get("video_category", ""),
        "text_original": comment.get("text", ""),
        "like_count": int(comment.get("digg_count") or 0),
        "reply_count": int(comment.get("reply_comment_total") or 0),
        "is_reply": parent_id is not None,
        "parent_comment_id": parent_id or "",
        "published_at": epoch_to_iso(comment.get("create_time")),
        "author_hash": hash_identifier(user.get("uid") or user.get("sec_uid"), salt),
        "scraped_at": utc_now_iso(),
    }


def parse_comment_page(
    body: dict[str, Any], video: dict[str, Any], salt: str
) -> list[dict[str, Any]]:
    """Flatten one comment page into rows, including replies shown inline."""
    rows = []
    for comment in body.get("comments") or []:
        if not isinstance(comment, dict) or not comment.get("cid"):
            continue
        rows.append(_comment_row(comment, video, salt, None))
        for reply in comment.get("reply_comment") or []:
            if isinstance(reply, dict) and reply.get("cid"):
                rows.append(_comment_row(reply, video, salt, str(comment["cid"])))
    return rows


def has_more_comments(body: dict[str, Any]) -> bool:
    """Return True when TikTok reports further comment pages for the video."""
    return bool(body.get("has_more"))
