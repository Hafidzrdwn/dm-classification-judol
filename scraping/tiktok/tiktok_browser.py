"""Visible Playwright session that lists videos and reads comments at a polite pace."""

import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, Response, sync_playwright

from scraping.tiktok.pengaturan import TIKTOK
from scraping.file_io import get_logger

logger = get_logger(__name__)


class CaptchaBlockedError(RuntimeError):
    """Raised when a CAPTCHA stays unsolved; collection stops instead of evading it."""


class PageLoadError(RuntimeError):
    """Raised when a TikTok page cannot be opened within the timeout."""


@dataclass
class ResponseSink:
    """Collect JSON bodies of responses whose URL path contains the marker."""

    marker: str = ""
    bodies: list[dict[str, Any]] = field(default_factory=list)

    def __call__(self, response: Response) -> None:
        if not self.marker or self.marker not in urlparse(response.url).path:
            return
        try:
            body = response.json()
        except Exception:
            # Throttled requests return empty bodies; skipping them is enough.
            return
        if isinstance(body, dict):
            self.bodies.append(body)

    def drain(self) -> list[dict[str, Any]]:
        """Return and clear the bodies captured so far."""
        bodies, self.bodies = self.bodies, []
        return bodies


class TikTokBrowser:
    """One browser tab shared by discovery and comment collection."""

    def __init__(self, page: Page, sink: ResponseSink, headless: bool) -> None:
        self._page = page
        self._sink = sink
        self._headless = headless

    def collect_listing(
        self, url: str, marker: str, scrolls: int
    ) -> list[dict[str, Any]]:
        """Open a search or hashtag page, scroll it, and return listing responses."""
        self._listen(marker)
        self._open(url)
        for _ in range(scrolls):
            self._scroll()
        return self._sink.drain()

    def warm_up(self) -> None:
        """Open the home page once so the session carries TikTok's guest cookies."""
        self._open(TIKTOK.home_url)

    def iter_comment_pages(self, video_id: str) -> Iterator[dict[str, Any]]:
        """Yield comment pages from TikTok's comment endpoint within this session."""
        cursor = 0
        while True:
            body = self._get_comment_page(video_id, cursor)
            yield body
            comments = body.get("comments") or []
            if not comments or not body.get("has_more"):
                return
            cursor = int(body.get("cursor") or cursor + len(comments))
            self._page.wait_for_timeout(TIKTOK.scroll_pause_ms)

    def pause(self) -> None:
        """Wait between videos so the request rate stays close to a human's."""
        self._page.wait_for_timeout(TIKTOK.pause_between_videos_ms)

    def _listen(self, marker: str) -> None:
        self._sink.marker = marker
        self._sink.drain()

    def _open(self, url: str) -> None:
        try:
            self._page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=TIKTOK.navigation_timeout_ms,
            )
        except PlaywrightError as error:
            raise PageLoadError(f"Could not open {url}: {error}") from error
        self._page.wait_for_timeout(TIKTOK.page_settle_ms)
        self._wait_out_captcha()

    def _get_comment_page(self, video_id: str, cursor: int) -> dict[str, Any]:
        """Request one comment page with the session's own cookies and user agent."""
        params = {
            "aweme_id": video_id,
            "cursor": cursor,
            "count": TIKTOK.comment_page_size,
            "aid": TIKTOK.web_app_id,
        }
        try:
            response = self._page.context.request.get(
                TIKTOK.comment_api_url,
                params=params,
                timeout=TIKTOK.navigation_timeout_ms,
            )
            body = response.json()
        except (PlaywrightError, ValueError) as error:
            raise PageLoadError(
                f"Comments of {video_id} unavailable: {error}"
            ) from error
        status = body.get("status_code") if isinstance(body, dict) else "invalid"
        if not response.ok or status not in (0, None):
            raise PageLoadError(
                f"Comments of {video_id} refused: HTTP {response.status}, "
                f"status_code={status}"
            )
        return body

    def _scroll(self) -> None:
        self._page.mouse.wheel(0, TIKTOK.scroll_pixels)
        self._page.wait_for_timeout(TIKTOK.scroll_pause_ms)
        self._wait_out_captcha()

    def _captcha_visible(self) -> bool:
        return self._page.locator(TIKTOK.captcha_selector).first.is_visible()

    def _wait_out_captcha(self) -> None:
        """Pause for a person to solve a CAPTCHA; it is never solved in code."""
        if not self._captcha_visible():
            return
        if self._headless:
            raise CaptchaBlockedError("CAPTCHA in headless mode; run with a window.")
        logger.warning(
            "CAPTCHA shown: solve it in the browser window (waiting up to %ds).",
            TIKTOK.captcha_wait_seconds,
        )
        deadline = time.monotonic() + TIKTOK.captcha_wait_seconds
        while time.monotonic() < deadline:
            self._page.wait_for_timeout(2000)
            if not self._captcha_visible():
                return
        raise CaptchaBlockedError("CAPTCHA not solved in time; stopping.")


@contextmanager
def open_browser(headless: bool = TIKTOK.headless) -> Iterator[TikTokBrowser]:
    """Launch Chromium with an Indonesian locale and yield a ready browser tab."""
    width, height = TIKTOK.viewport_size
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless)
        try:
            context = browser.new_context(
                locale=TIKTOK.locale, viewport={"width": width, "height": height}
            )
            page = context.new_page()
            sink = ResponseSink()
            page.on("response", sink)
            tiktok = TikTokBrowser(page, sink, headless)
            tiktok.warm_up()
            yield tiktok
        finally:
            browser.close()
