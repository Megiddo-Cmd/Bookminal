from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path


class TranslationCache:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS translations (
                cache_key TEXT PRIMARY KEY, model_id TEXT NOT NULL,
                source_lang TEXT NOT NULL, target_lang TEXT NOT NULL,
                source_text TEXT NOT NULL, translated_text TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")

    @staticmethod
    def key(model_id: str, source_lang: str, target_lang: str, text: str) -> str:
        raw = "\\0".join((model_id, source_lang, target_lang, text)).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def get(self, key: str) -> str | None:
        with sqlite3.connect(self.db_path) as db:
            row = db.execute("SELECT translated_text FROM translations WHERE cache_key = ?", (key,)).fetchone()
        return row[0] if row else None

    def put(self, key: str, model_id: str, source_lang: str, target_lang: str, source: str, translated: str) -> None:
        with sqlite3.connect(self.db_path) as db:
            db.execute("INSERT OR REPLACE INTO translations VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
                       (key, model_id, source_lang, target_lang, source, translated))
