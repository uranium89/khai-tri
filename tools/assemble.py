#!/usr/bin/env python3
"""Ghép các khối đã dịch thành chương hoàn chỉnh."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    books = sorted(p.parent for p in ROOT.glob("books/*/book.json"))
    total = 0
    for book_dir in books:
        slug = book_dir.name
        index = json.loads((book_dir / "chapters" / "index.json").read_text(encoding="utf-8"))
        for entry in index:
            chunks = sorted((book_dir / "chapters" / ".chunks").glob(f"{entry['file']}-*.vi.md"))
            if not chunks:
                print(f"  thiếu {slug}/{entry['file']}")
                continue
            parts = [c.read_text(encoding="utf-8").strip() for c in chunks]
            text = "\n\n".join(p for p in parts if p) + "\n"
            out = book_dir / "chapters" / f"{entry['file']}.vi.md"
            out.write_text(text, encoding="utf-8")
            total += 1
            print(f"  {slug}/{entry['file']} <- {len(chunks)} khối, {len(text.split())} từ")
    print(f"Ghép {total} chương")
    return 0 if total else 1


if __name__ == "__main__":
    sys.exit(main())
