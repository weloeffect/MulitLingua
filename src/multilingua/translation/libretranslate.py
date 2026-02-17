"""
LibreTranslate-based translation provider.

This implements the `TranslationProvider` interface using a LibreTranslate
compatible HTTP API (https://libretranslate.com/docs/).
"""

from __future__ import annotations

from typing import Optional

import httpx

from multilingua.utils.config import get_config
from multilingua.utils.logging_config import get_logger

from .interfaces import DetectionResult, TranslationError, TranslationProvider, TranslationResult


class LibreTranslateProvider(TranslationProvider):
    """
    Translation provider backed by a LibreTranslate-compatible server.

    Configuration is read from MultiLingua's `Config`:
    - `translation_endpoint`: base URL of the service (e.g. http://localhost:5000)
    - `translation_api_key`: optional API key
    """

    def __init__(
        self,
        *,
        endpoint: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: float = 10.0,
    ) -> None:
        config = get_config()
        self._endpoint = (endpoint or config.translation_endpoint or "").rstrip("/")
        if not self._endpoint:
            raise TranslationError(
                "LibreTranslate endpoint is not configured. "
                "Set MULTILINGUA_TRANSLATION_ENDPOINT (or legacy LINGUAFRANCA_TRANSLATION_ENDPOINT)."
            )

        self._api_key = api_key or config.translation_api_key
        self._timeout = timeout
        self._logger = get_logger("translation.libretranslate")

    def _post(self, path: str, json: dict) -> httpx.Response:
        url = f"{self._endpoint}{path}"
        try:
            self._logger.debug("LibreTranslate request", extra={"url": url, "payload_keys": list(json.keys())})
            resp = httpx.post(url, json=json, timeout=self._timeout)
        except Exception as exc:  # pragma: no cover - network failure path
            self._logger.error("LibreTranslate request failed", exc_info=exc)
            raise TranslationError("LibreTranslate request failed", cause=exc) from exc

        if resp.status_code >= 400:
            self._logger.error(
                "LibreTranslate returned error status",
                extra={"status_code": resp.status_code, "body": resp.text[:500]},
            )
            raise TranslationError(
                f"LibreTranslate HTTP {resp.status_code}: {resp.text[:200]}"
            )
        return resp

    def detect_language(self, text: str) -> DetectionResult:
        """Detect the language of the given text."""
        payload: dict = {"q": text}
        if self._api_key:
            payload["api_key"] = self._api_key

        resp = self._post("/detect", json=payload)

        try:
            data = resp.json()
        except ValueError as exc:
            raise TranslationError("Invalid JSON from LibreTranslate /detect", cause=exc) from exc

        # LibreTranslate returns a list of detections; take the best one.
        if not isinstance(data, list) or not data:
            raise TranslationError("Unexpected response format from LibreTranslate /detect")

        best = max(
            data,
            key=lambda item: float(item.get("confidence", 0.0)),
        )
        language = str(best.get("language", "")).lower()
        confidence = float(best.get("confidence", 0.0))

        if not language:
            raise TranslationError("LibreTranslate /detect did not return a language")

        return DetectionResult(language=language, confidence=confidence)

    def translate(
        self,
        text: str,
        *,
        source_language: Optional[str],
        target_language: str,
    ) -> TranslationResult:
        """
        Translate text from `source_language` to `target_language`.

        If `source_language` is None or "auto", LibreTranslate will auto-detect.
        """
        source = source_language or "auto"

        payload: dict = {
            "q": text,
            "source": source,
            "target": target_language,
            "format": "text",
        }
        if self._api_key:
            payload["api_key"] = self._api_key

        resp = self._post("/translate", json=payload)

        try:
            data = resp.json()
        except ValueError as exc:
            raise TranslationError("Invalid JSON from LibreTranslate /translate", cause=exc) from exc

        translated = data.get("translatedText")
        detected_source = data.get("detectedLanguage") or source

        if not isinstance(translated, str):
            raise TranslationError("Unexpected response format from LibreTranslate /translate")

        return TranslationResult(
            text=translated,
            source_language=str(detected_source).lower(),
            target_language=target_language.lower(),
        )


def get_default_translation_provider() -> TranslationProvider:
    """
    Construct the default translation provider based on configuration.

    For Phase 1 this always returns `LibreTranslateProvider`, but the factory
    function allows future provider types to be selected via config.
    """
    return LibreTranslateProvider()

