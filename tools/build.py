#!/usr/bin/env python3
"""Dựng toàn bộ trang tĩnh và EPUB vào dist/.

Chạy: python3 tools/build.py
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import md
from epub import build_epub

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITE = ROOT / "site"
TPL = SITE / "templates"
BOOKS = ROOT / "books"

BASE_URL = "https://khai-tri.vercel.app"

TOPICS = {
    "kinh-te": {
        "name": "Kinh tế",
        "lede": "Luật, tiền, và cách xã hội tổ chức việc sản xuất. Những cuốn sách đặt câu hỏi trước khi kinh tế học thành một ngành.",
    },
    "tam-ly": {
        "name": "Tâm lý",
        "lede": "Con người nghĩ gì, sợ gì, và hành xử ra sao khi đứng một mình hay đứng trong đám đông.",
    },
    "lich-su": {
        "name": "Lịch sử",
        "lede": "Quyền lực được giành, giữ và mất như thế nào. Đọc để thôi ngạc nhiên trước những điều tưởng như mới.",
    },
}
TOPIC_ORDER = list(TOPICS)

NOTE = re.compile(r"(Burd|Sđd|Ibid|Cf\.|tr\.\s*\d+|\bp\.\s*\d+|Chú thích \d)", re.I)


def strip_notes(markdown: str) -> str:
    """Bỏ chú thích của bản tiếng Anh, giữ nguyên đoạn văn của tác giả."""
    kept = []
    for para in re.split(r"\n\s*\n", markdown):
        stripped = para.strip()
        if stripped.startswith("["):
            kept.append(stripped)
            continue
        if stripped and len(stripped.split()) < 60 and NOTE.search(stripped):
            continue
        if para.strip():
            kept.append(para.strip())
    return "\n\n".join(kept) + "\n"


PART_VI = {
    "THE MIND OF CROWDS": "Quyển I · Tâm trí đám đông",
    "THE OPINIONS AND BELIEFS OF CROWDS": "Quyển II · Ý kiến và tín điều của đám đông",
    "THE CLASSIFICATION AND DESCRIPTION OF THE DIFFERENT KINDS OF CROWDS":
        "Quyển III · Phân loại và mô tả các loại đám đông",
}


def fmt_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def render(tpl_path: Path, **ctx: object) -> str:
    text = tpl_path.read_text(encoding="utf-8")

    def sub(m: re.Match[str]) -> str:
        key = m.group(1)
        if key not in ctx:
            raise KeyError(f"{tpl_path.name}: thiếu biến {key}")
        return str(ctx[key])

    return re.sub(r"{{\s*(\w+)\s*}}", sub, text)


def page(path: str, title: str, description: str, body: str, *, og_type: str = "website",
         body_class: str = "", head: str = "") -> None:
    html = render(
        TPL / "base.html",
        title=title,
        description=description,
        og_type=og_type,
        body_class=body_class,
        head=head,
        body=body,
    )
    out = DIST / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def load_books(require_all: bool) -> list[dict]:
    books = []
    for meta_path in sorted(BOOKS.glob("*/book.json")):
        book = json.loads(meta_path.read_text(encoding="utf-8"))
        slug = book["slug"]
        index = json.loads((BOOKS / slug / "chapters" / "index.json").read_text(encoding="utf-8"))
        chapters = []
        for entry in index:
            vi = BOOKS / slug / "chapters" / f"{entry['file']}.vi.md"
            if not vi.exists() or vi.stat().st_size < 100:
                if require_all:
                    raise SystemExit(f"{slug}: thiếu bản dịch chương {entry['file']}")
                continue
            text = strip_notes(vi.read_text(encoding="utf-8"))
            chapters.append({
                "file": entry["file"],
                "title": entry.get("title_vi") or entry["title_en"],
                "title_en": entry["title_en"],
                "part": entry.get("part_en"),
                "words": len(text.split()),
                "md": text,
                "html": md.render(text),
            })
        book["chapters"] = chapters
        book["words"] = sum(c["words"] for c in chapters)
        if not chapters:
            print(f"  bỏ qua {slug}: chưa có chương nào được dịch")
            continue
        books.append(book)
    books.sort(key=lambda b: (TOPIC_ORDER.index(b["topic"]), b["year"]))
    return books


def book_card(book: dict) -> str:
    return f"""<li class="book-card">
  <a class="card-link" href="/sach/{book['slug']}/">
    <span class="cover-frame"><img class="cover" src="/sach/{book['slug']}/cover.jpg" alt="Bìa sách {book['title']}" width="1200" height="1800" loading="lazy"></span>
    <span class="card-topic">{TOPICS[book['topic']]['name']}</span>
    <span class="card-title">{book['title']}</span>
    <span class="card-author">{book['author']} · {book['year']}</span>
    <span class="card-desc">{book['description']}</span>
  </a>
</li>"""


def part_label(part: str) -> str:
    if part in PART_VI:
        return PART_VI[part]
    for key, value in PART_VI.items():
        if key.startswith(part.rstrip()):
            return value
    return part.title()


def toc_html(book: dict, current: str | None = None) -> str:
    parts: list[str] = []
    last_part = object()
    for i, ch in enumerate(book["chapters"], start=1):
        if ch["part"] and ch["part"] != last_part:
            last_part = ch["part"]
            parts.append(f'<li class="toc-part">{part_label(ch["part"])}</li>')
        cls = ' class="is-current"' if ch["file"] == current else ""
        parts.append(
            f'<li{cls}><a href="/sach/{book["slug"]}/chuong-{ch["file"]}.html">'
            f'<span class="toc-num">{i:02d}</span>'
            f'<span class="toc-title">{ch["title"]}</span>'
            f'<span class="toc-meta">{fmt_int(ch["words"])} từ</span></a></li>'
        )
    return "".join(parts)


def build_home(books: list[dict]) -> None:
    chapter_total = sum(len(b["chapters"]) for b in books)
    stats = f"{len(books)} cuốn · {chapter_total} chương · tải EPUB miễn phí"
    body = render(TPL / "home.html", cards="".join(book_card(b) for b in books), stats=stats)
    page("index.html", "Khai Trí · Sách cổ điển Việt ngữ",
         "Thư viện sách cổ điển bằng tiếng Việt: kinh tế, tâm lý, lịch sử. Đọc online hoặc tải EPUB, miễn phí.",
         body)


def build_books_page(books: list[dict]) -> None:
    body = render(
        TPL / "books.html",
        heading="Tất cả sách",
        lede="Mỗi cuốn đều có bản dịch đầy đủ, đọc online và tải về.",
        cards="".join(book_card(b) for b in books),
    )
    page("sach/index.html", "Kho sách · Khai Trí", "Danh mục sách cổ điển Việt ngữ của Khai Trí.", body)


def build_topics(books: list[dict]) -> None:
    for slug, topic in TOPICS.items():
        items = [b for b in books if b["topic"] == slug]
        body = render(
            TPL / "topic.html",
            topic_name=topic["name"],
            lede=topic["lede"],
            cards="".join(book_card(b) for b in items),
        )
        page(f"chu-de/{slug}/index.html", f"{topic['name']} · Khai Trí",
             f"Sách {topic['name'].lower()} cổ điển bằng tiếng Việt.", body)


def build_book(book: dict) -> None:
    first = book["chapters"][0]["file"]
    body = render(
        TPL / "book.html",
        slug=book["slug"],
        title=book["title"],
        original_title=book["original_title"],
        author=book["author"],
        author_years=book["author_years"],
        year=book["year"],
        topic_slug=book["topic"],
        topic_name=TOPICS[book["topic"]]["name"],
        description=book["description"],
        translated=book["translator"],
        translator=book["translator"],
        translation_year=book["translation_year"],
        license=book["license"],
        source_url=book["source"]["url"],
        source_id=book["source"]["id"],
        chapter_count=len(book["chapters"]),
        word_count=fmt_int(book["words"]),
        first_href=f"chuong-{first}.html",
        toc=toc_html(book),
    )
    page(f"sach/{book['slug']}/index.html", f"{book['title']} · {book['author']} · Khai Trí",
         book["description"], body, og_type="book")


def build_chapters(book: dict) -> None:
    total = len(book["chapters"])
    for i, ch in enumerate(book["chapters"], start=1):
        if total == 1:
            kicker = "Toàn văn"
        else:
            kicker = f"Chương {i} / {total}"
        prev = ""
        nxt = ""
        if i > 1:
            p = book["chapters"][i - 2]
            prev = (f'<a class="chap-prev" href="/sach/{book["slug"]}/chuong-{p["file"]}.html">'
                    f'<span>Chương trước</span><strong>{p["title"]}</strong></a>')
        if i < total:
            n = book["chapters"][i]
            nxt = (f'<a class="chap-next" href="/sach/{book["slug"]}/chuong-{n["file"]}.html">'
                   f'<span>Chương sau</span><strong>{n["title"]}</strong></a>')
        body = render(
            TPL / "chapter.html",
            slug=book["slug"],
            title=book["title"],
            book_title=book["title"],
            chapter_title=ch["title"],
            kicker=kicker,
            content=ch["html"],
            prev=prev,
            next=nxt,
            toc=toc_html(book, current=ch["file"]),
        )
        page(f"sach/{book['slug']}/chuong-{ch['file']}.html",
             f"{ch['title']} · {book['title']} · Khai Trí",
             f"{book['title']} của {book['author']}, {ch['title']}. Bản dịch tiếng Việt của Khai Trí.",
             body, og_type="article", body_class="reading")


def build_about() -> None:
    body = render(TPL / "about.html")
    page("gioi-thieu/index.html", "Giới thiệu · Khai Trí",
         "Khai Trí làm gì, vì sao phải tự dịch, và bản dịch được thực hiện ra sao.", body)


def build_sources(books: list[dict]) -> None:
    rows = "".join(
        f'<tr><td>{b["title"]}</td><td>{b["author"]}</td>'
        f'<td><a href="{b["source"]["url"]}" rel="noopener">Gutenberg #{b["source"]["id"]}</a></td></tr>'
        for b in books
    )
    body = render(TPL / "sources.html", rows=rows)
    page("nguon/index.html", "Nguồn và giấy phép · Khai Trí",
         "Nguồn văn bản, giấy phép bản dịch và cách báo lỗi.", body)


def build_epubs(books: list[dict]) -> None:
    css = (SITE / "assets" / "epub.css").read_text(encoding="utf-8")
    for book in books:
        out = DIST / "epub" / f"{book['slug']}.epub"
        out.parent.mkdir(parents=True, exist_ok=True)
        cover = BOOKS / book["slug"] / "cover.jpg"
        build_epub(
            out_path=out,
            title=book["title"],
            author=book["author"],
            language="vi",
            description=book["description"],
            chapters=[{"id": f"chuong-{c['file']}", "title": c["title"], "html": c["html"]}
                      for c in book["chapters"]],
            cover=cover if cover.exists() else None,
            css=css,
            identifier=f"khai-tri:{book['slug']}",
            modified="2026-01-01T00:00:00Z",
        )
        print(f"  epub {out.relative_to(DIST)}")


def copy_assets(books: list[dict]) -> None:
    shutil.copytree(SITE / "assets", DIST / "assets", dirs_exist_ok=True)
    for book in books:
        cover = BOOKS / book["slug"] / "cover.jpg"
        if cover.exists():
            dest = DIST / "sach" / book["slug"] / "cover.jpg"
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(cover, dest)


def build_sitemap(books: list[dict]) -> None:
    urls = ["/", "/sach/", "/gioi-thieu/", "/nguon/"] + [f"/chu-de/{t}/" for t in TOPICS]
    for book in books:
        urls.append(f"/sach/{book['slug']}/")
        for ch in book["chapters"]:
            urls.append(f"/sach/{book['slug']}/chuong-{ch['file']}.html")
    body = "\n".join(
        f"  <url><loc>{BASE_URL}{u}</loc></url>" for u in urls
    )
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{body}\n</urlset>\n",
        encoding="utf-8",
    )
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n",
                                     encoding="utf-8")


def main() -> int:
    require_all = "--allow-partial" not in sys.argv
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    books = load_books(require_all)
    if not books:
        raise SystemExit("không có sách nào có bản dịch")
    build_home(books)
    build_books_page(books)
    build_topics(books)
    for book in books:
        build_book(book)
        build_chapters(book)
    build_about()
    build_sources(books)
    copy_assets(books)
    build_epubs(books)
    build_sitemap(books)
    print(f"Xong: {len(books)} sách, {sum(len(b['chapters']) for b in books)} chương -> dist/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
