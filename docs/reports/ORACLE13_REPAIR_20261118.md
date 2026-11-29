# Sửa ba ảnh Oracle13 — 18/11/2026

## Kết quả đã xuất

Nguồn người dùng chỉ định `../Manga/Oracle/13aaa`: 0152.jpg, 0357.jpg, 0373.jpg. Đã đọc và đối chiếu ảnh gốc/overlay OCR. Đã tự viết bản dịch tiếng Việt cho phần thoại, chuẩn hóa nhãn/url theo chữ nhìn thấy trên ảnh. Không gọi AGY, Gemini/Groq/API dịch hoặc tải model; 0 request/token AGY. Không thay bản dịch trong DB hay đánh dấu run production thành công.

Đã xuất JPEG quality95, giữ kích thước1280×720 vào `../Manga/Oracle/Chap 13`:

- `0152.vi-fixed-20261118.jpg`: “Ngươi nói xem, đúng không?”
- `0357.vi-fixed-20261118.jpg`: “Kẻ này quá mạnh, hôm nay hơi rắc rối rồi...” / “Vậy thì sao? Cùng lắm liều một trận!”
- `0373.vi-fixed-20261118.jpg`: “Được rồi.” / “Ta sẽ chặn cô ta lại.” / “Ngươi tìm cơ hội rời đi trước!”

Lưu atomic/no-clobber, tên mới không ghi đè ảnh gốc hoặc fallback cũ. `output/oracle13-repair-20261118/published.json` lưu hash nguồn/output và provenance `Assistant-authored Vietnamese`. Không gọi đây là suy luận của Argos hoặc kết quả AGY mới.

## Nguyên nhân và sửa tool

0152 báo TEXT_REMOVAL_FAILED vì nhận nhầm hoa văn/cạnh cột đỏ thành `福`, target cache còn dịch thành “Hừ”. Không có nét chữ thực để xóa. Thêm đúng một override trong `overrides/ocr_regions.json` với hash ảnh, text và polygon từ OCR cache, có bằng chứng crop/overlay. Rule không dùng tên file làm điều kiện và không bỏ các vùng mask rỗng khác; cơ chế override cũ kiểm tra khớp duy nhất trước khi bỏ. Hoa văn được giữ nguyên.

0357 báo LAYOUT_UNFIT tại sparse-envelope: nhãn góc, email và thoại dài nối nhau bởi các box giao1–2px, union chứa nhiều vùng trống. `_recover_sparse_bands` giữ cụm giao dày, tách tiếp xúc <=8% diện tích nhỏ hơn; chỉ cắt cạnh khung đặt chữ <=8px và mất diện tích <=15%, có gap1px, không sửa polygon/mask OCR. Chỉ áp dụng khi layout ảnh thật đã thất bại guard cũ; vẫn từ chối cấu trúc không tách an toàn. Blockers dùng nhóm đã tách và khung đã đặt, không thêm lại box OCR cũ nằm trong phần tiếp xúc đã tách; preserved regions vẫn được bảo vệ.

0373 báo LAYOUT_UNFIT tại nhãn45×11px, hàng kế tiếp chỉ cách1px. `_join_compact_label_rows` chỉ ghép vùng nhãn nhỏ (rộng<=256, cao<=24, gap0–2px, overlap ngang>=60%) nếu một hàng thấp hơn font line-height và nội dung không vừa font_min. Không ghép các hàng thoại bình thường, không vượt qua box khác. Nội dung/indices được giữ đầy đủ.

Khi xem bản render thật, phát hiện 0357 còn chữ trắng không có viền tối trên nền núi xanh. Thêm `_bright_contrast_glyph_mask`: morphological opening để đo tương phản sáng cục bộ >=28, gray>=200, saturation giới hạn, giữ component có hỗ trợ polygon/giới hạn kích thước và không cắt mép ROI. Không cần giả định mọi chữ trắng có viền đen <=90. Không phủ trắng toàn hộp hoặc bỏ kiểm tra mask rỗng. IMAGING_REVISION v8.

## Sửa riêng bản xuất thủ công

Đối chiếu ảnh thấy dấu chấm cuối dòng 0357 và dấu phẩy cuối các câu 0373 nằm ngoài box OCR cũ. Bản xuất thủ công mở box đến dấu câu thấy rõ (ghi trong `manual_geometry_adjustments` của case), không sửa OCR cache hay cài quy tắc tọa độ này cho mọi ảnh. Rule 0152 là ngoại lệ OCR giả đã xác minh, không biến thành bộ lọc artwork chung. Chữ “Tùy Tính ACG”/url được sửa từ OCR thiếu/sai theo ảnh; không có thay đổi nội dung cache cũ.

## Kiểm chứng

- Baseline ba ảnh tái hiện đúng lỗi INPAINT/RENDER, log/ảnh trong `output/oracle13-repair-20261118/<page>/`. Input hash khớp journal của run cũ dù thư mục nguồn đã đổi tên; OCR cache và target lấy bằng hash/receipt.
- Source replay ba ảnh với target cache cũ **3/3 PASS** và target thủ công **3/3 PASS**: `logs/oracle13-replay.log`. Đây là OCR/target đã lưu + raster thật, không OCR hoặc dịch mạng lại.
- Regression liên quan **173 PASS, 1 SKIP**: `logs/oracle13-tests.log`. Test mới dùng raster trung tính để kiểm chữ trắng nền trung độ, nhãn hai hàng thấp, cụm nhãn sát thoại, bảo toàn toàn bộ từ, giữ font_min/biên/va chạm. 1 SKIP thiếu fixture readability-review cũ. Test pipeline fake OCR/provider là unit test, không coi là AI inference.
- Điều chỉnh regression “unfittable target” để chuỗi không ngắt thực sự rộng hơn toàn ảnh; fallback mới có thể nới ngang cho chuỗi ngắn trước đó bị từ chối, nên không giữ kỳ vọng lỗi đã lỗi thời. Vẫn kiểm renderer không vẽ một phần khi không đủ chỗ.
- Đã xem kết quả ảnh xuất thật; chữ Việt đầy đủ, không cắt/chồng, hoa văn cột 0152 giữ nguyên. Cảnh nền dưới chữ có vệt Telea/inpaint, nhất là tóc/cỏ ở0373; không tuyên bố phục dựng hoàn hảo.
- Hash bảo toàn đầu lượt413 file gồm nguồn/kết quả có sẵn, DB/config/journal, EXE cũ: không file nào thay đổi khi xuất. Chỉ thêm đúng3 JPEG ở Chap13; snapshot `protected.json`, kiểm `preservation.json` trong thư mục QA.

## Build và chạy

EXE bản sửa: `dist/ImageTranslatorVN-20261117T172809147192Z/ImageTranslatorVN-20261117T172809147192Z.exe` (timestamp UTC17/11 tương ứng ngày18/11 giờ Việt Nam). Giữ `_internal` và models/overrides tại project root; source mở `run_source.bat`. EXE cũ không tự cập nhật, `run.bat` có thể vẫn mở baseline. Trạng thái kiểm EXE ghi ở phần hoàn tất bên dưới.

## Git & Fork Handoff

Root `C:/Workspace/WebLocal/IMAGE-TRANSLATOR-VN`, branch main. Baseline `logs/oracle13-repair-baseline.txt`:10 tracked modified,8 untracked; không staged/unmerged. Giữ mọi thay đổi có sẵn, không nhận chúng là kết quả riêng nhiệm vụ này.

Lượt này: core/imaging.py; overrides/ocr_regions.json; tests/test_compact_bands.py, điều chỉnh test_offline_layout.py; PROJECT_STATUS, USER_GUIDE, TROUBLESHOOTING, EXPORT_AND_BUILD và báo cáo này. Không sửa .gitignore, requirements, provider/API hoặc config người dùng. Source/test/docs/override cần review, còn model/cache/log/output/dist/ảnh nguồn và JPEG xuất không commit. Các font/OFL/báo cáo setup và sửa layout trước là baseline cần review riêng.

Kiểm cuối ghi `logs/oracle13-git-final.txt`, scan file lớn/credential pattern ghi `logs/oracle13-review-scan.json`. Commit đề xuất `fix: recover compact OCR bands and white text on midtone backgrounds`. Người dùng tự review/stage/commit trong Fork.

NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Hoàn tất build/EXE và bảo toàn

Build thành công: `dist/ImageTranslatorVN-20261117T172809147192Z/ImageTranslatorVN-20261117T172809147192Z.exe`. Replay ba ảnh với case thủ công đã loại OCR giả/mở vùng dấu câu: source3/3 PASS, EXE3/3 PASS, layout giống nhau; `output/oracle13-repair-20261118/frozen-report.json`. Đây là raster trên ảnh thật bằng OCR/manual target đã lưu, không phải AGY inference. GUI offscreen EXE PASS: `logs/gui-smoke-20261117T173045Z-67d6c4/`. Chưa nghiệm thu desktop vật lý hoặc chạy lại toàn chương bằng EXE.

Kiểm cuối 413/413 file baseline nguyên hash, cả3 JPEG mới khớp hash khi xuất. DB/config/journal/nguồn/EXE cũ không thay đổi; chỉ thêm3 file vào Chap13. `preservation.json` và `published.json` trong thư mục QA.
