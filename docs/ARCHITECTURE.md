# Kiến trúc Khai Trí

Đường đi của nội dung từ Project Gutenberg đến `dist/`. Số liệu và hợp đồng dữ liệu lấy từ `docs/BRIEF.md`, không đổi.

## 1. Luồng dữ liệu

```
gutenberg.org/cache/epub/<id>/pg<id>.txt
        |
        |  prepare_sources.fetch: tải một lần, cache ở books/.sources/
        v
books/.sources/pg<id>.txt
        |
        |  body_lines: cắt header/footer Gutenberg, lấy phần thân
        |  parse_single | parse_crowd | parse_prince: tách chương
        |  join_paragraphs: gộp dòng ngắt cứng thành đoạn
        v
books/<slug>/source.en.txt
books/<slug>/chapters/NN.en.txt
books/<slug>/chapters/index.json      (file, title_en, words)
        |
        |  translate.split_chunks: 1100-1500 từ mỗi khối
        |  translate.translate_one: một lần gọi hermes chat cho mỗi khối
        v
books/<slug>/chapters/.chunks/NN-II.vi.md
        |
        |  assemble.py: nối khối theo thứ tự, kiểm bố cục đoạn
        |  md.render: markdown con -> HTML
        v
books/<slug>/chapters/NN.vi.md  +  HTML từng chương
        |
        |  build: ghép template, chép assets, sinh route, sitemap
        |  epub.build: đóng gói EPUB 3
        v
dist/  (index.html, sach/<slug>/, sach/<slug>/chuong-NN.html,
        chu-de/<topic>/, gioi-thieu/, nguon/, <slug>.epub, sitemap.xml)
        |
        |  check: đọc dist/ và books/, không sửa gì
        v
mã thoát 0 hoặc danh sách lỗi
```

Không có bước nào gọi mạng ngoài `prepare_sources` và `translate`. Build là hàm thuần của `books/` + `site/`.

## 2. Ranh giới module

| Module | Trách nhiệm | Vào | Ra |
|---|---|---|---|
| `tools/prepare_sources.py` | Tải nguồn Gutenberg, cắt phần thân, tách chương, làm sạch. | id Gutenberg + mốc bắt đầu trong `BOOKS` | `source.en.txt`, `chapters/NN.en.txt`, `chapters/index.json` |
| `tools/translate.py` | Chia chương thành khối và dịch từng khối, có resume. | `book.json`, `index.json`, `NN.en.txt`, `glossary.txt` | `.chunks/NN-II.vi.md` |
| `tools/md.py` | Ghép khối thành chương hoàn chỉnh, từ chối markdown ngoài hợp đồng, render HTML. | `.chunks/`, `index.json` | `NN.vi.md`, HTML khối nội dung |
| `tools/epub.py` | Đóng gói EPUB 3 từ HTML đã render, bìa và mục lục. | dữ liệu sách đã build | `<slug>.epub` |
| `tools/build.py` | Điều phối toàn bộ: gọi md, epub, template, assets, sitemap; xoá `dist/` cũ. | `books/`, `site/` | `dist/` |
| `tools/check.py` | Kiểm hợp đồng trên kết quả build, chỉ đọc. | `books/`, `dist/` | mã thoát + báo cáo lỗi |

`build.py` là nơi duy nhất ghi `dist/`. `check.py` không bao giờ sửa `dist/` hay `books/`.

## 3. Hợp đồng dữ liệu

Trường dữ liệu: BRIEF §4 và §5. Kiến trúc ràng buộc thêm bốn điều:

- `index.json` do máy sinh, `book.json.chapters[]` do người viết giữ tựa tiếng Việt. `check.py` đối chiếu: cùng độ dài, cùng thứ tự `file`, đủ `title`.
- `file` là hai chữ số, liên tục từ `01`. Không đánh lại số khi chèn chương.
- Mỗi chương có một `NN.en.txt` và một `NN.vi.md`. Số đoạn bản dịch bằng bản gốc; `md.py` từ chối nếu lệch.
- Markdown chỉ có bốn cấu trúc của BRIEF §5, không frontmatter, không HTML thô. `md.py` chặn, `check.py` kiểm lại trên `dist/`.

## 4. Quyết định: máy sinh tĩnh bằng Python

Ghi đầy đủ ở `docs/adr/0001-static-generator.md`. Ba lý do:

1. Ràng buộc "Python 3 thuần, không pip" đã áp cho pipeline nội dung. Thêm Next.js hay Astro là toolchain thứ hai, thêm Node, thêm lỗi cài đặt.
2. Đầu ra 100% tĩnh, 42 chương. Không cần hydration, islands, ISR hay API route; mọi thứ framework tối ưu đều là chi phí không dùng tới.
3. Nguồn sự thật là tệp trong repo. Script Python đọc thẳng, không cần lớp trừu tượng nội dung ở giữa.

Hai cái giá:

1. Tự viết renderer markdown, writer EPUB, sitemap, kiểm link. Bề mặt lỗi tự chịu, không có thư viện đã kiểm chứng thay thế.
2. Mất hệ sinh thái: không tối ưu ảnh, không build tăng dần, không search index sẵn. Thêm sách là sửa Python và build lại toàn bộ.

## 5. Chế độ lỗi

| Lỗi | Ai bắt | Cách bắt |
|---|---|---|
| Thiếu chương | `check.py` | So `book.json.chapters[]` với `dist/` và với `NN.vi.md`; báo thiếu, thừa, đứt số. |
| Khối dịch rỗng | `translate.py`, `md.py`, `check.py` | `translate` coi tệp ≤200 byte là chưa dịch; `md` từ chối khối rỗng; `check` đòi chương tối thiểu 50 từ. |
| EPUB sai thứ tự mimetype | `epub.py`, `check.py` | `epub` ghi `mimetype` đầu tiên, không nén; `check` mở zip, đòi mục đầu tên `mimetype` và `ZIP_STORED`. |
| Link gãy | `build.py`, `check.py` | `build` giữ tập route đã sinh; `check` quét `href`/`src` trong `dist/`, phân giải tương đối, báo đích không tồn tại. |
| Chương lệch đoạn | `md.py` | So số đoạn với `NN.en.txt`, dừng build. |
| Còn tiếng Anh trong giao diện | `check.py` | Dò chuỗi giao diện theo danh sách từ khoá, không dò nội dung sách. |

`prepare_sources` chỉ bắt lỗi tách nguồn (không thấy mốc, chương <20 từ). Nó không biết gì về bản dịch.

## 6. Thêm sách thứ 4

1. Thêm mục vào `BOOKS` trong `tools/prepare_sources.py`: id Gutenberg, regex mốc bắt đầu, `mode`.
2. Chạy `python3 tools/prepare_sources.py`, đọc `index.json`: đúng số chương, không chương rác.
3. Viết `books/<slug>/book.json` (metadata + `chapters[]` tựa tiếng Việt), `glossary.txt`, `cover.jpg`.
4. Chạy `python3 tools/translate.py --book <slug>`, xử lý mọi khối FAIL.
5. Chạy `python3 tools/build.py` rồi `python3 tools/check.py`.
6. Nếu trang chủ, chủ đề, sitemap đang hardcode danh sách sách, thêm slug rồi build và check lại.

Bước 6 là nợ kỹ thuật đã biết: danh mục nên đọc từ `books/*/book.json`, không viết tay.
