# AGENTS.md — quy tắc làm việc

Mọi vai trò đọc `docs/BRIEF.md` trước. Bản mô tả đã khoá; không tự đổi số liệu.

## Vùng sở hữu (chỉ ghi trong vùng của mình)

| Vai trò | Được ghi | Không được ghi |
|---|---|---|
| product-owner | `docs/PRD.md` | mọi thứ khác |
| solution-architect | `docs/ARCHITECTURE.md`, `docs/adr/**` | mã nguồn |
| designer | `docs/DESIGN.md`, `site/assets/tokens.css`, `site/assets/fonts/**` | template, JS |
| backend | `tools/epub.py`, `tests/test_epub.py` | `tools/build.py`, template |
| frontend | `site/templates/**`, `site/assets/style.css`, `site/assets/app.js` | `tools/**` |
| auto-qc | `docs/QA.md`, `tests/test_site.py` | mã sản phẩm |
| devops | `docs/DEPLOY.md`, `vercel.json` | mã sản phẩm |
| release | `CHANGELOG.md`, `docs/RELEASE.md` | mã sản phẩm |
| orchestrator | mọi thứ còn lại | — |

Một tệp, một chủ. Không sửa tệp của vai trò khác. Không chạy `git`.

## Lệnh

```bash
python3 tools/prepare_sources.py   # nguồn Gutenberg -> books/*/chapters/*.en.txt
python3 tools/translate.py --all   # dịch, có resume
python3 tools/build.py             # -> dist/
python3 tools/check.py             # hợp đồng + link + EPUB
python3 -m unittest discover -s tests
```

## Định nghĩa hoàn thành

- Chạy được bằng Python 3.11+ thuần, không cài thêm gói.
- `tools/check.py` xanh.
- Không thêm thư viện, framework, dịch vụ ngoài.
- Văn bản giao diện tiếng Việt có dấu.
- Không bịa số liệu, không bịa link.

## Văn phong

Câu ngắn. Không em dash. Không giọng quảng cáo. Nói thẳng hạn chế.
