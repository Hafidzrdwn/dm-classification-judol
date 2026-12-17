"""YouTube Data API v3 client builder, quota tracker, and exponential backoff retry."""

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from scraping.youtube.pengaturan import SCRAPING
from scraping.file_io import get_logger

logger = get_logger(__name__)

_QUOTA_REASONS = frozenset({"quotaExceeded", "dailyLimitExceeded"})
_RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})


class QuotaExceededError(RuntimeError):
    """Raised when the YouTube API quota or configured session budget is exhausted."""


class CommentsUnavailableError(RuntimeError):
    """Raised when comments are disabled or a target video is inaccessible."""


@dataclass
class QuotaTracker:
    """Track estimated YouTube Data API v3 quota units consumed in a session."""

    budget: int = SCRAPING.daily_quota_budget
    used: int = 0
    calls_by_endpoint: dict[str, int] = field(default_factory=dict)

    def ensure_budget(self, cost: int) -> None:
        """Raise QuotaExceededError if executing the next request exceeds budget."""
        if self.used + cost > self.budget:
            raise QuotaExceededError(
                f"Session quota budget reached ({self.used}/{self.budget} units)."
            )

    def record(self, endpoint: str, cost: int) -> None:
        """Increment quota consumption and endpoint call counts."""
        self.used += cost
        self.calls_by_endpoint[endpoint] = self.calls_by_endpoint.get(endpoint, 0) + 1


def build_youtube_service(api_key: str) -> Any:
    """Create a YouTube Data API v3 resource client."""
    # Disable discovery file cache to prevent oauth2client cache warnings.
    return build("youtube", "v3", developerKey=api_key, cache_discovery=False)


def _extract_error_reasons(error: HttpError) -> set[str]:
    """Parse machine-readable error reasons from a Google API HttpError payload."""
    content = getattr(error, "content", b"")
    if isinstance(content, bytes):
        content = content.decode("utf-8", errors="ignore")
    try:
        payload = json.loads(content)
    except (TypeError, ValueError):
        return set()
    errors = payload.get("error", {}).get("errors", [])
    return {item.get("reason", "") for item in errors if item.get("reason")}


def _classify_http_error(error: HttpError) -> str:
    """Classify an HttpError as quota, unavailable, retry, or fatal."""
    status = getattr(getattr(error, "resp", None), "status", None)
    reasons = _extract_error_reasons(error)
    if reasons & _QUOTA_REASONS:
        return "quota"
    if "commentsDisabled" in reasons or status == 404:
        return "unavailable"
    if status == 403 and "rateLimitExceeded" not in reasons:
        return "unavailable"
    if status in _RETRYABLE_STATUS_CODES or "rateLimitExceeded" in reasons:
        return "retry"
    return "fatal"


def _handle_http_failure(error: HttpError, attempt: int, max_retries: int) -> bool:
    """Handle HttpError classification; return True when safe to retry."""
    kind = _classify_http_error(error)
    if kind == "quota":
        raise QuotaExceededError("YouTube Data API quota exceeded.") from error
    if kind == "unavailable":
        raise CommentsUnavailableError(str(error)) from error
    return kind == "retry" and attempt < max_retries


def execute_with_retry(
    request: Any,
    endpoint: str,
    quota_cost: int,
    tracker: QuotaTracker,
    max_retries: int = SCRAPING.max_retries,
    base_delay: float = SCRAPING.base_backoff_seconds,
    multiplier: float = SCRAPING.backoff_multiplier,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Execute a Google API request with exponential backoff and quota accounting."""
    for attempt in range(max_retries + 1):
        tracker.ensure_budget(quota_cost)
        try:
            response = request.execute()
            tracker.record(endpoint, quota_cost)
            return response
        except HttpError as error:
            if not _handle_http_failure(error, attempt, max_retries):
                raise
        except (OSError, TimeoutError):
            if attempt >= max_retries:
                raise
        delay = base_delay * (multiplier**attempt)
        logger.warning("Retrying %s after transient error in %.1fs", endpoint, delay)
        sleep_fn(delay)
    raise RuntimeError(f"Exhausted retries for endpoint: {endpoint}")
