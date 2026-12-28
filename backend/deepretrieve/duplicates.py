"""Supplement byte identity with advisory matches on extracted PDF text."""

from functools import lru_cache
from hashlib import sha256
import logging
from pathlib import Path
from unicodedata import normalize

from pypdf import PdfReader


TEXT_KEY = "text_sha256_v1"
log = logging.getLogger(__name__)


def text_fingerprint(path: Path) -> str | None:
    """Ignore layout whitespace but preserve word boundaries, case and symbols."""
    digest = sha256()
    has_text = False
    try:
        with path.open("rb") as stream:
            reader = PdfReader(stream, strict=True)
            for page in reader.pages:
                text = " ".join(normalize("NFC", page.extract_text()).split())
                if text:
                    if has_text:
                        digest.update(b" ")
                    digest.update(text.encode("utf-8"))
                    has_text = True
    except Exception:
        # A valid PDF can have an unreadable text layer. Never hash partial text.
        log.warning("PDF text comparison unavailable", exc_info=True)
        return None
    return digest.hexdigest() if has_text else None


@lru_cache(maxsize=256)
def legacy_fingerprint(path: Path, modified_ns: int, size: int) -> str | None:
    """Cache only the digest for older records, invalidated by file changes."""
    return text_fingerprint(path)
