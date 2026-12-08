from __future__ import annotations

from .pagination import Page


def render_page(page: Page, title: str = "", color: bool = True) -> str:
    header = f"BOOKMINAL | {title} | {page.number}/{page.total}"
    if color:
        header = f"\033[38;5;109m{header}\033[0m"
    body = "\n".join(page.lines)
    return f"{header}\n{'─' * min(80, max(20, len(header)))}\n{body}\n"
