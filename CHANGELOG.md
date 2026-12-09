# Changelog

Theo [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/). Dự án dùng [SemVer](https://semver.org/lang/vi/).

## [0.2.0] - 2026-12-09

### Thêm

- *Tâm lý học giấc mơ* của Sigmund Freud (1920), 9 chương, khoảng 65.100 từ.
  Nguồn Project Gutenberg #15489. Chủ đề Tâm lý giờ có 2 sách.
- Bìa mới 1200x1800 cho sách thứ tư.
- Mục 11 trong `docs/BRIEF.md` ghi rõ phạm vi bổ sung.

### Sửa

- `tools/check.py` không còn giả định đúng 3 EPUB; kiểm theo số sách thật.
- Trang chủ và trang Giới thiệu đổi từ "ba cuốn" sang "bốn cuốn".
- `tools/translate.py` mặc định dịch cả 4 sách khi không truyền `--book`.

## [0.1.0] - 2026-12-09

Bản đầu tiên. Thư viện chạy được, có nội dung đọc và tải về.

### Thêm

- Ba sách tiếng Việt, 42 chương, khoảng 128.300 từ:
  - *Luật* của Frédéric Bastiat (1850), 1 chương.
  - *Đám đông* của Gustave Le Bon (1895), 14 chương.
  - *Quân vương* của Niccolò Machiavelli (1532), 27 chương.
- Ba chủ đề: Kinh tế, Tâm lý, Lịch sử.
- Trang chủ, kho sách, trang chủ đề, trang sách, trang giới thiệu, trang nguồn.
- Trình đọc tĩnh: cỡ chữ, nền sáng/tối, mục lục trượt, thanh tiến độ, chương trước/sau. Lựa chọn lưu trong localStorage.
- Tải EPUB 3 cho từng sách: bìa, mục lục, đủ chương, metadata tiếng Việt.
- Pipeline Python thuần: tách nguồn Gutenberg, dịch theo khối có resume, ghép chương, dựng site và EPUB, kiểm tra hợp đồng.
- `tools/check.py`: 3 sách, 52 trang, 3 EPUB, link nội bộ, tiếng Việt, cấu trúc EPUB.
- 8 bài kiểm thử cho bộ dựng EPUB.
- GitHub: nhãn, Project #3, milestone `Sprint 01`, 8 issue.

### Ghi chú

- Bản dịch có trợ giúp mô hình ngôn ngữ, đã biên tập nhẹ, chưa qua dịch giả chuyên nghiệp.
- Lược bỏ một số chú thích của bản tiếng Anh; giữ chú thích của tác giả.
- Chưa chạy `epubcheck` chính thức trong môi trường build (không có JRE).
