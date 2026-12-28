"""Console logging for DeepRetrieve and its submodules."""

import logging

from .config import load_settings


def configure_logging() -> logging.Logger:
    """Apply the configured level at startup without changing the root logger."""
    logger = logging.getLogger("deepretrieve")
    logger.setLevel(load_settings().log_level)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
        )
        logger.addHandler(handler)

    return logger
