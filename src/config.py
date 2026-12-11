"""Central project configuration, paths, labels, schemas, and default grids."""

from dataclasses import dataclass, field
from pathlib import Path

SEED: int = 42
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

TARGET_LABELS: tuple[str, ...] = ("judol", "spam_lain", "normal")
UNCERTAIN_LABEL: str = "ragu"
LABELING_OPTIONS: tuple[str, ...] = (*TARGET_LABELS, UNCERTAIN_LABEL)
PRIMARY_POSITIVE_LABEL: str = "judol"
PRIMARY_METRICS: tuple[str, ...] = ("f1_macro", "recall_judol")


@dataclass(frozen=True)
class ProjectPaths:
    """Relative filesystem paths anchored to the project root."""

    root: Path = PROJECT_ROOT
    data_raw: Path = PROJECT_ROOT / "data" / "raw"
    data_labeled: Path = PROJECT_ROOT / "data" / "labeled"
    data_processed: Path = PROJECT_ROOT / "data" / "processed"
    models: Path = PROJECT_ROOT / "models"
    reports: Path = PROJECT_ROOT / "reports"
    reports_figures: Path = PROJECT_ROOT / "reports" / "figures"
    reports_tables: Path = PROJECT_ROOT / "reports" / "tables"
    raw_videos_csv: Path = PROJECT_ROOT / "data" / "raw" / "videos.csv"
    raw_comments_csv: Path = PROJECT_ROOT / "data" / "raw" / "comments_raw.csv"
    raw_video_probes_csv: Path = PROJECT_ROOT / "data" / "raw" / "video_probes.csv"
    candidates_csv: Path = PROJECT_ROOT / "data" / "raw" / "_candidates.csv"
    scrape_checkpoint_json: Path = (
        PROJECT_ROOT / "data" / "raw" / "_scrape_checkpoint.json"
    )
    labeled_comments_csv: Path = (
        PROJECT_ROOT / "data" / "labeled" / "comments_labeled.csv"
    )
    train_csv: Path = PROJECT_ROOT / "data" / "processed" / "train.csv"
    test_csv: Path = PROJECT_ROOT / "data" / "processed" / "test.csv"
    unseen_video_test_csv: Path = (
        PROJECT_ROOT / "data" / "processed" / "test_unseen_videos.csv"
    )
    cv_results_csv: Path = PROJECT_ROOT / "reports" / "tables" / "cv_results.csv"
    test_metrics_json: Path = PROJECT_ROOT / "reports" / "tables" / "test_metrics.json"
    indobert_preds_csv: Path = (
        PROJECT_ROOT / "reports" / "tables" / "indobert_preds.csv"
    )
    best_model_joblib: Path = PROJECT_ROOT / "models" / "best_model.joblib"


@dataclass(frozen=True)
class SchemaConfig:
    """Canonical dataset column names shared across pipeline stages."""

    comment_id: str = "comment_id"
    video_id: str = "video_id"
    video_url: str = "video_url"
    video_desc: str = "video_desc"
    creator_hash: str = "creator_hash"
    video_category: str = "video_category"
    text_original: str = "text_original"
    text_norm: str = "text_norm"
    like_count: str = "like_count"
    reply_count: str = "reply_count"
    is_reply: str = "is_reply"
    parent_comment_id: str = "parent_comment_id"
    published_at: str = "published_at"
    author_hash: str = "author_hash"
    scraped_at: str = "scraped_at"
    label: str = "label"
    labeler: str = "labeler"
    cluster_id: str = "cluster_id"
    has_url: str = "has_url"
    has_phone: str = "has_phone"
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
    meta_feature_columns: tuple[str, ...] = (
        "text_length",
        "uppercase_ratio",
        "digit_ratio",
        "non_ascii_ratio",
        "emoji_count",
        "has_url",
        "has_phone",
    )


@dataclass(frozen=True)
class PipelineConfig:
    """Reproducible thresholds for labeling agreement, preparation, and CV."""

    random_state: int = SEED
    overlap_batch_size: int = 300
    kappa_target: float = 0.70
    near_dup_threshold: float = 0.85
    test_size: float = 0.20
    cv_folds: int = 5
    scoring: str = "f1_macro"


@dataclass(frozen=True)
class ModelGridConfig:
    """Default hyperparameter search grids for baseline and candidate models."""

    # Linear models use C regularization; class_weight handles class imbalance.
    logistic_regression: dict[str, tuple[object, ...]] = field(
        default_factory=lambda: {
            "clf__C": (0.1, 1.0, 5.0, 10.0),
            "clf__class_weight": ("balanced", None),
        }
    )
    linear_svc: dict[str, tuple[object, ...]] = field(
        default_factory=lambda: {
            "clf__estimator__C": (0.1, 1.0, 5.0),
            "clf__estimator__class_weight": ("balanced", None),
        }
    )
    complement_nb: dict[str, tuple[object, ...]] = field(
        default_factory=lambda: {
            "clf__alpha": (0.1, 0.5, 1.0),
        }
    )
    random_forest: dict[str, tuple[object, ...]] = field(
        default_factory=lambda: {
            "clf__n_estimators": (200, 400),
            "clf__max_depth": (None, 30),
            "clf__class_weight": ("balanced", None),
        }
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


@dataclass(frozen=True)
class JudolProbeConfig:
    """Indicator vocabulary used only to rank videos for collection, never to label."""

    keywords: tuple[str, ...] = tuple(
        "maxwin,gacor,gacir,scatter,jackpot,jepe,jp,wd,withdraw,depo,deposit,slot,"
        "togel,zeus,olympus,mahjong,rtp,bonus new member,link di bio,cek bio".split(",")
    )
    leet_from: str = "43105@"
    leet_to: str = "aeiosa"
    # Cyrillic/Greek look-alikes (DОRА77 with Cyrillic О and А) folded to Latin.
    confusables_from: str = "АВЕКМНОРСТХЯЬІаеорсухіьмктвнΑΒΕΖΗΙΚΜΝΟΡΤΥΧαιοκτρυν"
    confusables_to: str = "abekmhopctxrbiaeopcyxibmktbhabezhikmnoptyxaioktpuv"
    # Site names like pulau777, mona4d, vikingtoto, pulauwin; repeated digits
    # avoid ordinary tags such as mplids16 or covid19.
    brand_pattern: str = (
        r"\b[a-z]{3,}(?:(\d)\1{1,3}|4d|toto|togel|hoki|win|slot|bet\d*)\b"
    )
    compact_keyword_min_length: int = 5
    math_alphanumeric_range: tuple[int, int] = (0x1D400, 0x1D7FF)
    math_digit_range: tuple[int, int] = (0x1D7CE, 0x1D7FF)
    min_flagged_comments: int = 3
    min_probe_score: float = 0.03


PATHS = ProjectPaths()
SCHEMA = SchemaConfig()
PIPELINE = PipelineConfig()
PARAM_GRIDS = ModelGridConfig()
TIKTOK = TikTokScrapingConfig()
PROBE = JudolProbeConfig()
