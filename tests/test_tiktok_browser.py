"""Unit tests for in-session comment requests, using a scripted fake page."""

from types import SimpleNamespace
from typing import Any

import pytest

from src.config import TIKTOK
from src.scraping.tiktok_browser import PageLoadError, ResponseSink, TikTokBrowser


class FakeResponse:
    """Minimal stand-in for a Playwright APIResponse."""

    def __init__(self, body: dict[str, Any], status: int = 200) -> None:
        self.body = body
        self.status = status
        self.ok = 200 <= status < 300

    def json(self) -> dict[str, Any]:
        return self.body


class FakeRequest:
    """Serve scripted responses and record the query parameters sent."""

    def __init__(self, responses: list[FakeResponse]) -> None:
        self.responses = responses
        self.sent_params: list[dict[str, Any]] = []

    def get(self, url: str, params: dict[str, Any], timeout: int) -> FakeResponse:
        assert url == TIKTOK.comment_api_url
        self.sent_params.append(params)
        return self.responses.pop(0)


def _browser(responses: list[FakeResponse]) -> tuple[TikTokBrowser, FakeRequest]:
    request = FakeRequest(responses)
    page = SimpleNamespace(
        context=SimpleNamespace(request=request),
        wait_for_timeout=lambda milliseconds: None,
    )
    return TikTokBrowser(page, ResponseSink(), headless=False), request


def _body(count: int, cursor: int, has_more: bool) -> dict[str, Any]:
    comments = [{"cid": str(i)} for i in range(count)]
    return {
        "status_code": 0,
        "comments": comments,
        "cursor": cursor,
        "has_more": int(has_more),
    }


def test_comment_pages_follow_cursor_until_exhausted() -> None:
    """Pages are requested with the returned cursor and stop when has_more is 0."""
    browser, request = _browser(
        [
            FakeResponse(_body(50, 50, has_more=True)),
            FakeResponse(_body(12, 62, has_more=False)),
        ]
    )
    pages = list(browser.iter_comment_pages("123"))
    assert [len(page["comments"]) for page in pages] == [50, 12]
    assert [params["cursor"] for params in request.sent_params] == [0, 50]
    assert request.sent_params[0]["aweme_id"] == "123"
    assert request.sent_params[0]["count"] == TIKTOK.comment_page_size


@pytest.mark.parametrize(
    "response",
    [FakeResponse({"status_code": 10201}), FakeResponse({}, status=429)],
)
def test_refused_comment_request_raises(response: FakeResponse) -> None:
    """A refused request skips the video instead of recording an empty probe."""
    browser, _ = _browser([response])
    with pytest.raises(PageLoadError):
        list(browser.iter_comment_pages("123"))
