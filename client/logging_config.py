"""Logging configuration for the ACDMC application."""

import logging
import sys

LOGGER_NAME = "acdmc"
LOG_FORMAT = "%(asctime)s %(levelname)-8s %(name)s: %(message)s"


def get_logger() -> logging.Logger:
    """Return the shared application logger.

    Returns:
        The shared application logger.
    """
    return logging.getLogger(LOGGER_NAME)


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure and return the shared application logger.

    Args:
        level: The minimum logging level to emit.

    Returns:
        The configured shared application logger.
    """
    logger = get_logger()
    logger.setLevel(level)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logger.addHandler(handler)

    return logger
