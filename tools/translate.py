#!/usr/bin/env python3
"""Dịch sách sang tiếng Việt theo từng khối, song song, có resume.

Mỗi khối là một lần gọi `hermes chat -q` riêng. Kết quả nằm trong
books/<slug>/chapters/.chunks/. Chạy lại chỉ dịch khối còn thiếu.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = "deepseek-v4.1-flash"
TARGET_WORDS = 1100
MAX_WORDS = 1500

STYLE = {
    "the-law": (
        "văn nghị luận chính luận, trang trọng, câu ngắn, nhịp mạnh, "
        "giữ giọng điệu của một diễn văn thế kỷ 19 nhưng đọc trôi với người Việt hôm nay"
    ),
    "the-crowd": (
        "văn khảo luận khoa học đại chúng thế kỷ 19, điềm tĩnh, dứt khoát, "
        "nhiều câu khẳng định ngắn; tránh giọng dịch máy"
    ),
    "dream-psychology": (
        "văn giảng giải khoa học, rõ ràng, nhiều ví dụ lâm sàng, "
        "giữ giọng một bác sĩ đang dẫn người đọc từng bước; không dùng từ Hán Việt khi có từ thuần Việt"
    ),
    "the-prince": (
        "văn chính luận Phục hưng, sắc gọn, lạnh lùng, nhiều câu ngắn và mệnh lệnh; "
        "giữ chất sổ tay chỉ dẫn"
    ),
}


def load_book(slug: str) -> tuple[dict, list[dict]]:
    book = json.loads((ROOT / "books" / slug / "book.json").read_text(encoding="utf-8"))
    index = json.loads(
        (ROOT / "books" / slug / "chapters" / "index.json").read_text(encoding="utf-8")
    )
    return book, index


def split_chunks(text: str) -> list[str]:
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    buf: list[str] = []
    words = 0
    for p in paras:
        w = len(p.split())
        if buf and words + w > MAX_WORDS:
            chunks.append("\n\n".join(buf))
            buf, words = [], 0
        buf.append(p)
        words += w
        if words >= TARGET_WORDS:
            chunks.append("\n\n".join(buf))
            buf, words = [], 0
    if buf:
        chunks.append("\n\n".join(buf))
    return chunks


def build_prompt(book: dict, chapter_title: str, part: tuple[int, int], text: str, out: Path, glossary: str) -> str:
    i, n = part
    return f"""Bạn là dịch giả sách phi hư cấu cổ điển sang tiếng Việt.

Sách: "{book['original_title']}" của {book['author']} ({book['year']}).
Đây là phần {i}/{n} của chương "{chapter_title}". Phần này có thể bắt đầu giữa chương:
không thêm tiêu đề chương, không thêm mở đầu hay kết luận.

Yêu cầu bắt buộc:
- Dịch trọn vẹn sang tiếng Việt. Không tóm tắt, không bỏ câu, không gộp đoạn.
- Giữ nguyên số đoạn và thứ tự đoạn. Mỗi đoạn cách nhau đúng một dòng trống.
- Giữ tên riêng, tên tác phẩm, địa danh ở dạng gốc.
- Văn phong: {STYLE.get(book['slug'], 'trang trọng, rõ ràng, tự nhiên')}.
- Thuật ngữ nhất quán: {glossary}
- Không dùng markdown ngoài *nhấn mạnh* khi bản gốc có nhấn mạnh. Không chú thích,
  không giải thích, không thêm chữ "Bản dịch" hay lời dẫn.
- Ghi bản dịch vào đúng tệp: {out}
- Chỉ ghi bản dịch vào tệp đó. Không sửa tệp nào khác.

Văn bản gốc:
<<<
{text}
>>>
"""


def strip_wrapper(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```[a-zA-Z]*\n", "", text)
    text = re.sub(r"\n```$", "", text)
    lines = text.splitlines()
    if lines and re.match(r"^(Bản dịch|Dưới đây là|Đây là bản dịch)", lines[0], re.I):
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines = lines[1:]
    return "\n".join(lines).strip() + "\n"


def translate_one(job: dict) -> tuple[str, bool, str]:
    out: Path = job["out"]
    if out.exists() and out.stat().st_size > 200:
        return out.name, True, "cached"
    out.parent.mkdir(parents=True, exist_ok=True)
    prompt = build_prompt(job["book"], job["chapter_title"], job["part"], job["text"], out, job["glossary"])
    cmd = [
        "hermes", "-p", "default", "chat", "-q", prompt,
        "--model", MODEL, "--max-turns", "8", "--reasoning", "low",
    ]
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return out.name, False, "timeout 900s"
    if out.exists() and out.stat().st_size > 200:
        raw = out.read_text(encoding="utf-8", errors="replace")
        out.write_text(strip_wrapper(raw), encoding="utf-8")
        return out.name, True, f"{time.time() - t0:.0f}s"
    tail = (proc.stdout or "")[-400:] + (proc.stderr or "")[-400:]
    return out.name, False, f"exit {proc.returncode}: {tail.strip()[:300]}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", action="append", default=[])
    ap.add_argument("--chapter", default=None, help="chỉ dịch một chương, ví dụ 03")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="chỉ chạy N khối đầu, để thử")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--plan", action="store_true")
    args = ap.parse_args()

    slugs = args.book or ["the-law", "the-crowd", "the-prince", "dream-psychology"]
    jobs: list[dict] = []
    for slug in slugs:
        book, index = load_book(slug)
        glossary_path = ROOT / "books" / slug / "glossary.txt"
        glossary = glossary_path.read_text(encoding="utf-8").strip().replace("\n", "; ") if glossary_path.exists() else ""
        for entry in index:
            if args.chapter and entry["file"] != args.chapter:
                continue
            src = ROOT / "books" / slug / "chapters" / f"{entry['file']}.en.txt"
            text = src.read_text(encoding="utf-8")
            chunks = split_chunks(text)
            for i, chunk in enumerate(chunks, start=1):
                jobs.append({
                    "book": book,
                    "chapter_title": entry["title_en"],
                    "part": (i, len(chunks)),
                    "text": chunk,
                    "glossary": glossary,
                    "out": ROOT / "books" / slug / "chapters" / ".chunks" / f"{entry['file']}-{i:02d}.vi.md",
                })
        if args.plan:
            print(f"{slug}: {len(index)} chương, {sum(len(split_chunks((ROOT / 'books' / slug / 'chapters' / (e['file'] + '.en.txt')).read_text(encoding='utf-8'))) for e in index)} khối")

    todo = [] if args.plan else [
        j for j in jobs if not (j["out"].exists() and j["out"].stat().st_size > 200)
    ]
    if args.limit:
        todo = todo[: args.limit]
    done = len(jobs) - len([
        j for j in jobs if not (j["out"].exists() and j["out"].stat().st_size > 200)
    ])
    print(f"Tổng {len(jobs)} khối, đã có {done}, cần dịch {len(todo)}")
    if args.dry or args.plan or not todo:
        return 0

    ok = fail = 0
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(translate_one, j): j for j in todo}
        for n, fut in enumerate(as_completed(futures), start=1):
            name, success, note = fut.result()
            if success:
                ok += 1
            else:
                fail += 1
            print(f"[{n}/{len(todo)}] {'ok ' if success else 'FAIL'} {name} {note}", flush=True)
    print(f"Xong: {ok} ok, {fail} lỗi")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
