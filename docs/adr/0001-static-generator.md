# ADR 0001 — Máy sinh tĩnh bằng Python

- Trạng thái: chấp nhận
- Ngày: 2026-12-09
- Liên quan: BRIEF §7, §8

## Bối cảnh

Khai Trí phát hành 3 sách, 42 chương, dạng trang đọc và EPUB. Nội dung là tệp văn bản trong repo, không có người dùng đăng bài, không dữ liệu động. Yêu cầu khoá: tĩnh 100%, không backend, không đăng nhập, không analytics, Python 3.11+ thuần, không cài thêm gói.

Hai lựa chọn: framework sinh tĩnh phổ biến (Next.js, Astro, Eleventy) hoặc máy sinh bằng Python stdlib.

## Quyết định

Dùng `tools/build.py` bằng Python thuần, đọc `books/` và `site/`, ghi `dist/`.

Ba lý do:

1. Một toolchain. Pipeline nội dung đã là Python. Thêm Node nghĩa là hai môi trường, hai khoá phiên bản, hai kiểu lỗi cài đặt.
2. Không cần gì framework cung cấp. Không hydration, route động, API hay build tăng dần ở quy mô 42 trang. Đó là chi phí vận hành không đổi lại giá trị.
3. Nguồn sự thật là tệp. Script đọc thẳng `book.json`, `NN.en.txt`, `NN.vi.md`, không cần content collection hay schema.

## Hệ quả

Được: build nhanh, không phụ thuộc, đọc hiểu trong một buổi, deploy Vercel chỉ là thư mục tĩnh.

Mất: tự chịu renderer markdown, writer EPUB, sitemap, kiểm link. Không tối ưu ảnh, không search index, không hot reload. Thêm sách phải sửa Python và build lại. Khi vượt vài chục sách hoặc cần tìm kiếm toàn văn, cần xem lại.

## Phương án bị loại

Astro mạnh cho nội dung markdown nhưng kéo theo Node và mô hình build thứ hai. Next.js nặng hơn nhu cầu. Cả hai vi phạm ràng buộc một toolchain.
