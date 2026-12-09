# PRD: Khai Trí, Sprint 01

Nguồn khoá: `docs/BRIEF.md`, không đổi số liệu.
Phạm vi: 3 sách, 42 chương, web tĩnh, có EPUB.

## 1. Người dùng mục tiêu

**Lan, 29 tuổi, nhân viên văn phòng.** Đọc trên điện thoại, 15 phút mỗi sáng trên xe buýt. Muốn sách cổ điển tiếng Việt, miễn phí, không cần tài khoản. Quan tâm cỡ chữ, nền tối, chỗ đang đọc.

**Minh, 41 tuổi, giáo viên.** Cần văn bản tiếng Việt đáng tin để trích dẫn và giao bài. Kiểm tra nguồn, giấy phép, người dịch trước khi dùng. Tải EPUB về máy đọc sách, in vài chương cho lớp.

## 2. User story

### US-01: Trang chủ định hướng
Là người đọc lần đầu, tôi muốn thấy ngay ba cuốn sách và chủ đề, để chọn được một cuốn mà không phải tìm kiếm.

- `/` có đúng 3 bìa, mỗi bìa ghi tựa Việt và tác giả.
- Mỗi bìa dẫn tới `/sach/<slug>/` và trả 200.
- Có đủ 3 chủ đề `kinh-te`, `tam-ly`, `lich-su`, mỗi chủ đề dẫn tới `/chu-de/<topic>/`.
- Giao diện không còn chuỗi tiếng Anh (`tools/check.py` báo 0).

### US-02: Trang sách đủ thông tin
Là người đọc đang cân nhắc, tôi muốn xem mô tả, năm, giấy phép và mục lục, để biết sách có phù hợp và dài bao nhiêu.

- Có bìa kèm `width`/`height`, mô tả 2 đến 3 câu, tác giả, năm, giấy phép CC BY-SA 4.0.
- Mục lục đủ số chương trong `book.json`: Luật 1, Đám đông 14, Quân vương 27.
- Mỗi dòng mục lục dẫn tới trang chương, không link gãy.

### US-03: Đọc online dễ chịu
Là người đọc trên điện thoại, tôi muốn chỉnh cỡ chữ và nền, để đọc lâu mà không mỏi mắt.

- Trang chương render đúng ở 360px và 1440px, không tràn ngang.
- Cỡ chữ và nền sáng/tối giữ nguyên sau khi tải lại.
- Có link chương trước và sau; chương đầu không có link trước.
- Tắt JS vẫn đọc được toàn văn chương.

### US-04: Tải EPUB
Là người đọc muốn đọc offline, tôi muốn tải một tệp EPUB, để đọc trên máy đọc sách khi không có mạng.

- Nút tải trên trang sách trả về tệp `.epub` mở được.
- `mimetype` đứng đầu và không bị nén.
- EPUB có bìa, mục lục, đủ chương đúng thứ tự, tiếng Việt có dấu.

### US-05: Kiểm chứng nguồn
Là giáo viên muốn dùng văn bản, tôi muốn biết bản dịch từ đâu và do ai làm, để trích dẫn đúng và dùng an toàn.

- `/nguon/` nêu 3 nguồn Gutenberg kèm ID, khớp `book.json`.
- Trang ghi giấy phép CC BY-SA 4.0 và cách báo lỗi.
- Trang nói rõ bản dịch do mô hình ngôn ngữ làm theo từng khối, sau đó biên tập viên rà soát.

## 3. Phân loại cho Sprint 01

**Must**
- US-01, US-02, US-03, US-04.
- US-05, vì BRIEF buộc công bố cách làm bản dịch.
- Trang `/gioi-thieu/` và `/chu-de/<topic>/`.
- `python3 tools/check.py` xanh: 42 chương, 0 link gãy, 3 EPUB đúng thứ tự `mimetype`.

**Should**
- Nhớ vị trí đọc trong chương đang mở.
- Mục lục trượt trên màn hình hẹp.
- `sitemap.xml` và thẻ OG từng trang.

**Could**
- Phím tắt chuyển chương.
- Nút chia sẻ liên kết chương.

## 4. Hành trình đọc tới EPUB

1. Vào `/`, thấy khẩu hiệu, 3 chủ đề, 3 bìa, lời giải thích vì sao miễn phí.
2. Bấm một bìa tới `/sach/<slug>/`, hoặc bấm chủ đề rồi chọn sách.
3. Ở trang sách, đọc mô tả và mục lục, thấy nút tải EPUB và giấy phép.
4. Bấm chương đầu, vào trình đọc `/sach/<slug>/chuong-01.html`. Chỉnh cỡ chữ, đổi nền tối nếu cần.
5. Đọc tiếp bằng link chương sau hoặc mục lục trượt. Cần kiểm nguồn thì mở `/nguon/`.
6. Quay lại trang sách, bấm tải EPUB. Không bước nào cần đăng nhập, không quảng cáo.

## 5. Yêu cầu phi chức năng

**Tốc độ.** Tĩnh 100 phần trăm: HTML, CSS, font tự host, ảnh bìa. Không backend, không analytics, không cookie. Ngưỡng Sprint 01: LCP dưới 2,5 giây trên 4G, không layout shift, bìa có `width`/`height`, font subset Latin và Vietnamese.

**Truy cập.** `lang="vi"` toàn site, HTML ngữ nghĩa, điều hướng bằng bàn phím, focus thấy rõ, tương phản tối thiểu 4.5:1. Mục tiêu WCAG 2.1 AA cho luồng đọc. Trình đọc giữ cỡ chữ và nền tối sau khi tải lại.

**SEO.** Mỗi trang có `<title>` và meta description riêng bằng tiếng Việt, canonical, `sitemap.xml`, thẻ OG. Slug giữ nguyên sau khi phát hành. Mỗi trang một `h1`.

**Tiếng Việt.** Dấu đầy đủ, không lẫn tiếng Anh trong giao diện, dùng nháy kép tiếng Việt. Tên riêng nước ngoài giữ nguyên gốc, không phiên âm tuỳ tiện. `tools/check.py` chặn chuỗi tiếng Anh còn sót.

## 6. Ngoài phạm vi Sprint 01

Tìm kiếm toàn văn. Tài khoản và đăng nhập. Bookmark đồng bộ giữa thiết bị. Audio và text to speech. Quảng cáo, newsletter, thanh toán. CMS và trang quản trị. Đa ngôn ngữ. PWA. Bình luận và đánh giá. Upload của người dùng. Sách thứ 4 trở đi (Sprint 02). Đo lường hành vi người đọc.
