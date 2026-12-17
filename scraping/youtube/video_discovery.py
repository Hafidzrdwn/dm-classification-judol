"""YouTube Data API v3 video discovery across Indonesian search queries."""

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from scraping.youtube.pengaturan import SCRAPING
from scraping.youtube.api_retry import QuotaTracker, execute_with_retry


@dataclass(frozen=True)
class SearchFilters:
    """Optional search.list filters that steer discovery toward spam-prone videos."""

    order: str | None = None
    video_duration: str | None = None
    event_type: str | None = None

    def as_params(self) -> dict[str, str]:
        """Return only the filters that are set, keyed by API parameter name."""
        params = {
            "order": self.order,
            "videoDuration": self.video_duration,
            "eventType": self.event_type,
        }
        return {key: value for key, value in params.items() if value}

    def signature(self) -> str:
        """Return a stable text key so each query and filter set runs once."""
        return "|".join(f"{key}={value}" for key, value in self.as_params().items())


def iter_category_queries(
    queries: dict[str, Sequence[str]] | Sequence[tuple[str, str]],
) -> list[tuple[str, str]]:
    """Normalize category-query mappings or pair sequences into (category, query)."""
    if isinstance(queries, dict):
        return [(cat, q) for cat, q_list in queries.items() for q in q_list]
    return list(queries)


def _parse_search_items(
    items: list[dict[str, Any]], category: str, query: str
) -> list[dict[str, Any]]:
    """Transform search.list items into the 6-column video metadata schema."""
    scraped_at = datetime.now(timezone.utc).isoformat()
    rows: list[dict[str, Any]] = []
    for item in items:
        vid = item.get("id", {}).get("videoId")
        if not vid:
            continue
        snippet = item.get("snippet", {})
        rows.append(
            {
                "video_id": vid,
                "title": snippet.get("title", ""),
                "channel_id": snippet.get("channelId", ""),
                "category": category,
                "query": query,
                "scraped_at": scraped_at,
            }
        )
    return rows


def _request_search_page(
    service: Any,
    query: str,
    batch_size: int,
    page_token: str | None,
    tracker: QuotaTracker,
    sleep_fn: Callable[[float], None],
    filters: SearchFilters,
) -> dict[str, Any]:
    """Execute one paginated search.list request scoped to Indonesian videos."""
    req = service.search().list(
        part="snippet",
        q=query,
        type="video",
        regionCode=SCRAPING.region_code,
        relevanceLanguage=SCRAPING.relevance_language,
        maxResults=batch_size,
        pageToken=page_token,
        **filters.as_params(),
    )
    return execute_with_retry(
        req, "search.list", SCRAPING.search_quota_cost, tracker, sleep_fn=sleep_fn
    )


def _discover_single_query(
    service: Any,
    category: str,
    query: str,
    per_query: int,
    tracker: QuotaTracker,
    sleep_fn: Callable[[float], None],
    filters: SearchFilters,
) -> list[dict[str, Any]]:
    """Fetch up to per_query videos for one search query using search.list."""
    rows: list[dict[str, Any]] = []
    token: str | None = None
    while len(rows) < per_query:
        batch = min(SCRAPING.search_page_limit, per_query - len(rows))
        resp = _request_search_page(
            service, query, batch, token, tracker, sleep_fn, filters
        )
        items = resp.get("items", [])
        rows.extend(_parse_search_items(items, category, query))
        token = resp.get("nextPageToken")
        if not token or not items:
            break
    return rows[:per_query]


def discover_videos(
    queries: dict[str, Sequence[str]] | Sequence[tuple[str, str]],
    per_query: int = SCRAPING.default_per_query,
    *,
    service: Any,
    tracker: QuotaTracker | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
    filters: SearchFilters = SearchFilters(),
) -> list[dict[str, Any]]:
    """Discover Indonesian YouTube videos across categories via search.list."""
    active_tracker = tracker or QuotaTracker()
    seen_ids: set[str] = set()
    discovered: list[dict[str, Any]] = []
    for category, query in iter_category_queries(queries):
        rows = _discover_single_query(
            service, category, query, per_query, active_tracker, sleep_fn, filters
        )
        for row in rows:
            if row["video_id"] not in seen_ids:
                seen_ids.add(row["video_id"])
                discovered.append(row)
    return discovered
