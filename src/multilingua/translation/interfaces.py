"""
Translation interfaces and core types for MultiLingua.

This module defines the abstract `TranslationProvider` interface used by the
framework, along with simple result models and error types.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol, runtime_checkable


@dataclass(frozen=True)
class DetectionResult:
    """Result of language detection."""

    language: str  # ISO 639-1 code, e.g. "en", "ar"
    confidence: float  # 0.0–1.0


@dataclass(frozen=True)
class TranslationResult:
    """Result of a translation operation."""

    text: str
    source_language: str  # ISO 639-1
    target_language: str  # ISO 639-1


class TranslationError(Exception):
    """Raised when a translation operation fails."""

    def __init__(self, message: str, *, cause: Optional[BaseException] = None) -> None:
        super().__init__(message)
        self.cause = cause


@runtime_checkable
class TranslationProvider(Protocol):
    """
    Interface for translation providers.

    Implementations must be stateless or externally configurable so that they
    can be safely reused across requests.
    """

    def detect_language(self, text: str) -> DetectionResult:
        """
        Detect the language of the given text.

        Returns a `DetectionResult` with ISO 639-1 language code.
        """

    def translate(
        self,
        text: str,
        *,
        source_language: Optional[str],
        target_language: str,
    ) -> TranslationResult:
        """
        Translate text from `source_language` to `target_language`.

        If `source_language` is None, the provider may perform its own
        detection, but the recommended pattern is to call `detect_language`
        first and then pass the detected code here.
        """

