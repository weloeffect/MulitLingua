"""Tests for the translation layer (Phase 1)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pytest

from multilingua.translation import (
    DetectionResult,
    LibreTranslateProvider,
    TranslationError,
    TranslationProvider,
    TranslationResult,
    detect_language,
    get_default_translation_provider,
    safe_translate_to_english,
    translate_to_english,
)
from multilingua.utils.config import reset_config


@dataclass
class DummyProvider(TranslationProvider):
    """Simple in-memory provider used for tests."""

    detected_language: str = "ar"

    def detect_language(self, text: str) -> DetectionResult:  # type: ignore[override]
        # Pretend everything is Arabic with high confidence.
        return DetectionResult(language=self.detected_language, confidence=0.99)

    def translate(  # type: ignore[override]
        self,
        text: str,
        *,
        source_language: Optional[str],
        target_language: str,
    ) -> TranslationResult:
        # Fake translation by uppercasing and tagging.
        return TranslationResult(
            text=f"{text.upper()} ({source_language}->{target_language})",
            source_language=source_language or "auto",
            target_language=target_language,
        )


def test_detect_language_uses_provider_and_normalises_code():
    provider = DummyProvider(detected_language="AR")
    result = detect_language("مرحبا", provider=provider)

    assert isinstance(result, DetectionResult)
    assert result.language == "ar"  # normalised ISO 639-1
    assert 0.0 < result.confidence <= 1.0


def test_translate_to_english_with_explicit_source_language():
    provider = DummyProvider(detected_language="ar")

    result = translate_to_english("مرحبا", source_language="AR", provider=provider)

    assert isinstance(result, TranslationResult)
    assert result.target_language == "en"
    # Source language is normalised to lowercase.
    assert result.source_language == "ar"
    assert "AR->en".lower() in result.text.lower()


def test_translate_to_english_with_auto_detection():
    provider = DummyProvider(detected_language="ar")

    result = translate_to_english("مرحبا", provider=provider)

    assert isinstance(result, TranslationResult)
    assert result.target_language == "en"
    assert result.source_language == "ar"  # comes from detection


def test_translate_to_english_rejects_invalid_language_code():
    provider = DummyProvider(detected_language="ar")

    with pytest.raises(TranslationError):
        translate_to_english("hello", source_language="english", provider=provider)


def test_safe_translate_to_english_falls_back_on_error():
    class FailingProvider(DummyProvider):
        def detect_language(self, text: str) -> DetectionResult:  # type: ignore[override]
            raise TranslationError("boom")

    provider = FailingProvider()

    result = safe_translate_to_english("hello", provider=provider)

    assert isinstance(result, TranslationResult)
    # Original text is returned when translation fails.
    assert result.text == "hello"
    # Still claims to be English output per contract.
    assert result.target_language == "en"
    assert result.source_language == "en"


def test_get_default_translation_provider_uses_libretranslate_when_configured(monkeypatch):
    """
    get_default_translation_provider should construct a LibreTranslateProvider
    when a translation endpoint is configured.

    This test only checks construction; it does not perform any network I/O.
    """
    monkeypatch.setenv("MULTILINGUA_TRANSLATION_ENDPOINT", "http://localhost:5000")
    reset_config()

    provider = get_default_translation_provider()

    assert isinstance(provider, LibreTranslateProvider)

