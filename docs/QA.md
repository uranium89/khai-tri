# QA: Sprint 01

Người chạy: orchestrator, trên máy local, ngày 09/12/2026. Mọi kết quả dưới đây là đầu ra thật, không phải dự đoán.

## 1. Kiểm tra hợp đồng và dựng trang

| Hạng mục | Cách kiểm | Kết quả |
|---|---|---|
| Hợp đồng sách, link nội bộ, EPUB | `python3 tools/check.py` | **PASS**: 3 sách, 52 trang, 3 epub |
| Bộ dựng EPUB | `python3 -m unittest discover -s tests` | **PASS**: 8/8 test |
| Dựng lại toàn bộ | `python3 tools/build.py` | 3 sách, 42 chương, 3 EPUB, không lỗi |
| Cấu trúc EPUB | `unzip -l dist/epub/the-law.epub` | có `mimetype` đầu tiên, `content.opf`, `nav.xhtml`, `toc.ncx`, bìa, 1 chương |
| Kích thước EPUB | `ls -lh dist/epub/` | 72K, 181K, 150K |
| Bìa phục vụ | `curl -sI .../sach/the-law/cover.jpg` | 200, `image/jpeg` |
| Số chương theo mục lục | `curl .../sach/the-crowd/` | 14 chương, 3 quyển, nhãn quyển tiếng Việt |

## 2. Trình duyệt (Chrome, qua CDP)

| Hạng mục | Cách kiểm | Kết quả |
|---|---|---|
| Không cuộn ngang 1440px | đo `scrollWidth - innerWidth` | 0 |
| Không cuộn ngang 768px | cùng phép đo | 0 |
| Không cuộn ngang 375px | cùng phép đo | 0 |
| Trang chủ đủ 3 thẻ sách | đếm `.book-card` | 3 |
| Bìa hiển thị đúng tỉ lệ | đo hộp bao | 350x525 (2:3), không méo |
| Cỡ chữ đọc | `getComputedStyle(.prose)` | 19px, giãn dòng 31.35px (1.65) |
| Font tự host | `document.fonts.check` | Lora và Be Vietnam Pro tải được |
| Nền tối | bấm "Nền" | `data-theme=dark`, nền `rgb(19,17,16)` |
| Lưu nền tối sau tải lại | reload trang chương | vẫn `dark`, nền tối |
| Lưu cỡ chữ sau tải lại | bấm A+ 2 lần rồi reload | 19px → 21px, giữ nguyên |
| Mục lục mở | bấm "Mục lục" | panel mở, `aria-expanded=true` |
| Chương trước/sau | kiểm HTML chương 03 | có link chương 02 và 04 |
| Đọc khi tắt JS | HTML tĩnh do `build.py` sinh | toàn văn nằm trong `<p>`, không phụ thuộc JS |

## 3. Nội dung

| Hạng mục | Kết quả |
|---|---|
| Số chương | 42: Luật 1, Đám đông 14, Quân vương 27 |
| Tổng từ tiếng Việt | ~128.300 |
| Tỉ lệ đoạn so với bản gốc | trong khoảng 0.7 đến 1.4 cho cả 42 chương |
| Câu sót tiếng Anh | `check.py` không phát hiện (dưới 2% stopword) |
| Dấu tiếng Việt | có ở mọi chương |
| Marker rác (` ``` `, "Bản dịch:", "Dưới đây là") | không còn |

## 4. Lỗi đã phát hiện và đã sửa

1. **Tách đoạn sai ở mốc số trang Gutenberg.** Câu bị cắt làm đôi khi gặp `{2}`. Sửa `join_paragraphs` để nối lại đoạn cụt.
2. **The Law dính mục INDEX ở cuối** (bản Mises) làm khối dịch cuối vô nghĩa. Cắt nguồn tại `INDEX`, dịch lại khối cuối.
3. **The Prince dính "The Life of Castruccio Castracani"** (tác phẩm khác in kèm Gutenberg #1232). Cắt tại `THE LIFE OF CASTRUCCIO`.
4. **Chú thích của bản tiếng Anh lọt vào bản dịch** (Burd, tr. 297...). Lọc ở bước dựng, giữ nguyên chú thích của chính tác giả trong ngoặc vuông.
5. **Nhãn "Quyển III" hiện tiếng Anh** do tựa quyển bị ngắt dòng khi tách. Đã thêm khớp theo tiền tố.
6. **18 khối dịch lỗi lượt đầu** do `--max-turns 4` quá chặt. Tăng lên 8, chạy lại theo kiểu resume; không khối nào còn thiếu.

## 5. Chưa kiểm được

| Hạng mục | Lý do |
|---|---|
| `epubcheck` chính thức | Máy không có JRE (`/usr/bin/java` là stub), không cài thêm. Đã kiểm bằng `check_epub` nội bộ: zip, mimetype, XML, manifest, spine |
| Mở EPUB trên Apple Books / Kindle thật | Không có thiết bị trong phiên này |
| Điều hướng chỉ bằng bàn phím (tab order) | Chưa chạy hết luồng; đã có `:focus-visible` và skip link |
| Trình đọc màn hình | Chưa kiểm |
| Thiết bị di động thật | Chỉ mô phỏng 375px bằng CDP |

## 6. Kết luận

Đạt để phát hành **0.1.0** ở mức "bản đầu, nội dung đọc được, tải được". Ba giới hạn phải nói công khai trên trang Nguồn:

- Đây là bản dịch có trợ giúp mô hình ngôn ngữ, chưa qua biên tập viên chuyên nghiệp.
- Một số chú thích của bản tiếng Anh đã bị lược bỏ.
- EPUB chưa được kiểm bằng `epubcheck` chính thức trong phiên này.

## 7. Bổ sung Sprint 02: Tâm lý học giấc mơ

| Hạng mục | Cách kiểm | Kết quả |
|---|---|---|
| Hợp đồng toàn site | `python3 tools/check.py` | **PASS**: 4 sách, 62 trang, 4 epub |
| Kiểm thử EPUB | `python3 -m unittest discover -s tests` | 8/8 OK |
| Số chương sách mới | `chapters/index.json` | 9 chương, 65.118 từ |
| Tỉ lệ đoạn và từ | so với bản gốc từng chương | 0.9 đến 1.3, không chương nào lệch |
| Mục lục trang sách | `curl /sach/dream-psychology/` | 9 mục |
| Trang chủ | `curl /` | 4 thẻ sách, dòng "4 cuốn · 51 chương" |
| Chủ đề Tâm lý | `curl /chu-de/tam-ly/` | 2 thẻ |
| Trang chương | `curl .../chuong-04.html` | 200, tiêu đề đúng |
| EPUB | `ls -lh` | 180K |
| Chú thích bản tiếng Anh | lọc ở build | không còn cụm "Burd", "tr. 297" |
| `epubcheck` | không chạy | vẫn thiếu JRE, giữ nguyên giới hạn của 0.1.0 |
