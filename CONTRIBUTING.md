# Góp sách và sửa lỗi

## Báo lỗi bản dịch

Mở issue tại https://github.com/uranium89/khai-tri/issues với:
- tên sách và số chương,
- câu tiếng Việt đang sai,
- gợi ý sửa (nếu có).

Không cần biết code.

## Thêm một sách mới

Điều kiện: tác phẩm thuộc phạm vi công cộng ở Việt Nam và Hoa Kỳ, có bản trên Project Gutenberg.

1. Thêm mã sách Gutenberg vào `BOOKS` trong `tools/prepare_sources.py`, kèm mốc bắt đầu kết thúc.
2. Tạo `books/<slug>/book.json` theo mẫu trong `docs/BRIEF.md`.
3. Tạo `books/<slug>/glossary.txt`: mỗi dòng `thuật ngữ gốc = cách dịch`, thống nhất toàn sách.
4. Chạy `python3 tools/prepare_sources.py` rồi kiểm tra `chapters/index.json` đúng số chương.
5. Chạy `python3 tools/translate.py --book <slug> --jobs 6`.
6. Chạy `python3 tools/assemble.py`, `python3 tools/build.py`, `python3 tools/check.py`.

## Quy ước

- Không sao chép bản dịch đang bán. Mọi bản dịch phải do dự án làm.
- Không thêm thư viện ngoài. Trang web là HTML tĩnh sinh bằng Python thuần.
- Mỗi thay đổi đi qua pull request, nhãn theo `AGENTS.md`.
