"""Unit tests for TikTok response parsing, privacy hashing, and CSV appends."""

import json
from pathlib import Path

import pandas as pd
import pytest

from src.config import SCHEMA
from src.scraping.privacy import hash_identifier, load_author_salt
from src.scraping.tiktok_parsing import (
    epoch_to_iso,
    has_more_comments,
    parse_comment_page,
    parse_video_items,
)
from src.utils.io import append_new_rows

SEARCH_BODY = {
    "item_list": [
        {
            "id": "7001",
            "desc": "prank lucu #fyp",
            "createTime": 1764633600,
            "author": {"id": "111", "uniqueId": "secret_creator", "nickname": "Nama"},
            "stats": {"commentCount": 4200, "playCount": 90000},
        },
        {"desc": "item without id is skipped"},
    ]
}
HASHTAG_BODY = {
    "itemList": [
        {
            "id": "7002",
            "author": {"secUid": "MS4w"},
            "statsV2": {"commentCount": "15", "playCount": "300"},
        }
    ]
}
COMMENT_BODY = {
    "cursor": 20,
    "has_more": 1,
    "comments": [
        {
            "cid": "c1",
            "text": "  G4C0R \U0001d413\U0001d40e\U0001d413\U0001d40e  ",
            "create_time": 1764633700,
            "digg_count": 3,
            "reply_comment_total": 2,
            "user": {"uid": "u1", "unique_id": "spam_handle", "nickname": "Bot"},
            "reply_comment": [
                {"cid": "r1", "text": "cek bio", "user": {"uid": "u2"}},
            ],
        },
        {"text": "comment without cid is skipped"},
    ],
}


def test_parse_video_items_supports_search_and_hashtag_shapes() -> None:
    """Both item_list/stats and itemList/statsV2 shapes map to the raw schema."""
    rows = parse_video_items([SEARCH_BODY, HASHTAG_BODY], "hiburan", "search:x", "s")
    assert [row["video_id"] for row in rows] == ["7001", "7002"]
    assert list(rows[0]) == list(SCHEMA.raw_video_columns)
    assert rows[0]["video_url"] == "https://www.tiktok.com/@_/video/7001"
    assert (rows[0]["comment_count"], rows[1]["comment_count"]) == (4200, 15)
    assert rows[0]["published_at"].startswith("2025-12-02")
    assert "secret_creator" not in json.dumps(rows)
    assert rows[0]["creator_hash"] == hash_identifier("111", "s")


def test_parse_comment_page_keeps_text_and_hides_identity() -> None:
    """Original text is untouched, inline replies are linked, no handle is kept."""
    video = {"video_id": "7001", "video_url": "u", "video_category": "hiburan"}
    rows = parse_comment_page(COMMENT_BODY, video, "salt")
    assert [row["comment_id"] for row in rows] == ["c1", "r1"]
    assert list(rows[0]) == list(SCHEMA.raw_comment_columns)
    assert rows[0]["text_original"] == COMMENT_BODY["comments"][0]["text"]
    assert (rows[0]["is_reply"], rows[1]["is_reply"]) == (False, True)
    assert rows[1]["parent_comment_id"] == "c1"
    serialized = json.dumps(rows)
    assert "spam_handle" not in serialized and "Bot" not in serialized
    assert has_more_comments(COMMENT_BODY)


def test_epoch_to_iso_tolerates_missing_values() -> None:
    """Missing or malformed timestamps become empty strings."""
    assert epoch_to_iso(None) == ""
    assert epoch_to_iso("abc") == ""
    assert epoch_to_iso(0).startswith("1970-01-01")


def test_hashing_is_salted_and_salt_placeholders_rejected(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Hashes depend on the salt, and template salts are refused."""
    assert hash_identifier("u1", "a") == hash_identifier("u1", "a")
    assert hash_identifier("u1", "a") != hash_identifier("u1", "b")
    env_file = tmp_path / ".env"
    env_file.write_text("AUTHOR_HASH_SALT=replace_with_secret\n", encoding="utf-8")
    monkeypatch.delenv("AUTHOR_HASH_SALT", raising=False)
    with pytest.raises(ValueError):
        load_author_salt(env_file)


def test_append_new_rows_keeps_existing_rows(tmp_path: Path) -> None:
    """Only unseen keys are appended; earlier rows are never rewritten."""
    path = tmp_path / "rows.csv"
    columns = ("comment_id", "text")
    assert (
        append_new_rows(path, [{"comment_id": "a", "text": "1"}], "comment_id", columns)
        == 1
    )
    added = append_new_rows(
        path,
        [{"comment_id": "a", "text": "changed"}, {"comment_id": "b", "text": "2"}],
        "comment_id",
        columns,
    )
    saved = pd.read_csv(path, dtype=str)
    assert added == 1
    assert saved.to_dict(orient="records") == [
        {"comment_id": "a", "text": "1"},
        {"comment_id": "b", "text": "2"},
    ]
