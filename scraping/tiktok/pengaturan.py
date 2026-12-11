"""Pengaturan arsip scraping TikTok: lokasi file, skema kolom, dan parameter Playwright."""

from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
DATA_RAW: Path = PROJECT_ROOT / "data" / "raw"
DATA_ARSIP: Path = PROJECT_ROOT / "data" / "arsip_scraping"


@dataclass(frozen=True)
class ProjectPaths:
    """Lokasi file mentah dan state scraping TikTok."""

    raw_videos_csv: Path = DATA_RAW / "tt_videos.csv"
    raw_comments_csv: Path = DATA_RAW / "tt_comments_raw.csv"
    raw_video_probes_csv: Path = DATA_RAW / "tt_video_probes.csv"
    candidates_csv: Path = DATA_ARSIP / "tt_candidates.csv"
    scrape_checkpoint_json: Path = DATA_ARSIP / "tt_scrape_checkpoint.json"


@dataclass(frozen=True)
class SchemaConfig:
    """Canonical dataset column names shared across pipeline stages."""

    comment_id: str = "comment_id"
    video_id: str = "video_id"
    raw_video_columns: tuple[str, ...] = (
        "video_id",
        "video_url",
        "video_desc",
        "creator_hash",
        "video_category",
        "source",
        "comment_count",
        "play_count",
        "published_at",
        "scraped_at",
    )
    raw_comment_columns: tuple[str, ...] = (
        "comment_id",
        "video_id",
        "video_url",
        "video_desc",
        "creator_hash",
        "video_category",
        "text_original",
        "like_count",
        "reply_count",
        "is_reply",
        "parent_comment_id",
        "published_at",
        "author_hash",
        "scraped_at",
    )
    video_probe_columns: tuple[str, ...] = (
        "video_id",
        "video_category",
        "source",
        "comment_count",
        "probe_status",
        "probed_count",
        "flagged_count",
        "brand_hit_count",
        "math_alnum_count",
        "probe_score",
        "passed_threshold",
        "probed_at",
    )


@dataclass(frozen=True)
class TikTokScrapingConfig:
    """Playwright settings for polite guest collection of public TikTok comments."""

    home_url: str = "https://www.tiktok.com/"
    search_url: str = "https://www.tiktok.com/search/video?q={query}"
    hashtag_url: str = "https://www.tiktok.com/tag/{tag}"
    # The "@_" placeholder redirects to the real creator, so no handle is stored.
    video_url: str = "https://www.tiktok.com/@_/video/{video_id}"
    search_api_marker: str = "/api/search/item/full/"
    hashtag_api_marker: str = "/api/challenge/item_list/"
    # Unsigned endpoint the web page itself calls; requested in-session, no forging.
    comment_api_url: str = "https://www.tiktok.com/api/comment/list/"
    comment_page_size: int = 50
    web_app_id: int = 1988
    captcha_selector: str = ".captcha-verify-container"
    locale: str = "id-ID"
    viewport_size: tuple[int, int] = (1366, 900)
    # Headless sessions get a puzzle CAPTCHA immediately; a visible window does not.
    headless: bool = False
    navigation_timeout_ms: int = 45000
    page_settle_ms: int = 6000
    scroll_pause_ms: int = 2500
    scroll_pixels: int = 1800
    discovery_scrolls: int = 4
    pause_between_videos_ms: int = 4000
    captcha_wait_seconds: int = 180
    # Judol-dense videos found by jargon queries are small (about 30-110 comments).
    min_comment_count: int = 20
    probe_comment_count: int = 60
    max_comments_per_video: int = 500
    max_videos_per_run: int = 60
    env_salt_var: str = "AUTHOR_HASH_SALT"
    # Search blocks explicit terms ("slot", "judol"); jargon terms still list videos.
    queries: dict[str, tuple[str, ...]] = field(
        default_factory=lambda: {
            "jargon_judol": (
                "maxwin",
                "rtp",
                "gacor",
                "scatter",
                "togel",
                "bandar",
                "deposit",
                "jackpot",
            ),
            "game_slot": ("mahjong ways", "gates of olympus", "sweet bonanza"),
            "gaming": ("mobile legends",),
            "olahraga": ("timnas indonesia",),
            "berita": ("berita viral hari ini",),
        }
    )
    hashtags: dict[str, tuple[str, ...]] = field(
        default_factory=lambda: {
            "jargon_judol": ("maxwin", "gacor", "rtp"),
        }
    )


PATHS = ProjectPaths()
SCHEMA = SchemaConfig()
TIKTOK = TikTokScrapingConfig()
