#!/usr/bin/env python3
"""Sinh bìa sách 1200x1800.

Cần Pillow (chỉ dùng khi làm bìa, không cần để dựng trang):
    python3 -m venv .venv && .venv/bin/pip install pillow
    .venv/bin/python tools/make_covers.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / ".fonts"
W, H = 1200, 1800
PAPER = (247, 242, 232)
INK = (25, 23, 19)
MUTED = (107, 99, 87)
ACCENT = (140, 46, 30)

TOPIC = {"kinh-te": "KINH TẾ", "tam-ly": "TÂM LÝ", "lich-su": "LỊCH SỬ"}


def serif(size: int, weight: int = 400) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(FONTS / "Lora.ttf"), size)
    try:
        font.set_variation_by_axes([weight])
    except Exception:
        pass
    return font


def sans(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / "BeVietnamPro-Regular.ttf"), size)


def tracked(draw: ImageDraw.ImageDraw, xy, text: str, font, fill, tracking: int) -> int:
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + tracking
    return x


def wrap(font, text: str, max_width: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_title(title: str, max_width: int, max_lines: int = 3) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    for size in range(170, 60, -4):
        font = serif(size, 700)
        lines = wrap(font, title, max_width)
        if len(lines) <= max_lines and all(font.getlength(x) <= max_width for x in lines):
            return font, lines
    font = serif(60, 700)
    return font, wrap(font, title, max_width)


def make(book: dict) -> None:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    draw.rectangle([56, 56, W - 56, H - 56], outline=INK, width=2)

    tracked(draw, (96, 104), "KHAI TRÍ", sans(26), ACCENT, 6)
    label = TOPIC.get(book["topic"], "")
    draw.text((W - 96 - sans(24).getlength(label), 106), label, font=sans(24), fill=MUTED)
    draw.line([96, 168, W - 96, 168], fill=INK, width=1)

    title_font, lines = fit_title(book["title"], W - 192)
    y = 348
    for line in lines:
        draw.text((96, y), line, font=title_font, fill=INK)
        y += int(title_font.size * 1.08)

    y += 44
    draw.rectangle([96, y, 216, y + 8], fill=ACCENT)
    y += 44

    draw.text((96, y), book["author"], font=serif(44, 400), fill=INK)
    y += 62
    draw.text((96, y), book["author_years"], font=sans(24), fill=MUTED)

    # Dải màu dưới chân bìa
    band_top = 1436
    draw.rectangle([56, band_top, W - 56, H - 56], fill=ACCENT)
    tracked(draw, (96, band_top + 46), "BẢN DỊCH TIẾNG VIỆT", sans(22), PAPER, 5)
    draw.text((92, band_top + 118), str(book["year"]), font=serif(110, 600), fill=PAPER)
    right = "KHAI TRÍ"
    x = W - 96 - sum(sans(22).getlength(c) + 4 for c in right)
    tracked(draw, (x, band_top + 176), right, sans(22), PAPER, 4)

    out = ROOT / "books" / book["slug"] / "cover.jpg"
    img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    print(f"{out.relative_to(ROOT)} {out.stat().st_size // 1024} KB")


def main() -> int:
    if not FONTS.exists():
        raise SystemExit("thiếu .fonts/Lora.ttf và .fonts/BeVietnamPro-Regular.ttf")
    for path in sorted(ROOT.glob("books/*/book.json")):
        make(json.loads(path.read_text(encoding="utf-8")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
