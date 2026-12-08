from __future__ import annotations

from dataclasses import dataclass
from textwrap import wrap


@dataclass(frozen=True)
class Page:
    number: int
    total: int
    lines: tuple[str, ...]


class Paginator:
    def __init__(self, width: int = 80, height: int = 24, line_spacing: int = 1):
        self.width = max(20, width)
        self.height = max(4, height)
        self.line_spacing = max(1, line_spacing)

    def paginate(self, text: str) -> list[Page]:
        lines: list[str] = []
        for paragraph in text.splitlines():
            if not paragraph.strip():
                lines.append("")
                continue
            lines.extend(wrap(paragraph.strip(), width=self.width, replace_whitespace=False, break_long_words=True))
            lines.extend([""] * (self.line_spacing - 1))
        if not lines:
            lines = [""]
        pages = [lines[i:i + self.height] for i in range(0, len(lines), self.height)]
        total = len(pages)
        return [Page(i + 1, total, tuple(chunk)) for i, chunk in enumerate(pages)]
