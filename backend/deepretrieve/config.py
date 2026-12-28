"""Load local settings with process environment variables taking priority."""

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    log_level: str
    data_dir: Path
    max_pdf_bytes: int
    max_pdf_pages: int


def _positive_limit(values: dict[str, str], key: str, default: int) -> int:
    raw = values.get(key, str(default)).strip()
    if not raw.isdecimal() or int(raw) < 1:
        raise ValueError(f"{key} must be a positive integer")
    return int(raw)


def load_settings() -> Settings:
    """Read simple KEY=VALUE lines from the optional project .env file."""
    values: dict[str, str] = {}
    env_file = PROJECT_ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            key, separator, value = line.partition("=")
            if not separator or not key.strip():
                raise ValueError("Expected KEY=VALUE in .env")
            values[key.strip()] = value.strip()

    values.update(os.environ)
    level = values.get("DEEPRETRIEVE_LOG_LEVEL", "INFO").strip().upper()
    if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        raise ValueError("Invalid DEEPRETRIEVE_LOG_LEVEL")

    directory = values.get("DEEPRETRIEVE_DATA_DIR", "./data").strip()
    if not directory:
        raise ValueError("DEEPRETRIEVE_DATA_DIR cannot be empty")
    return Settings(
        level,
        (PROJECT_ROOT / directory).resolve(),
        _positive_limit(values, "DEEPRETRIEVE_MAX_PDF_BYTES", 50 * 1024 * 1024),
        _positive_limit(values, "DEEPRETRIEVE_MAX_PDF_PAGES", 500),
    )
