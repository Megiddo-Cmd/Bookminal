from __future__ import annotations

from .database import Database


def add_bookmark(db: Database, book_id: int, chapter: int, page: int, note: str = "") -> None:
    with db.connect() as conn:
        conn.execute("INSERT INTO bookmarks(book_id,chapter,page,note) VALUES(?,?,?,?)", (book_id, chapter, page, note))
