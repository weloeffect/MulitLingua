"""
Configuration management for MultiLingua.

Loads from environment variables and .env file.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Load .env from project root (walk up to find it)
_env_path = Path(__file__).resolve().parent
for _ in range(5):
    _env_file = _env_path / ".env"
    if _env_file.exists():
        load_dotenv(_env_file)
        break
    _env_path = _env_path.parent
else:
    load_dotenv()  # Fallback: load from cwd


def _getenv(*names: str, default: Optional[str] = None) -> Optional[str]:
    """
    Return the first environment variable value found.

    Supports new MultiLingua names while keeping backward compatibility with
    the previous LinguaFranca-prefixed variables.
    """
    for name in names:
        value = os.getenv(name)
        if value is not None:
            return value
    return default


def _getenv_bool(*names: str, default: bool = False) -> bool:
    value = _getenv(*names)
    if value is None:
        return default
    return value.strip().lower() in ("true", "1", "yes", "y", "on")


@dataclass
class Config:
    """Runtime configuration loaded from environment."""

    # Default language when not detected or provided (ISO 639-1)
    default_language: str = field(
        default_factory=lambda: _getenv(
            "MULTILINGUA_DEFAULT_LANGUAGE",
            "LINGUAFRANCA_DEFAULT_LANGUAGE",
            default="en",
        )
    )

    # Translation
    translation_endpoint: Optional[str] = field(
        default_factory=lambda: _getenv(
            "MULTILINGUA_TRANSLATION_ENDPOINT",
            "LINGUAFRANCA_TRANSLATION_ENDPOINT",
        )
        or None
    )
    translation_provider: str = field(
        default_factory=lambda: _getenv(
            "MULTILINGUA_TRANSLATION_PROVIDER",
            "LINGUAFRANCA_TRANSLATION_PROVIDER",
            default="libretranslate",
        )
    )
    translation_api_key: Optional[str] = field(
        default_factory=lambda: _getenv(
            "MULTILINGUA_TRANSLATION_API_KEY",
            "LINGUAFRANCA_TRANSLATION_API_KEY",
        )
        or None
    )

    # LLM
    llm_provider: str = field(
        default_factory=lambda: _getenv(
            "MULTILINGUA_LLM_PROVIDER",
            "LINGUAFRANCA_LLM_PROVIDER",
            default="openai",
        )
    )
    llm_model: str = field(
        default_factory=lambda: _getenv(
            "MULTILINGUA_LLM_MODEL",
            "LINGUAFRANCA_LLM_MODEL",
            default="gpt-4o-mini",
        )
    )
    openai_api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("OPENAI_API_KEY") or None
    )

    # Logging
    log_level: str = field(
        default_factory=lambda: (
            _getenv("MULTILINGUA_LOG_LEVEL", "LINGUAFRANCA_LOG_LEVEL", default="INFO")
            or "INFO"
        ).upper()
    )
    log_sensitive: bool = field(
        default_factory=lambda: _getenv_bool(
            "MULTILINGUA_LOG_SENSITIVE",
            "LINGUAFRANCA_LOG_SENSITIVE",
            default=False,
        )
    )

    # API
    api_host: str = field(
        default_factory=lambda: _getenv(
            "MULTILINGUA_API_HOST",
            "LINGUAFRANCA_API_HOST",
            default="0.0.0.0",
        )
    )
    api_port: int = field(
        default_factory=lambda: int(
            _getenv("MULTILINGUA_API_PORT", "LINGUAFRANCA_API_PORT", default="8000")
            or "8000"
        )
    )


_config: Optional[Config] = None


def get_config() -> Config:
    """Return the global config instance (lazy-loaded)."""
    global _config
    if _config is None:
        _config = Config()
    return _config


def reset_config() -> None:
    """Reset config (useful for tests)."""
    global _config
    _config = None
