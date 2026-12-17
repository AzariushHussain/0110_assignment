import logging
from os import getenv


def get_logger() -> logging.Logger:
    """Return the backend logger, respecting existing logging configuration."""
    logging.basicConfig(
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    logger = logging.getLogger("backend")
    logger.setLevel(getenv("LOG_LEVEL", "INFO").upper())
    return logger
