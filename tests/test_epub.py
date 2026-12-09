#!/usr/bin/env python3
"""Kiểm thử module đóng gói EPUB 3."""
from __future__ import annotations

import base64
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.epub import build_epub, check_epub  # noqa: E402

# Ảnh JPEG 1x1 hợp lệ, dùng làm bìa giả trong test.
JPEG_1PX = base64.b64decode(
    "/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRof"
    "Hh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAAB"
    "AAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AVN//2Q=="
)

CHAPTERS = [
    {
        "id": "chuong-01",
        "title": "Luật và sự sống",
        "html": "<p>Khi luật cướp đi thứ nó không tạo ra, con người mất đi động lực.</p>",
    },
    {
        "id": "chuong-02",
        "title": "Nhà nước và sự cướp bóc",
        "html": "<p>Không ai có quyền lấy của người khác để cho kẻ thứ ba.</p>",
    },
    {
        "id": "chuong-03",
        "title": "Tự do và trách nhiệm",
        "html": "<p>Một xã hội tự do đòi hỏi con người tự chịu trách nhiệm.</p>",
    },
]

CSS = "body { font-family: serif; line-height: 1.6; }\n"


def write_book(path: Path, *, cover: Path | None, chapters=None, title: str = "Luật") -> None:
    build_epub(
        out_path=path,
        title=title,
        author="Frédéric Bastiat",
        language="vi",
        description="Bản dịch mới của Khai Trí, phát hành theo CC BY-SA 4.0.",
        chapters=CHAPTERS if chapters is None else chapters,
        cover=cover,
        css=CSS,
        identifier="khai-tri:the-law",
        modified="2026-01-01T00:00:00Z",
    )


class TestEpub(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.cover = self.tmp / "cover.jpg"
        self.cover.write_bytes(JPEG_1PX)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_build_twice_gives_identical_bytes(self) -> None:
        first = self.tmp / "a.epub"
        second = self.tmp / "b.epub"
        write_book(first, cover=self.cover)
        write_book(second, cover=self.cover)
        self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_check_epub_returns_no_errors(self) -> None:
        out = self.tmp / "ok.epub"
        write_book(out, cover=self.cover)
        self.assertEqual(check_epub(out), [])

    def test_mimetype_is_first_and_stored(self) -> None:
        out = self.tmp / "mime.epub"
        write_book(out, cover=self.cover)
        with zipfile.ZipFile(out) as zf:
            infos = zf.infolist()
            self.assertEqual(infos[0].filename, "mimetype")
            self.assertEqual(infos[0].compress_type, zipfile.ZIP_STORED)
            self.assertEqual(zf.read("mimetype"), b"application/epub+zip")
            self.assertEqual(infos[0].extra, b"")
            for info in infos[1:]:
                self.assertEqual(info.compress_type, zipfile.ZIP_DEFLATED, info.filename)

    def test_nav_lists_all_chapter_titles(self) -> None:
        out = self.tmp / "nav.epub"
        write_book(out, cover=self.cover)
        with zipfile.ZipFile(out) as zf:
            nav = zf.read("OEBPS/nav.xhtml").decode("utf-8")
        self.assertIn('epub:type="toc"', nav)
        for chap in CHAPTERS:
            self.assertIn(chap["title"], nav)
        self.assertIn("Luật và sự sống", nav)
        self.assertIn("Nhà nước và sự cướp bóc", nav)
        self.assertIn("Tự do và trách nhiệm", nav)

    def test_spine_starts_with_cover(self) -> None:
        out = self.tmp / "cover.epub"
        write_book(out, cover=self.cover)
        with zipfile.ZipFile(out) as zf:
            names = zf.namelist()
            self.assertIn("OEBPS/cover.xhtml", names)
            self.assertIn("OEBPS/images/cover.jpg", names)
            opf = zf.read("OEBPS/content.opf").decode("utf-8")
        self.assertIn('properties="cover-image"', opf)
        self.assertIn('idref="cover" linear="yes"', opf)
        self.assertLess(opf.index('idref="cover"'), opf.index('idref="chap-chuong-01"'))

    def test_without_cover_still_builds(self) -> None:
        out = self.tmp / "nocover.epub"
        write_book(out, cover=None)
        self.assertEqual(check_epub(out), [])
        with zipfile.ZipFile(out) as zf:
            names = zf.namelist()
            self.assertNotIn("OEBPS/cover.xhtml", names)
            self.assertNotIn("OEBPS/images/cover.jpg", names)
            opf = zf.read("OEBPS/content.opf").decode("utf-8")
        self.assertNotIn("cover-image", opf)

    def test_titles_are_xml_escaped(self) -> None:
        out = self.tmp / "escape.epub"
        chapters = [{
            "id": "chuong-01",
            "title": 'Luật & "công lý" <thật>',
            "html": "<p>Nội dung.</p>",
        }]
        write_book(out, cover=None, chapters=chapters)
        self.assertEqual(check_epub(out), [])
        with zipfile.ZipFile(out) as zf:
            nav = zf.read("OEBPS/nav.xhtml").decode("utf-8")
        self.assertIn("Luật &amp; &quot;công lý&quot; &lt;thật&gt;", nav)

    def test_check_epub_flags_broken_package(self) -> None:
        out = self.tmp / "broken.epub"
        write_book(out, cover=self.cover)
        broken = self.tmp / "broken2.epub"
        with zipfile.ZipFile(out) as src, zipfile.ZipFile(broken, "w") as dst:
            for info in src.infolist():
                if info.filename == "OEBPS/nav.xhtml":
                    continue
                dst.writestr(info, src.read(info.filename))
        self.assertTrue(check_epub(broken))


if __name__ == "__main__":
    unittest.main()
