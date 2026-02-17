"""Verify package installation and imports."""

import multilingua
from multilingua.utils.config import get_config
from multilingua.utils.logging_config import get_logger


def test_package_version():
    assert multilingua.__version__ == "0.1.0"


def test_imports():
    """Core modules are importable."""
    import multilingua.agent
    import multilingua.translation
    import multilingua.llm
    import multilingua.api
    import multilingua.utils

    assert multilingua.agent is not None
    assert multilingua.translation is not None
    assert multilingua.llm is not None
    assert multilingua.api is not None
    assert multilingua.utils is not None


def test_config_and_logging():
    config = get_config()
    assert config is not None
    assert config.default_language in ("en", "ar")  # may be overridden by env

    logger = get_logger("test")
    assert logger is not None
