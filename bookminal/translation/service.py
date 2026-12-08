from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

from .cache import TranslationCache
from .chunker import split_text
from .engine import ONNXTranslationEngine
from .models import ModelManager


class TranslationCancelled(Exception):
    pass


class TranslationService:
    def __init__(self, model_manager: ModelManager | None = None, cache_path: Path | None = None):
        self.models = model_manager or ModelManager()
        self.cache = TranslationCache(cache_path or Path.home() / ".local" / "share" / "bookminal" / "translations.sqlite3")
        self._engines: dict[str, ONNXTranslationEngine] = {}

    def model_status(self, model_id: str) -> dict:
        try:
            path = self.models.model_path(model_id)
            return {"id": model_id, "installed": True, "path": str(path)}
        except (FileNotFoundError, ValueError) as exc:
            return {"id": model_id, "installed": False, "error": str(exc)}

    def _engine(self, model_id: str) -> ONNXTranslationEngine:
        if model_id not in self._engines:
            self._engines[model_id] = ONNXTranslationEngine(self.models.model_path(model_id))
        return self._engines[model_id]

    def unload(self, model_id: str | None = None) -> None:
        ids = [model_id] if model_id else list(self._engines)
        for mid in ids:
            engine = self._engines.pop(mid, None)
            if engine:
                engine.unload()

    def translate(self, text: str, model_id: str, source_lang: str, target_lang: str,
                  cancel: Callable[[], bool] | None = None) -> str:
        parts: list[str] = []
        for part in split_text(text):
            if cancel and cancel():
                raise TranslationCancelled()
            key = self.cache.key(model_id, source_lang, target_lang, part)
            cached = self.cache.get(key)
            if cached is None:
                try:
                    cached = self._engine(model_id).translate(part, cancel)
                except InterruptedError as exc:
                    raise TranslationCancelled() from exc
                self.cache.put(key, model_id, source_lang, target_lang, part, cached)
            parts.append(cached)
        return " ".join(parts)
