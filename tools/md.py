"""Bộ chuyển Markdown tối giản cho nội dung sách.

Chỉ hỗ trợ đúng tập cấu trúc mà bản dịch được phép dùng:
đoạn văn, ## mục, > trích dẫn, --- ngắt cảnh, *nhấn mạnh*, **đậm**.
"""
from __future__ import annotations

import html
import re

INLINE_CODE = re.compile(r"`([^`]+)`")
BOLD = re.compile(r"\*\*([^*]+)\*\*")
ITALIC = re.compile(r"(?<!\*)\*([^*\n]+)\*(?!\*)")


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = INLINE_CODE.sub(r"<code>\1</code>", text)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    text = ITALIC.sub(r"<em>\1</em>", text)
    return text


def render(md: str) -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    para: list[str] = []
    quote: list[str] = []

    def flush_para() -> None:
        if para:
            out.append("<p>" + inline(" ".join(x.strip() for x in para)) + "</p>")
            para.clear()

    def flush_quote() -> None:
        if quote:
            body = " ".join(x.strip() for x in quote)
            out.append("<blockquote><p>" + inline(body) + "</p></blockquote>")
            quote.clear()

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            flush_para()
            flush_quote()
            continue
        if line.startswith("## "):
            flush_para()
            flush_quote()
            out.append("<h2>" + inline(line[3:].strip()) + "</h2>")
            continue
        if line.startswith("# "):
            flush_para()
            flush_quote()
            out.append("<h2>" + inline(line[2:].strip()) + "</h2>")
            continue
        if line.startswith("> "):
            flush_para()
            quote.append(line[2:])
            continue
        if line.strip() in {"---", "***", "* * *"}:
            flush_para()
            flush_quote()
            out.append("<hr>")
            continue
        flush_quote()
        para.append(line)
    flush_para()
    flush_quote()
    return "\n".join(out)


def paragraphs(md: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", md) if p.strip()]
