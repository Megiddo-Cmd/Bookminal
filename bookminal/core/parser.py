from __future__ import annotations

import re
from html import unescape
from html.parser import HTMLParser


class XHTMLTextParser(HTMLParser):
    BLOCKS = {"p", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote", "pre", "tr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.list_depth = 0

    def handle_starttag(self, tag: str, attrs):
        tag = tag.lower()
        if tag in ("ul", "ol"):
            self.list_depth += 1
        elif tag == "br":
            self.parts.append("\n")
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str):
        tag = tag.lower()
        if tag in self.BLOCKS:
            self.parts.append("\n")
        elif tag in ("ul", "ol"):
            self.list_depth = max(0, self.list_depth - 1)

    def handle_data(self, data: str):
        text = re.sub(r"\s+", " ", unescape(data)).strip()
        if text:
            if self.list_depth and (not self.parts or self.parts[-1].endswith("\n")):
                self.parts.append("• ")
            self.parts.append(text + " ")


def xhtml_to_text(xhtml: str) -> str:
    parser = XHTMLTextParser()
    parser.feed(xhtml)
    text = "".join(parser.parts)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ ]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
