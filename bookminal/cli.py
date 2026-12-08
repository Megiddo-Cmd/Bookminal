from __future__ import annotations

import argparse
from pathlib import Path

from .config import APP_NAME, VERSION
from .core.epub import EPUBBook, EPUBError
from .core.parser import xhtml_to_text
from .storage.database import Database


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bookminal", description="A Quiet Place for Digital Reading.")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("library")
    sub.add_parser("resume")
    sub.add_parser("stats")
    sub.add_parser("config")
    sub.add_parser("version")
    sub.add_parser("help")
    sub.add_parser("tui")
    add = sub.add_parser("add"); add.add_argument("path", type=Path)
    open_cmd = sub.add_parser("open"); open_cmd.add_argument("path", type=Path)
    search = sub.add_parser("search"); search.add_argument("keyword")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command in (None, "help"):
        build_parser().print_help(); return 0
    if args.command == "version":
        print(f"{APP_NAME} {VERSION}"); return 0
    if args.command == "tui":
        import curses
        from .ui.app import run
        curses.wrapper(run)
        return 0
    db = Database()
    if args.command == "library":
        for _id, path, title, author, progress in db.books():
            print(f"{title} — {author} [{progress:.0%}]\n  {path}")
        return 0
    if args.command == "add":
        try:
            with EPUBBook(args.path) as book:
                db.add_book(str(book.path), book.metadata.title, book.metadata.creator)
                print(f"추가됨: {book.metadata.title} — {book.metadata.creator}")
        except EPUBError as exc:
            print(f"오류: {exc}"); return 2
        return 0
    if args.command == "open":
        try:
            with EPUBBook(args.path) as book:
                print(f"{book.metadata.title} — {book.metadata.creator}")
                for chapter in book.chapters:
                    print(f"\n## {chapter.title}\n")
                    print(xhtml_to_text(book.chapter_xhtml(chapter))[:2000])
        except EPUBError as exc:
            print(f"오류: {exc}"); return 2
        return 0
    if args.command == "search":
        needle = args.keyword.casefold()
        for row in db.books():
            if needle in row[2].casefold() or needle in row[3].casefold():
                print(f"{row[2]} — {row[3]}\n  {row[1]}")
        return 0
    if args.command == "stats":
        print(db.stats())
        return 0
    if args.command in ("resume", "config"):
        print(f"{args.command}: TUI에서 사용하세요.")
        return 0
    return 0
