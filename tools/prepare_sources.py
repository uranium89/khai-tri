#!/usr/bin/env python3
"""Tách văn bản Project Gutenberg thành từng chương sạch.

Chỉ dùng thư viện chuẩn. Chạy lại nhiều lần cho cùng kết quả.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "books" / ".sources"

BOOKS: dict[str, dict] = {
    "the-law": {
        "pg": 44800,
        "start": r"^THE LAW \[1\]\s*$",
        "stop": r"^INDEX\s*$",
        "mode": "single",
    },
    "the-crowd": {
        "pg": 445,
        "start": r"^INTRODUCTION\. THE ERA OF CROWDS\.\s*$",
        "mode": "crowd",
    },
    "the-prince": {
        "pg": 1232,
        "start": r"^DEDICATION\s*$",
        "stop": r"^THE LIFE OF CASTRUCCIO",
        "mode": "prince",
    },
    "dream-psychology": {
        "pg": 15489,
        "start": r"^DREAM PSYCHOLOGY\s*$",
        "mode": "roman",
    },
}

HEAD_BOOK = re.compile(r"^BOOK [IVX]+\.?\s*$")
HEAD_CHAPTER = re.compile(r"^CHAPTER [IVX]+\.?\s*$")
HEAD_INTRO = re.compile(r"^INTRODUCTION\. THE ERA OF CROWDS\.\s*$")
HEAD_ROMAN = re.compile(r"^[IVX]{1,5}\s*$")
PAGE_NO = re.compile(r"^\{\d+\}\s*$")
FOOTNOTE_REF = re.compile(r"\[\d+\]")
XML_JUNK = re.compile(r"<[^>]+>")


def fetch(pg_id: int) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"pg{pg_id}.txt"
    if not path.exists():
        url = f"https://www.gutenberg.org/cache/epub/{pg_id}/pg{pg_id}.txt"
        req = urllib.request.Request(url, headers={"User-Agent": "khai-tri/0.1"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            path.write_bytes(resp.read())
    return path.read_text(encoding="utf-8-sig", errors="replace")


def clean_line(line: str) -> str:
    line = line.replace("\r", "")
    line = FOOTNOTE_REF.sub("", line)
    line = XML_JUNK.sub("", line)
    line = line.replace("_", "*") if line.count("_") >= 2 else line
    return line.rstrip()


def is_upper_heading(line: str) -> bool:
    letters = [c for c in line if c.isalpha()]
    if len(letters) < 3:
        return False
    return sum(c.isupper() for c in letters) / len(letters) > 0.8


def join_paragraphs(lines: list[str]) -> str:
    """Gộp các dòng bị ngắt cứng thành đoạn, giữ dòng trống làm ranh giới."""
    out: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        if buf:
            text = re.sub(r"[ \t]+", " ", " ".join(x.strip() for x in buf)).strip()
            out.append(text)
            buf.clear()

    for raw in lines:
        line = clean_line(raw)
        if not line.strip():
            flush()
            continue
        if PAGE_NO.match(line):
            continue
        buf.append(line)
    flush()

    merged: list[str] = []
    for para in out:
        if merged and not merged[-1].endswith((".", "!", "?", ":", ";", "”", '"')) and para[:1].islower():
            merged[-1] = merged[-1] + " " + para
        else:
            merged.append(para)
    return "\n\n".join(merged)


def body_lines(text: str, start_re: str, stop_re: str | None = None) -> list[str]:
    lines = text.split("\n")
    start = None
    for i, line in enumerate(lines):
        if re.match(start_re, line.replace("\r", "")):
            start = i
            break
    if start is None:
        raise SystemExit(f"không tìm thấy mốc bắt đầu: {start_re}")
    end = len(lines)
    for i in range(start, len(lines)):
        if lines[i].startswith("*** END OF"):
            end = i
            break
        if stop_re and re.match(stop_re, lines[i].replace("\r", "")):
            end = i
            break
    return lines[start:end]


def split_at(lines: list[str], pattern: re.Pattern[str]) -> int:
    for i, line in enumerate(lines):
        if pattern.match(line.replace("\r", "")):
            return i
    return -1


def parse_single(lines: list[str]) -> tuple[list[dict], list[str]]:
    title = clean_line(lines[0]).strip()
    rest = lines[1:]
    text = join_paragraphs(rest)
    return [{"title_en": title, "part_en": None}], [text]


def take_heading_title(lines: list[str], i: int) -> tuple[str, int]:
    """Đọc các dòng IN HOA ngay sau tiêu đề chương làm tựa chương."""
    j = i
    while j < len(lines) and not clean_line(lines[j]).strip():
        j += 1
    parts: list[str] = []
    while j < len(lines):
        line = clean_line(lines[j]).strip()
        if not line:
            break
        if not is_upper_heading(line):
            break
        parts.append(line)
        j += 1
    return re.sub(r"\s+", " ", " ".join(parts)).strip(" ."), j


def drop_first_paragraph(lines: list[str], i: int) -> int:
    """Bỏ đoạn tóm tắt ngay dưới tựa chương (bản in dùng làm dàn ý)."""
    j = i
    while j < len(lines) and not clean_line(lines[j]).strip():
        j += 1
    if j >= len(lines):
        return j
    buf: list[str] = []
    while j < len(lines) and clean_line(lines[j]).strip():
        buf.append(clean_line(lines[j]).strip())
        j += 1
    joined = " ".join(buf)
    # Đoạn tóm tắt của Le Bon dày đặc dấu "--" và không kết thúc bằng đoạn văn dài.
    if joined.count("--") >= 2 or joined.startswith("The evolution of the present age"):
        return j
    return i


def parse_crowd(lines: list[str]) -> tuple[list[dict], list[str]]:
    meta: list[dict] = []
    texts: list[str] = []
    part_en = None
    cur_title: str | None = None
    cur: list[str] = []
    i = 0

    def flush() -> None:
        nonlocal cur
        if cur_title is not None and join_paragraphs(cur).strip():
            meta.append({"title_en": cur_title, "part_en": part_en})
            texts.append(join_paragraphs(cur))
        cur = []

    while i < len(lines):
        raw = clean_line(lines[i]).strip()
        if HEAD_BOOK.match(raw):
            flush()
            j = i + 1
            while j < len(lines) and not clean_line(lines[j]).strip():
                j += 1
            part_en = clean_line(lines[j]).strip() if j < len(lines) else None
            i = j + 1
            continue
        if HEAD_INTRO.match(raw):
            flush()
            cur_title = "The Era of Crowds"
            i += 1
            i = drop_first_paragraph(lines, i)
            continue
        if HEAD_CHAPTER.match(raw):
            flush()
            title, nxt = take_heading_title(lines, i + 1)
            cur_title = title or f"Chapter {len(meta)}"
            i = nxt
            i = drop_first_paragraph(lines, i)
            continue
        cur.append(lines[i])
        i += 1
    flush()
    return meta, texts


def parse_prince(lines: list[str]) -> tuple[list[dict], list[str]]:
    meta: list[dict] = []
    texts: list[str] = []
    cur_title: str | None = None
    cur: list[str] = []
    i = 0

    def flush() -> None:
        nonlocal cur
        if cur_title is not None:
            meta.append({"title_en": cur_title, "part_en": None})
            texts.append(join_paragraphs(cur))
        cur = []

    while i < len(lines):
        raw = clean_line(lines[i]).strip()
        if raw == "DEDICATION":
            flush()
            cur_title = "Dedication"
            i += 1
            continue
        if HEAD_CHAPTER.match(raw):
            flush()
            title, nxt = take_heading_title(lines, i + 1)
            cur_title = title or f"Chapter {len(meta)}"
            i = nxt
            continue
        cur.append(lines[i])
        i += 1
    flush()
    return meta, texts


def parse_roman(lines: list[str]) -> tuple[list[dict], list[str]]:
    meta: list[dict] = []
    texts: list[str] = []
    cur_title: str | None = None
    cur: list[str] = []
    i = 0

    def flush() -> None:
        nonlocal cur
        if cur_title is not None and join_paragraphs(cur).strip():
            meta.append({"title_en": cur_title, "part_en": None})
            texts.append(join_paragraphs(cur))
        cur = []

    while i < len(lines):
        raw = clean_line(lines[i]).strip()
        if HEAD_ROMAN.match(raw):
            title, nxt = take_heading_title(lines, i + 1)
            if title:
                flush()
                cur_title = title
                i = nxt
                continue
        cur.append(lines[i])
        i += 1
    flush()
    return meta, texts


PARSERS = {"single": parse_single, "crowd": parse_crowd, "prince": parse_prince, "roman": parse_roman}


def main() -> int:
    total = 0
    for slug, cfg in BOOKS.items():
        text = fetch(cfg["pg"])
        lines = body_lines(text, cfg["start"], cfg.get("stop"))
        meta, chapters = PARSERS[cfg["mode"]](lines)
        pairs = [(m, c) for m, c in zip(meta, chapters) if len(c.split()) >= 20]
        if not pairs:
            raise SystemExit(f"{slug}: không tách được chương")
        meta = [m for m, _ in pairs]
        chapters = [c for _, c in pairs]
        if len(meta) != len(chapters):
            raise SystemExit(f"{slug}: lệch metadata ({len(meta)} vs {len(chapters)})")

        book_dir = ROOT / "books" / slug
        chap_dir = book_dir / "chapters"
        chap_dir.mkdir(parents=True, exist_ok=True)
        (book_dir / "source.en.txt").write_text("\n\n".join(chapters) + "\n", encoding="utf-8")

        index = []
        words = 0
        for n, (m, body) in enumerate(zip(meta, chapters), start=1):
            wc = len(body.split())
            words += wc
            name = f"{n:02d}"
            (chap_dir / f"{name}.en.txt").write_text(body + "\n", encoding="utf-8")
            index.append({"file": name, "title_en": m["title_en"], "part_en": m["part_en"], "words": wc})
        (chap_dir / "index.json").write_text(
            json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        total += words
        print(f"{slug}: {len(index)} chương, {words:,} từ")
        for entry in index[:3]:
            print(f"  {entry['file']} {entry['title_en'][:64]!r} ({entry['words']} từ)")
    print(f"Tổng: {total:,} từ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
