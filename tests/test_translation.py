from pathlib import Path
from bookminal.translation.cache import TranslationCache
from bookminal.translation.chunker import split_text
from bookminal.translation.models import ModelManager


def test_chunker_respects_limit():
    chunks = list(split_text("첫 문장입니다. 둘째 문장입니다. " * 20, max_chars=40))
    assert chunks
    assert all(len(chunk) <= 40 for chunk in chunks)


def test_cache_roundtrip(tmp_path: Path):
    cache = TranslationCache(tmp_path / "cache.sqlite3")
    key = cache.key("m", "en", "ko", "Hello")
    assert cache.get(key) is None
    cache.put(key, "m", "en", "ko", "Hello", "안녕하세요")
    assert cache.get(key) == "안녕하세요"


def test_model_manager_does_not_download(tmp_path: Path):
    manager = ModelManager(tmp_path / "models")
    assert manager.installed() == []
    assert any(spec.id == "opus-mt-ko-en" for spec in manager.list_specs())
