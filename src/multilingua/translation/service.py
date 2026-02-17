"""
High-level translation helpers built on top of providers.

These helpers:
- Normalise language codes to ISO 639-1
- Auto-detect language when not provided
- Provide safe variants that fall back to English on error
"""

from __future__ import annotations

from typing import Optional

from multilingua.utils.logging_config import get_logger

from .interfaces import DetectionResult, TranslationError, TranslationProvider, TranslationResult
from .libretranslate import get_default_translation_provider

_logger = get_logger("translation.service")


def _normalize_language(code: Optional[str]) -> Optional[str]:
    """
    Normalise a language code to lowercase ISO 639-1.

    Returns None for empty/whitespace values. Raises TranslationError if the
    code does not look like a valid ISO 639-1 language code.
    """
    if code is None:
        return None
    value = code.strip().lower()
    if not value:
        return None
    if len(value) != 2 or not value.isalpha():
        raise TranslationError(
            f"Invalid language code {code!r}; expected ISO 639-1 (e.g. 'en', 'ar')."
        )
    return value


def detect_language(
    text: str,
    *,
    provider: Optional[TranslationProvider] = None,
) -> DetectionResult:
    """
    Detect the language of `text` using the given provider (or default).
    """
    p = provider or get_default_translation_provider()
    result = p.detect_language(text)
    # Ensure normalised ISO 639-1 code
    return DetectionResult(
        language=_normalize_language(result.language) or "en",
        confidence=result.confidence,
    )


def translate_to_english(
    text: str,
    *,
    source_language: Optional[str] = None,
    provider: Optional[TranslationProvider] = None,
) -> TranslationResult:
    """
    Translate user text to English.

    Behaviour:
    - If `source_language` is provided, it is validated/normalised as ISO 639-1.
    - If `source_language` is None, the provider is first asked to detect the
      language and the detected code is then used for translation.
    """
    p = provider or get_default_translation_provider()

    if source_language is None:
        detection = p.detect_language(text)
        src_lang = _normalize_language(detection.language) or "en"
    else:
        src_lang = _normalize_language(source_language) or "en"

    result = p.translate(text, source_language=src_lang, target_language="en")

    return TranslationResult(
        text=result.text,
        source_language=_normalize_language(result.source_language) or src_lang,
        target_language="en",
    )


def safe_translate_to_english(
    text: str,
    *,
    source_language: Optional[str] = None,
    provider: Optional[TranslationProvider] = None,
) -> TranslationResult:
    """
    Translate to English, but fall back gracefully on error.

    If detection or translation fails with `TranslationError`, this returns a
    `TranslationResult` that:
    - uses the original `text`
    - sets `target_language` to "en"
    - best-effort infers `source_language` (normalised if provided, otherwise "en")

    This satisfies the Phase 1 requirement to "fallback to English on error".
    """
    try:
        return translate_to_english(text, source_language=source_language, provider=provider)
    except TranslationError as exc:
        # Log and fall back to original text as "English".
        _logger.warning(
            "Translation to English failed; falling back to original text.",
            exc_info=exc,
        )
        try:
            src_lang = _normalize_language(source_language) or "en"
        except TranslationError:
            src_lang = "en"

        return TranslationResult(
            text=text,
            source_language=src_lang,
            target_language="en",
        )

