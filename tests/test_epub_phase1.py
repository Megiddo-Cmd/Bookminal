from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from bookminal.core.epub import EPUBBook
from bookminal.core.parser import xhtml_to_text
from bookminal.core.pagination import Paginator


def make_epub(path: Path):
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        z.writestr("META-INF/container.xml", '<container><rootfiles><rootfile full-path="OEBPS/content.opf"/></rootfiles></container>')
        z.writestr("OEBPS/content.opf", '''<package xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><metadata><dc:title xmlns:dc="x">테스트 책</dc:title><dc:creator xmlns:dc="x">저자</dc:creator><dc:language xmlns:dc="x">ko</dc:language></metadata><manifest><item id="c1" href="chapter.xhtml" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="c1"/></spine></package>''')
        z.writestr("OEBPS/chapter.xhtml", "<html><body><h1>장 제목</h1><p>첫 문단입니다.</p><ul><li>항목</li></ul></body></html>")


def test_epub_metadata_and_text(tmp_path):
    path = tmp_path / "test.epub"; make_epub(path)
    with EPUBBook(path) as book:
        assert book.metadata.title == "테스트 책"
        assert "첫 문단입니다" in xhtml_to_text(book.chapter_xhtml(book.chapters[0]))


def test_pagination():
    pages = Paginator(width=20, height=3).paginate("한 줄입니다.\n두 번째 줄입니다.")
    assert pages[0].number == 1 and pages[-1].total == len(pages)
