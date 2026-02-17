"""Tests for configuration management."""

from multilingua.utils.config import Config, get_config, reset_config


def teardown_function():
    reset_config()


def test_config_loads_defaults(monkeypatch):
    """Config loads default values when env vars are unset."""
    for key in [
        "MULTILINGUA_DEFAULT_LANGUAGE",
        "MULTILINGUA_LLM_PROVIDER",
        "MULTILINGUA_LOG_LEVEL",
    ]:
        monkeypatch.delenv(key, raising=False)

    reset_config()
    config = get_config()

    assert config.default_language == "en"
    assert config.llm_provider == "openai"
    assert config.log_level == "INFO"
    assert config.api_port == 8000


def test_config_respects_env(monkeypatch):
    """Config respects environment variables."""
    monkeypatch.setenv("MULTILINGUA_DEFAULT_LANGUAGE", "ar")
    monkeypatch.setenv("MULTILINGUA_LOG_LEVEL", "DEBUG")
    reset_config()
    config = get_config()

    assert config.default_language == "ar"
    assert config.log_level == "DEBUG"
