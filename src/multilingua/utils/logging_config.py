"""
Structured logging configuration for MultiLingua.

Logs are configurable via MULTILINGUA_LOG_LEVEL.
Sensitive data (API keys, full messages) is not logged in production.
"""

import logging
import sys
from typing import Optional

from lingua_franca.utils.config import get_config


def setup_logging(
    level: Optional[str] = None,
    log_sensitive: Optional[bool] = None,
) -> logging.Logger:
    """
    Configure structured logging and return the root logger.

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR). Defaults to config.
        log_sensitive: Whether to log potentially sensitive data. Defaults to config.
    """
    config = get_config()
    log_level = level or config.log_level
    sensitive = log_sensitive if log_sensitive is not None else config.log_sensitive

    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
        force=True,
    )

    logger = logging.getLogger("multilingua")
    logger.setLevel(numeric_level)

    # Store flag for downstream use (e.g., to decide whether to log message content)
    logger.sensitive_logging_enabled = sensitive  # type: ignore[attr-defined]

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Return a logger for the given module/component.

    Ensures logging is configured if not yet done.
    """
    logger = logging.getLogger(f"multilingua.{name}")
    if not logging.getLogger().handlers:
        setup_logging()
    return logger
