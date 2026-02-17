"""
Translation layer - pluggable providers for user language ↔ English.

This package exposes:
- Core interfaces and data models
- A LibreTranslate-based provider
- High-level translation helpers
- A factory for obtaining the default provider from configuration
"""

from .interfaces import DetectionResult, TranslationError, TranslationProvider, TranslationResult
from .libretranslate import LibreTranslateProvider, get_default_translation_provider
from .service import detect_language, safe_translate_to_english, translate_to_english

__all__ = [
    "DetectionResult",
    "TranslationError",
    "TranslationProvider",
    "TranslationResult",
    "LibreTranslateProvider",
    "get_default_translation_provider",
    "detect_language",
    "translate_to_english",
    "safe_translate_to_english",
]
