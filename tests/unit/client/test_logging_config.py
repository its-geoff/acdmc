"""Tests for the logging configuration module."""

# Standard library imports
import logging
from collections.abc import Iterator

import pytest

# Local imports
import logging_config


@pytest.fixture
def isolated_logger() -> Iterator[logging.Logger]:
    """Provide the shared logger with isolated handlers and settings."""
    logger = logging_config.get_logger()
    previous_handlers = logger.handlers[:]
    previous_level = logger.level
    previous_propagate = logger.propagate

    logger.handlers.clear()

    yield logger

    logger.handlers.clear()
    logger.handlers.extend(previous_handlers)
    logger.setLevel(previous_level)
    logger.propagate = previous_propagate


def test_get_logger_returns_shared_logger() -> None:
    """Test that get_logger returns the same shared logger instance."""
    assert logging_config.get_logger() is logging.getLogger(logging_config.LOGGER_NAME)
    assert logging_config.get_logger() is logging_config.get_logger()


def test_configure_logging_sets_level_and_handler(isolated_logger: logging.Logger) -> None:
    """Test that configure_logging configures the shared logger."""
    logger = logging_config.configure_logging(logging.DEBUG)

    assert logger is isolated_logger
    assert logger.level == logging.DEBUG
    assert logger.propagate is False
    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.StreamHandler)


def test_configure_logging_does_not_duplicate_handlers(isolated_logger: logging.Logger) -> None:
    """Test that repeated configuration does not add duplicate handlers."""
    logging_config.configure_logging(logging.INFO)
    logging_config.configure_logging(logging.WARNING)

    assert len(isolated_logger.handlers) == 1
    assert isolated_logger.level == logging.WARNING


def test_supported_log_levels(
        isolated_logger: logging.Logger,
        capsys: pytest.CaptureFixture[str]) -> None:
    """Test that the shared logger emits debug, info, warning, and error records."""
    logger = logging_config.configure_logging(logging.DEBUG)

    logger.debug("debug message")
    logger.info("info message")
    logger.warning("warning message")
    logger.error("error message")

    captured = capsys.readouterr()

    assert "DEBUG" in captured.err
    assert "INFO" in captured.err
    assert "WARNING" in captured.err
    assert "ERROR" in captured.err
