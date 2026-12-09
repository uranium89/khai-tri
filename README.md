# Khai Trí

Thư viện sách cổ điển bằng tiếng Việt. Đọc online, tải EPUB, miễn phí, không quảng cáo.

**Đọc tại: https://khai-tri.vercel.app**

Sách lấy từ Project Gutenberg (phạm vi công cộng). Bản dịch tiếng Việt do dự án thực hiện
và phát hành theo CC BY-SA 4.0.

## Kho sách

| Sách | Tác giả | Chủ đề |
|---|---|---|
| Luật | Frédéric Bastiat | Kinh tế |
| Đám đông | Gustave Le Bon | Tâm lý |
| Quân vương | Niccolò Machiavelli | Lịch sử |
| Tâm lý học giấc mơ | Sigmund Freud | Tâm lý |

## Chạy tại máy

Yêu cầu: Python 3.11 trở lên. Không cần cài gói nào.

```bash
python3 tools/prepare_sources.py   # tách chương từ Project Gutenberg
python3 tools/translate.py --all   # dịch sang tiếng Việt, có resume
python3 tools/build.py             # sinh dist/ gồm HTML và EPUB
python3 -m http.server -d dist 8000
```

Mở http://localhost:8000.

Kiểm tra hợp đồng:

```bash
python3 tools/check.py             # đủ chương, link, EPUB
python3 -m unittest discover -s tests
```

Bản dịch cần một tài khoản Hermes đã cấu hình. Mỗi khối là một lần gọi mô hình.

## Thêm một sách

1. Thêm mục vào `BOOKS` trong `tools/prepare_sources.py` với mã sách Gutenberg.
2. Tạo `books/<slug>/book.json` và `books/<slug>/glossary.txt`.
3. Chạy `prepare_sources.py`, `translate.py --book <slug>`, `build.py`.

## Cấu trúc

```
books/<slug>/        metadata, văn bản gốc, bản dịch theo chương
site/templates/      khung HTML
site/assets/         CSS, JS, font
tools/               chuẩn bị nguồn, dịch, dựng EPUB, dựng site, kiểm tra
dist/                đầu ra tĩnh, đưa lên Vercel
```

## Giấy phép

Mã: MIT. Bản dịch: CC BY-SA 4.0. Chi tiết ở `CONTENT-LICENSE.md`.
