"""Pengaturan arsip scraping YouTube (Data API v3): lokasi file, skema kolom, kuota, dan kueri."""

from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
DATA_RAW: Path = PROJECT_ROOT / "data" / "raw"
DATA_ARSIP: Path = PROJECT_ROOT / "data" / "arsip_scraping"


@dataclass(frozen=True)
class ProjectPaths:
    """Lokasi file mentah dan state scraping YouTube."""

    raw_videos_csv: Path = DATA_RAW / "yt_videos.csv"
    raw_comments_csv: Path = DATA_RAW / "yt_comments_raw.csv"
    raw_video_probes_csv: Path = DATA_RAW / "yt_video_probes.csv"
    scrape_checkpoint_json: Path = DATA_ARSIP / "yt_scrape_checkpoint.json"
    targeted_candidates_csv: Path = DATA_ARSIP / "yt_targeted_candidates.csv"
    targeted_checkpoint_json: Path = DATA_ARSIP / "yt_targeted_checkpoint.json"


@dataclass(frozen=True)
class SchemaConfig:
    """Canonical dataset column names shared across pipeline stages."""

    comment_id: str = "comment_id"
    video_id: str = "video_id"
    raw_video_columns: tuple[str, ...] = (
        "video_id",
        "title",
        "channel_id",
        "category",
        "query",
        "scraped_at",
    )
    raw_comment_columns: tuple[str, ...] = (
        "comment_id",
        "video_id",
        "video_title",
        "channel_id",
        "video_category",
        "text_original",
        "like_count",
        "reply_count",
        "is_reply",
        "published_at",
        "updated_at",
        "author_hash",
        "scraped_at",
    )
    candidate_video_columns: tuple[str, ...] = (
        *raw_video_columns,
        "view_count",
        "comment_count",
    )
    video_probe_columns: tuple[str, ...] = (
        "video_id",
        "channel_id",
        "category",
        "query",
        "view_count",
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
class ScrapingConfig:
    """Configuration for YouTube Data API v3 discovery and comment collection."""

    region_code: str = "ID"
    relevance_language: str = "id"
    default_per_query: int = 10
    default_max_comments: int = 150
    search_page_limit: int = 50
    comment_page_limit: int = 100
    search_quota_cost: int = 100
    comment_threads_quota_cost: int = 1
    comments_list_quota_cost: int = 1
    videos_list_quota_cost: int = 1
    playlist_items_quota_cost: int = 1
    videos_list_batch_size: int = 50
    search_orders: tuple[str, ...] = ("date", "relevance", "viewCount")
    video_durations: tuple[str, ...] = ("any", "short", "medium", "long")
    event_types: tuple[str, ...] = ("completed", "live", "upcoming")
    daily_quota_budget: int = 10000
    max_retries: int = 4
    base_backoff_seconds: float = 1.5
    backoff_multiplier: float = 2.0
    env_api_key_var: str = "YOUTUBE_API_KEY"
    env_salt_var: str = "AUTHOR_HASH_SALT"
    default_queries: dict[str, tuple[str, ...]] = field(
        default_factory=lambda: {
            "berita_pemerintah": (
                "berita terkini indonesia hari ini",
                "komdigi judi online blokir",
            ),
            "olahraga": (
                "highlight timnas indonesia terbaru",
                "liga 1 indonesia cuplikan gol",
            ),
            "hiburan": (
                "podcast viral indonesia terbaru",
                "podcast artis indonesia populer",
            ),
            "gaming": (
                "mobile legends turnamen indonesia",
                "live streaming game indonesia",
            ),
            "musik": (
                "lagu indonesia viral terbaru",
                "official music video indonesia",
            ),
            "edukasi": (
                "belajar data science python indonesia",
                "kuliah umum teknologi ai indonesia",
            ),
        }
    )


@dataclass(frozen=True)
class JudolProbeConfig:
    """Indicator vocabulary used only to rank videos for collection, never to label."""

    keywords: tuple[str, ...] = tuple(
        "maxwin,gacor,scatter,jackpot,jepe,jp,wd,withdraw,depo,deposit,slot,togel,"
        "zeus,olympus,mahjong,rtp,bonus new member,link di bio,cek bio".split(",")
    )
    leet_from: str = "43105@"
    leet_to: str = "aeiosa"
    # Site names such as pulau777, dora77, or mona4d; repeated digits avoid
    # matching ordinary tags like mplids16 or covid19.
    brand_pattern: str = r"\b[a-z]{3,}(?:(\d)\1{1,3}|4d)\b"
    compact_keyword_min_length: int = 5
    math_alphanumeric_range: tuple[int, int] = (0x1D400, 0x1D7FF)
    min_flagged_comments: int = 3
    min_probe_score: float = 0.03


@dataclass(frozen=True)
class TargetedScrapingConfig:
    """Defaults for two-stage targeted collection: probe many videos, harvest few."""

    per_query: int = 50
    min_comment_count: int = 100
    probe_page_size: int = 100
    max_probe_videos: int = 1500
    expand_top_channels: int = 15
    uploads_per_channel: int = 50
    max_harvest_videos: int = 40
    max_comments_per_video: int = 500
    channel_uploads_query_prefix: str = "channel_uploads:"
    queries: dict[str, tuple[str, ...]] = field(
        default_factory=lambda: {
            "gaming": (
                "live free fire indonesia",
                "live mobile legends push rank",
                "streamer main game horor indonesia",
            ),
            "hiburan": (
                "prank viral indonesia",
                "potongan sinetron indonesia viral",
                "kisah horor nyata indonesia",
                "video lucu viral indonesia shorts",
                "podcast artis viral indonesia",
            ),
            "musik": ("dangdut koplo terbaru live", "lagu galau viral indonesia"),
            "olahraga": (
                "live streaming timnas indonesia",
                "highlight sepak bola indonesia viral",
            ),
            "berita_pemerintah": ("berita kriminal viral indonesia",),
            "edukasi": ("cara dapat uang dari hp tanpa modal",),
        }
    )


PATHS = ProjectPaths()
SCHEMA = SchemaConfig()
SCRAPING = ScrapingConfig()
PROBE = JudolProbeConfig()
TARGETED = TargetedScrapingConfig()
