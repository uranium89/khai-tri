# Khai Trí: hệ thiết kế

Sprint 01, đã chốt. Số liệu theo `docs/BRIEF.md`. Token ở `site/assets/tokens.css`.

## 1. Hướng

Thư viện giấy Việt Nam: mực đen trên giấy ngà, một sắc đỏ sơn mài làm điểm nhấn.

Phẳng, kẻ 1px, bo 2px, không gradient. Bóng chỉ cho thanh trên khi cuộn và ngăn mục lục. Đỏ chỉ ở liên kết hover, nút tải EPUB, vạch chương đang đọc, viền trích dẫn. Không làm nền lớn, không cho chữ dài.

Bìa sách là hình duy nhất, tỉ lệ 2:3, viền 1px, không bóng. Không icon trang trí.

## 2. Chữ

Lora cho tiêu đề và nội dung đọc. Be Vietnam Pro cho giao diện. Cả hai OFL, đủ dấu Việt, tự host woff2 ở `site/assets/fonts/`, `font-display: swap`.

`tokens.css` chỉ giữ tên font. `@font-face` thuộc `style.css`. Thiếu font thì rơi về Georgia, vẫn đọc được.

Nghiêng chỉ để nhấn mạnh trong bài. Nhãn giao diện không nghiêng, không viết hoa cả câu.

## 3. Thang chữ

14 nhãn và metadata. 16 giao diện, nút. 19 nội dung đọc ở mọi khổ. 23 tiêu đề mục, tên sách trên thẻ. 28 tiêu đề trang. 32 đến 42 khẩu hiệu, dùng clamp.

Giãn dòng 1.65 khi đọc, 1.45 giao diện, 1.15 tiêu đề lớn. Không cỡ ngoài thang. Đoạn giao diện tối đa 46rem.

## 4. Màu

Sáng: giấy `#F7F2E8`, mặt `#EFE7D8`, mực `#191713`, mờ `#5F574B`, đỏ `#8C2E1E`, kẻ `#D9CFBB`.

Tối: giấy `#131110`, mặt `#1E1B18`, mực `#EEE6D6`, mờ `#A79D8B`, đỏ `#D9775F`, kẻ `#35302A`.

Tương phản WCAG: mực trên giấy 16.04 sáng, 15.17 tối. Mờ trên giấy 6.38 và 7.03. Đỏ trên giấy 7.45 và 6.06. Giấy trên nền đỏ 7.45 và 6.06. Mọi cặp chữ đạt AA, kể cả cỡ 14.

Kẻ chỉ 1.38, không dùng làm chữ hay dấu hiệu trạng thái duy nhất.

Chữ trên nền đỏ dùng `--on-accent`: sáng là giấy, tối là `#131110`. Mực trên nền đỏ chỉ 2.15 và 2.51, không dùng.

Theme bằng `data-theme` trên html. Mặc định theo hệ điều hành, người đọc đổi được bằng nút Nền; lựa chọn lưu trong localStorage.

## 5. Khoảng cách

Thang 4px: 4, 8, 12, 16, 24, 32, 48, 64, 96.

Trên tiêu đề gấp rưỡi dưới. Lề `clamp(20px, 5vw, 48px)`. Khung 72rem canh giữa. Thẻ cách 32. Dòng mục lục cách 8. Đoạn đọc cách 1.1em.

## 6. Thành phần

Thanh trên cao 56px, nền giấy, kẻ dưới 1px, dính trên. Trái tên sách, phải nút mục lục, cỡ chữ, nền tối. Nút tối thiểu 44x44.

Thẻ sách: bìa 2:3 có width và height, tên Lora 23, tác giả mờ 14, nhãn chủ đề 14.

Nút chính nền đỏ, chữ `--on-accent`, cao 44, bo 2. Nút phụ viền `--rule-strong`, nền trong.

Liên kết đỏ, gạch chân 1px offset 3, hover sang `--accent-hover`. Trong bài đọc giữ gạch chân.

Trích dẫn thụt 24, viền trái 2px đỏ, không nghiêng.

Cỡ chữ: A- và A+, mỗi lần 1px trong khoảng 17 đến 23, lưu localStorage, chỉ ghi `--reading-size`.

Mục lục trượt rộng 320, chương đang đọc có vạch đỏ trái.

Cuối chương: link chương trước và sau, chỉ tên. Thêm "Hết chương" và link mục lục.

Trạng thái: rỗng một dòng mờ, không minh hoạ. 404 tiêu đề Lora, một câu, link trang chủ. Dày thì 3 cột, thẻ cao bằng nhau nhờ bìa cố định tỉ lệ, tên tối đa 3 dòng. Không skeleton, chỉ "Đang tải" khi JS mở mục lục.

Chân trang: CC BY-SA 4.0, nguồn Gutenberg, link Giới thiệu và Nguồn, cỡ 14, màu mờ.

## 7. Trang đọc

Cột 68ch, 19px, giãn 1.65, đoạn cách 1.1em, thụt đầu dòng 0.

Tiêu đề mục 23, cách trên 2.5em, dưới 0.8em. Số chương trên tiêu đề, 14, màu mờ. Không drop cap, không viết hoa dòng đầu.

Canh giữa, không sidebar. Mục lục là panel trượt. Màn rộng vẫn 68ch.

## 8. Responsive

360: 1 cột, lề 20, khẩu hiệu 32, chữ đọc 19, mục lục phủ toàn màn hình. Metadata nhãn trên, giá trị dưới. Không cuộn ngang.

768: 2 cột, lề 32, khẩu hiệu 36, mục lục 320.

1440: 3 cột, khung 1152 canh giữa, lề 48.

Kiểm 360 trước, sau 1440. 768 để bắt lỗi chuyển cột.

## 9. Truy cập

AA mọi chữ, số ở mục 4. Focus 2px đỏ, offset 2, không bao giờ `outline: none`.

Bàn phím đi hết: skip link, Escape đóng mục lục và trả focus về nút mở.

Mỗi trang một h1, `lang="vi"`. Phóng 200% không vỡ cột. Tắt chuyển động theo `prefers-reduced-motion`. Không dùng màu làm tín hiệu duy nhất.

Hạn chế: chưa đo bằng trình đọc màn hình thật. Lora 14px có thể mảnh trên màn 1x.
