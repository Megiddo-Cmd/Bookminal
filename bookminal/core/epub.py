from __future__ import annotations

import posixpath
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET


class EPUBError(Exception):
    """Raised when an EPUB is invalid or cannot be read."""


@dataclass(frozen=True)
class EPUBChapter:
    id: str
    href: str
    title: str
    order: int


@dataclass(frozen=True)
class EPUBMetadata:
    title: str
    creator: str
    language: str
    identifier: str = ""


class EPUBBook:
    """Read EPUB 2/3 ZIP containers without extracting them to disk."""

    def __init__(self, path: Path):
        self.path = Path(path).expanduser().resolve()
        if not self.path.is_file():
            raise EPUBError(f"EPUB 파일을 찾을 수 없습니다: {self.path}")
        if self.path.suffix.lower() != ".epub":
            raise EPUBError(f"EPUB 확장자가 아닙니다: {self.path.name}")
        try:
            self._zip = zipfile.ZipFile(self.path)
            self._read_container()
            self._read_package()
        except (zipfile.BadZipFile, KeyError, ET.ParseError, OSError) as exc:
            raise EPUBError(f"EPUB 구조를 읽을 수 없습니다: {self.path}") from exc

    def _xml_root(self, name: str) -> ET.Element:
        return ET.fromstring(self._zip.read(name))

    def _read_container(self) -> None:
        root = self._xml_root("META-INF/container.xml")
        node = root.find(".//{*}rootfile")
        if node is None or not node.attrib.get("full-path"):
            raise EPUBError("container.xml에 OPF 경로가 없습니다")
        self.opf_path = node.attrib["full-path"]
        self.opf_dir = posixpath.dirname(self.opf_path)

    def _read_package(self) -> None:
        root = self._xml_root(self.opf_path)
        metadata = root.find(".//{*}metadata")
        if metadata is None:
            raise EPUBError("OPF metadata가 없습니다")
        self.metadata = EPUBMetadata(
            title=self._text(metadata, "title", "제목 없음"),
            creator=self._text(metadata, "creator", "저자 미상"),
            language=self._text(metadata, "language", "und"),
            identifier=self._text(metadata, "identifier", ""),
        )
        manifest: dict[str, dict[str, str]] = {}
        for item in root.findall(".//{*}manifest/{*}item"):
            if item.get("id") and item.get("href"):
                manifest[item.attrib["id"]] = dict(item.attrib)
        spine = root.find(".//{*}spine")
        if spine is None:
            raise EPUBError("OPF spine이 없습니다")
        self.chapters: list[EPUBChapter] = []
        for order, ref in enumerate(spine.findall("{*}itemref")):
            item = manifest.get(ref.get("idref", ""))
            if not item:
                continue
            href = posixpath.normpath(posixpath.join(self.opf_dir, item["href"]))
            self.chapters.append(EPUBChapter(item["id"], href, f"Chapter {order + 1}", order))
        if not self.chapters:
            raise EPUBError("읽을 수 있는 본문 챕터가 없습니다")
        self._read_toc_titles(root, manifest)

    @staticmethod
    def _text(parent: ET.Element, local_name: str, default: str) -> str:
        node = parent.find(f"{{*}}{local_name}")
        return ("".join(node.itertext()).strip() if node is not None else "") or default

    def _read_toc_titles(self, root: ET.Element, manifest: dict[str, dict[str, str]]) -> None:
        # EPUB3 nav and EPUB2 NCX are optional; chapter fallback remains valid.
        by_href = {posixpath.normpath(posixpath.join(self.opf_dir, c.href)): c for c in self.chapters}
        for nav in root.findall(".//{*}item"):
            if nav.get("properties", "").split() and "nav" in nav.get("properties", "").split():
                try:
                    self._apply_nav_titles(nav.get("href", ""), by_href)
                except (KeyError, ET.ParseError):
                    pass

    def _apply_nav_titles(self, href: str, by_href: dict[str, EPUBChapter]) -> None:
        nav_path = posixpath.normpath(posixpath.join(self.opf_dir, href))
        root = self._xml_root(nav_path)
        for link in root.findall(".//{*}a"):
            target = link.get("href", "").split("#", 1)[0]
            key = posixpath.normpath(posixpath.join(posixpath.dirname(nav_path), target))
            chapter = by_href.get(key)
            if chapter:
                object.__setattr__(chapter, "title", "".join(link.itertext()).strip() or chapter.title)

    def chapter_xhtml(self, chapter: EPUBChapter) -> str:
        return self._zip.read(chapter.href).decode("utf-8", errors="replace")

    def close(self) -> None:
        self._zip.close()

    def __enter__(self) -> "EPUBBook":
        return self

    def __exit__(self, *_args) -> None:
        self.close()
