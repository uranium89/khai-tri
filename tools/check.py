#!/usr/bin/env python3
"""Kiểm tra hợp đồng của sách và đầu ra dist/.

Mã thoát 0 khi mọi thứ đạt. In từng lỗi kèm đường dẫn.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from epub import check_epub

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
BOOKS = ROOT / "books"

STOPWORDS = {"the", "and", "of", "to", "that", "which", "is", "in", "it", "was", "for", "with"}
LINK = re.compile(r'(?:href|src)="([^"]+)"')


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check_books() -> list[str]:
    errors: list[str] = []
    books = list(BOOKS.glob("*/book.json"))
    if len(books) < 3:
        errors.append(f"chỉ có {len(books)} sách, cần 3")
    for meta_path in books:
        book = read_json(meta_path)
        slug = book["slug"]
        base = meta_path.parent
        for field in ("title", "original_title", "author", "topic", "description", "license"):
            if not book.get(field):
                errors.append(f"{slug}: thiếu trường {field}")
        if not (base / "cover.jpg").exists():
            errors.append(f"{slug}: thiếu cover.jpg")
        index = read_json(base / "chapters" / "index.json")
        if len(index) != len(book.get("chapters", [])):
            errors.append(f"{slug}: book.json có {len(book.get('chapters', []))} chương, index.json có {len(index)}")
        for entry in index:
            vi = base / "chapters" / f"{entry['file']}.vi.md"
            if not vi.exists():
                errors.append(f"{slug}/{entry['file']}: thiếu bản dịch")
                continue
            text = vi.read_text(encoding="utf-8")
            words = text.split()
            if len(words) < 80:
                errors.append(f"{slug}/{entry['file']}: quá ngắn ({len(words)} từ)")
            low = [w.strip('.,;:!?()\u201c\u201d"').lower() for w in words]
            hits = sum(1 for w in low if w in STOPWORDS)
            if words and hits / len(words) > 0.02:
                errors.append(f"{slug}/{entry['file']}: còn nhiều từ tiếng Anh ({hits}/{len(words)})")
            if sum(1 for c in text if ord(c) > 127) / max(1, len(text)) < 0.01:
                errors.append(f"{slug}/{entry['file']}: thiếu dấu tiếng Việt")
    return errors


def check_dist() -> tuple[list[str], dict]:
    errors: list[str] = []
    if not DIST.exists():
        return ["chưa có dist/, chạy tools/build.py"], {}
    html_files = list(DIST.rglob("*.html"))
    if len(html_files) < 10:
        errors.append(f"chỉ có {len(html_files)} trang html")
    for path in html_files:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(DIST)
        if 'lang="vi"' not in text:
            errors.append(f"{rel}: thiếu lang=vi")
        if "{{" in text or "}}" in text:
            errors.append(f"{rel}: còn biến template chưa thay")
        if "<title></title>" in text:
            errors.append(f"{rel}: title rỗng")
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            clean = target.split("#")[0].split("?")[0]
            if not clean:
                continue
            if clean.startswith("/"):
                resolved = DIST / clean.lstrip("/")
            else:
                resolved = (path.parent / clean).resolve()
            if clean.endswith("/"):
                resolved = resolved / "index.html"
            if not resolved.exists():
                errors.append(f"{rel}: link gãy {target}")
    epubs = sorted((DIST / "epub").glob("*.epub")) if (DIST / "epub").exists() else []
    expected = len(list(BOOKS.glob("*/book.json")))
    if len(epubs) != expected:
        errors.append(f"có {len(epubs)} epub, cần {expected}")
    for epub in epubs:
        for problem in check_epub(epub):
            errors.append(f"{epub.name}: {problem}")
    sitemap = DIST / "sitemap.xml"
    if not sitemap.exists():
        errors.append("thiếu sitemap.xml")
    else:
        locs = re.findall(r"<loc>([^<]+)</loc>", sitemap.read_text(encoding="utf-8"))
        if len(locs) < 40:
            errors.append(f"sitemap chỉ có {len(locs)} url")
    return errors, {"html": len(html_files), "epub": len(epubs)}


def main() -> int:
    book_errors = check_books()
    dist_errors, stats = check_dist()
    errors = book_errors + dist_errors
    if errors:
        print(f"FAIL {len(errors)} lỗi")
        for err in errors[:40]:
            print("  -", err)
        if len(errors) > 40:
            print(f"  ... và {len(errors) - 40} lỗi nữa")
        return 1
    print(f"PASS: {len(list(BOOKS.glob('*/book.json')))} sách, {stats.get('html')} trang, {stats.get('epub')} epub, link và hợp đồng đạt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
