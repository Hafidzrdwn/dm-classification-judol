"""Unit tests for TikTok discovery, probing, resume, and comment harvesting."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import SCHEMA
from src.scraping.scrape_state import ScrapePaths, load_checkpoint, pick_visit_targets
from src.scraping.tiktok_collector import (
    CollectionOptions,
    Source,
    build_sources,
    run_scrape,
)

JUDOL = "Gacor banget di PULAU777, langsung maxwin"
NORMAL = "Lucu banget videonya wkwk"


class FakeBrowser:
    """Scripted stand-in for TikTokBrowser that records what was opened."""

    def __init__(
        self,
        listings: dict[str, list[dict[str, Any]]],
        comment_pages: dict[str, list[dict[str, Any]]],
    ) -> None:
        self.listings = listings
        self.comment_pages = comment_pages
        self.pages_served: dict[str, int] = {}

    def collect_listing(
        self, url: str, marker: str, scrolls: int
    ) -> list[dict[str, Any]]:
        return self.listings.get(url, [])

    def iter_comment_pages(self, video_id: str) -> Iterator[dict[str, Any]]:
        for page in self.comment_pages.get(video_id, []):
            self.pages_served[video_id] = self.pages_served.get(video_id, 0) + 1
            yield page

    def pause(self) -> None:
        return None


def _item(video_id: str, comments: int) -> dict[str, Any]:
    return {
        "id": video_id,
        "author": {"id": f"a{video_id}"},
        "stats": {"commentCount": comments},
    }


def _page(prefix: str, texts: list[str], has_more: bool) -> dict[str, Any]:
    comments = [
        {"cid": f"{prefix}{i}", "text": text, "user": {"uid": f"u{prefix}{i}"}}
        for i, text in enumerate(texts)
    ]
    return {"comments": comments, "has_more": int(has_more)}


def _paths(tmp_path: Path) -> ScrapePaths:
    return ScrapePaths(
        candidates=tmp_path / "_candidates.csv",
        probes=tmp_path / "video_probes.csv",
        videos=tmp_path / "videos.csv",
        comments=tmp_path / "comments_raw.csv",
        checkpoint=tmp_path / "_checkpoint.json",
    )


def _fake_browser(sources: list[Source]) -> FakeBrowser:
    return FakeBrowser(
        listings={
            sources[0].url: [{"item_list": [_item("v1", 900), _item("v2", 500)]}],
            sources[1].url: [],
        },
        comment_pages={
            "v1": [
                _page("a", [JUDOL] * 3 + [NORMAL], has_more=True),
                _page("b", [JUDOL, NORMAL], has_more=False),
            ],
            "v2": [
                _page("n", [NORMAL] * 4, has_more=True),
                _page("m", [NORMAL] * 4, has_more=True),
            ],
        },
    )


def test_run_scrape_keeps_dense_videos_and_resumes(tmp_path: Path) -> None:
    """Only the judol-dense video is kept; sparse ones stop after the probe."""
    paths = _paths(tmp_path)
    sources = build_sources({"hiburan": ("prank",)}, {"hiburan": ("videolucu",)})
    browser = _fake_browser(sources)
    options = CollectionOptions(
        probe_comments=4, max_comments=50, min_comment_count=100
    )

    summary = run_scrape(browser, "salt", sources, "all", options, paths)

    assert (summary.candidates_added, summary.videos_visited) == (2, 2)
    assert (summary.videos_kept, summary.comments_added) == (1, 6)
    assert browser.pages_served["v2"] == 1
    probes = pd.read_csv(paths.probes)
    assert list(probes.columns) == list(SCHEMA.video_probe_columns)
    assert list(probes["passed_threshold"]) == [True, False]
    assert list(pd.read_csv(paths.videos, dtype=str)["video_id"]) == ["v1"]
    comments = pd.read_csv(paths.comments, dtype=str)
    assert list(comments.columns) == list(SCHEMA.raw_comment_columns)
    assert len(comments) == 6
    assert load_checkpoint(paths.checkpoint).completed_sources == ["search:prank"]

    rerun = run_scrape(browser, "salt", sources, "all", options, paths)
    assert (rerun.candidates_added, rerun.videos_visited) == (0, 0)


def test_visit_targets_only_come_from_this_runs_sources() -> None:
    """Unconfigured sources are skipped; earlier sources go before busier later ones."""
    candidates = pd.DataFrame(
        {
            "video_id": ["old", "news", "a", "b", "done", "tiny"],
            "source": [
                "search:prank",
                "search:berita",
                "search:maxwin",
                "search:maxwin",
                "search:maxwin",
                "search:rtp",
            ],
            "comment_count": [90000, 50000, 80, 300, 70, 5],
            "video_desc": ["", "", None, "", "", ""],
        }
    )
    sources = ["search:maxwin", "search:rtp", "search:berita"]
    targets = pick_visit_targets(candidates, {"done"}, sources, 20, 10)
    assert [target["video_id"] for target in targets] == ["b", "a", "news"]
    assert "_priority" not in targets[0]


def test_build_sources_encodes_queries_and_tags() -> None:
    """Queries are URL-encoded and each source carries its API marker."""
    sources = build_sources({"gaming": ("mobile legends",)}, {"musik": ("dangdut",)})
    assert sources[0].key == "search:mobile legends"
    assert sources[0].url.endswith("q=mobile%20legends")
    assert sources[1].url.endswith("/tag/dangdut")
    assert sources[0].marker != sources[1].marker
