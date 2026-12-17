"""Salted hashing of TikTok account identifiers so no username is ever stored."""

import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv

from scraping.tiktok.pengaturan import TIKTOK

_PLACEHOLDER_PREFIXES = ("your_", "replace_with_")
_ANONYMOUS_ID = "anonymous_account"


def load_author_salt(env_path: Path | None = None) -> str:
    """Load and validate the secret hashing salt from .env."""
    load_dotenv(dotenv_path=env_path, override=False)
    salt = (os.getenv(TIKTOK.env_salt_var) or "").strip()
    if not salt or salt.startswith(_PLACEHOLDER_PREFIXES):
        raise ValueError(f"Missing valid {TIKTOK.env_salt_var} in environment.")
    return salt


def hash_identifier(account_id: str | None, salt: str) -> str:
    """Return a SHA-256 hex digest of a salted account identifier."""
    if not salt:
        raise ValueError("Hashing salt must be non-empty.")
    payload = f"{salt}:{account_id or _ANONYMOUS_ID}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
