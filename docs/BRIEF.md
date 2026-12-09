# Khai Trí — Bản mô tả sản phẩm (khoá cho Sprint 01)

> Trạng thái: **đã khoá**. Mọi vai trò đọc tệp này trước khi làm. Nếu thấy mâu thuẫn, báo cho orchestrator, không tự đổi số.

## 1. Sản phẩm

**Khai Trí** là thư viện sách cổ điển bằng tiếng Việt, miễn phí, không quảng cáo, không đăng nhập.
Mỗi cuốn sách có: trang giới thiệu, đọc online theo chương, và **tải EPUB**.

Tên miền tạm: `khai-tri.vercel.app`. Repo: `uranium89/khai-tri`.

## 2. Sự thật nền tảng (đã kiểm chứng)

| Sự thật | Bằng chứng |
|---|---|
| Project Gutenberg **không có sách tiếng Việt** | `gutenberg.org/ebooks/search/?query=l.vi` → "No records found" |
| Bản dịch tiếng Việt đang bán là **có bản quyền** của người dịch | Luật SHTT: bản dịch là tác phẩm phái sinh |
| Ba tác phẩm nguồn đều **thuộc phạm vi công cộng** ở Mỹ và Việt Nam | Bastiat mất 1850, Le Bon 1931, Machiavelli 1527; Việt Nam: đời tác giả + 50 năm |

**Hệ quả:** Khai Trí tự làm bản dịch mới. Bản dịch thuộc bản quyền của dự án và phát hành theo **CC BY-SA 4.0**. Không sao chép bản dịch thương mại.

## 3. Danh mục Sprint 01 — 3 cuốn

| Slug | Tựa Việt | Tác giả | Năm | Chủ đề | Chương | Từ nguồn |
|---|---|---|---|---|---|---|
| `the-law` | Luật | Frédéric Bastiat | 1850 | `kinh-te` | 1 | ~21.700 |
| `the-crowd` | Đám đông | Gustave Le Bon | 1895 | `tam-ly` | 14 | ~58.000 |
| `the-prince` | Quân vương | Niccolò Machiavelli | 1532 | `lich-su` | 27 | ~53.000 |

Chủ đề: `kinh-te` (Kinh tế), `tam-ly` (Tâm lý), `lich-su` (Lịch sử).

Nguồn: Project Gutenberg #44800, #445, #1232. Giữ nguyên văn bản gốc tiếng Anh trong repo để tái lập bản dịch.

## 4. Hợp đồng dữ liệu

```
books/<slug>/
  book.json          # metadata + thứ tự chương
  source.en.txt      # văn bản gốc đã bóc header Gutenberg
  cover.jpg          # 1200x1800
  chapters/
    01.en.txt        # đoạn văn, cách nhau một dòng trống
    01.vi.md         # bản dịch, cùng bố cục
```

`book.json`:

```json
{
  "slug": "the-law",
  "title": "Luật",
  "original_title": "The Law",
  "author": "Frédéric Bastiat",
  "author_years": "1801–1850",
  "year": 1850,
  "topic": "kinh-te",
  "description": "…2–3 câu…",
  "source": {"name": "Project Gutenberg", "id": 44800, "url": "https://www.gutenberg.org/ebooks/44800"},
  "translator": "Khai Trí",
  "translation_year": 2026,
  "license": "CC BY-SA 4.0",
  "chapters": [{"file": "01", "title": "Luật"}]
}
```

## 5. Hợp đồng Markdown của chương

Chỉ dùng 4 cấu trúc: đoạn văn (dòng trống ngăn cách), `## Tiêu đề mục`, `> trích dẫn`, `*nhấn mạnh*`.
Không HTML thô, không ảnh, không chú thích cuối trang, không frontmatter.

## 6. Trang web

| Route | Nội dung |
|---|---|
| `/` | Khẩu hiệu, 3 chủ đề, 3 bìa sách, giải thích vì sao miễn phí |
| `/sach/<slug>/` | Bìa, mô tả, metadata, nút tải EPUB, mục lục chương |
| `/sach/<slug>/chuong-NN.html` | Trình đọc: thanh trên, mục lục, chỉnh cỡ chữ, nền sáng/tối, chương trước/sau |
| `/chu-de/<topic>/` | Sách theo chủ đề |
| `/gioi-thieu/` | Dự án, cách làm bản dịch, ai làm |
| `/nguon/` | Nguồn, giấy phép, cách báo lỗi |

Yêu cầu:
- Tiếng Việt, `lang="vi"`, dấu đầy đủ, không lẫn tiếng Anh trong giao diện.
- Tĩnh 100%. Không backend, không đăng nhập, không analytics, không cookie.
- Font tự host (Lora + Be Vietnam Pro, OFL), subset Latin + Vietnamese.
- Đọc được khi tắt JS. JS chỉ thêm: cỡ chữ, nền tối, vị trí đọc, mục lục trượt.
- Không layout shift. Ảnh bìa có `width`/`height`.

## 7. Kiến trúc kỹ thuật

- Python 3 thuần (stdlib). Không pip ở runtime.
- `tools/prepare_sources.py` → tách chương từ nguồn Gutenberg.
- `tools/translate.py` → chia khối, dịch song song qua `hermes chat -q`, có resume.
- `tools/build.py` → sinh toàn bộ `dist/` gồm HTML, EPUB, sitemap.
- `tools/epub.py` → đóng gói EPUB 3 (zip thuần).
- `tools/check.py` → kiểm tra hợp đồng: đủ chương, không rỗng, link nội bộ, EPUB hợp lệ, không còn tiếng Anh.
- `site/templates/*.html` + `site/assets/*` → nguồn giao diện.

Lệnh duy nhất: `python3 tools/build.py` rồi `python3 tools/check.py`.

## 8. Tiêu chí nghiệm thu

1. `python3 tools/check.py` xanh, gồm: 42 chương đủ, 0 link gãy, 3 EPUB mở được và đúng thứ tự `mimetype`.
2. Mỗi sách tải được EPUB, mở ra có bìa, mục lục, đủ chương, tiếng Việt có dấu.
3. Trang chủ, trang sách, trình đọc, trang chủ đề, giới thiệu, nguồn đều render ở 360px và 1440px.
4. Trình đọc giữ cỡ chữ và nền tối sau khi tải lại.
5. Deploy Vercel trả về 200 và đúng `<title>` tiếng Việt.
6. README có: ảnh chụp?, cách chạy, cách thêm sách, giấy phép.

## 9. Không làm trong Sprint 01

Tìm kiếm toàn văn, tài khoản, bookmark đồng bộ, audio, dark pattern, quảng cáo, newsletter, CMS, i18n, PWA, comment.
Sách thứ 4 trở đi: Sprint 02.

## 10. Cách làm bản dịch (công bố công khai)

Bản dịch do mô hình ngôn ngữ thực hiện theo từng khối, có bảng thuật ngữ và văn phong thống nhất, sau đó biên tập viên rà soát. Trang `/nguon/` phải nói rõ điều này, không giấu.

## 11. Bổ sung Sprint 02

Thêm một sách vào chủ đề Tâm lý:

| Slug | Tựa Việt | Tác giả | Năm | Chương | Từ nguồn |
|---|---|---|---|---|---|
| `dream-psychology` | Tâm lý học giấc mơ | Sigmund Freud | 1920 | 9 | ~51.800 |

Nguồn Project Gutenberg #15489, bản dịch tiếng Anh của M. D. Eder. Không lấy phần giới thiệu của André Tridon. Tác giả mất 1939, tác phẩm thuộc phạm vi công cộng ở Việt Nam và Hoa Kỳ.
