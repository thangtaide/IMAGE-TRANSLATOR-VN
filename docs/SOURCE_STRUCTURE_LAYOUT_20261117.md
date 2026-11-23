# Giữ cấu trúc vùng chữ trước khi đổi số dòng — 17/11/2026

## Hành vi cuối

Bản trước thường mở nhãn một dòng thành hai hoặc nhiều dòng để giữ font lớn. Theo yêu cầu mới, renderer ưu tiên số dòng của nguồn: một dòng nới ngang, đoạn nhiều dòng tìm cách wrap theo số dòng tương ứng. Ví dụ fixture size10: từ hai dòng về một; size24 từ bốn dòng về một; size40 từ năm dòng về một. Fixture nguồn hai/ba dòng lần lượt giữ hai/ba dòng. Ảnh so sánh `output/structure-layout-20261117/comparison.png`.

Số dòng nguồn được ước lượng trong `_source_line_count`: dấu xuống dòng, các hàng OCR chồng theo trục Y và lượng chữ/tỷ lệ hình học. `group_lines`/cache OCR cũ từng gộp dòng bằng khoảng trắng nên không có transcript từng dòng để lấy số chính xác; không tự viết lại cache/OCR schema hoặc gọi OCR lại. Cột/đoạn cao được ưu tiên nhiều dòng; bản dịch ngắn hoặc hình học không đủ có thể dùng ít/nhiều dòng hơn. Metadata layout thêm `source_line_count` và `structure_preserved` để phân biệt.

`_expand_source_structure` tìm chiều rộng nhỏ nhất đủ số dòng nguồn, giữ anchor OCR trong khung. Dùng font không nhỏ hơn font_min; mức ưu tiên được giới hạn theo chiều cao hàng nguồn để tránh phóng nhãn nhỏ lên font_max toàn ảnh. Font_min lớn hơn chiều cao nguồn vẫn được giữ và khung được nới theo font. Khung có khoảng đệm 10px, tính ascent/descent, stroke và spacing. Tránh OCR khác/protected/planned frames, alpha rỗng và mép ảnh. Hướng xuống dòng do provider thêm không buộc nguồn một dòng thành hai dòng. Nếu giữ cấu trúc không khả thi thì dùng fit/wrap/mở khung cũ; không cắt từ hoặc vẽ chồng để ép giữ số dòng.

Vẫn cho phép nới qua nền/artwork theo quyền đã có từ bản trước. Đây không phải phát hiện biên bong bóng thoại. Bộ mask chữ xám và thuật toán inpaint không đổi trong nhiệm vụ này. IMAGING_REVISION tăng lên v7 để kết quả mới có fingerprint riêng; không sửa checkpoint cũ.

## Kiểm chứng

- `logs/structure-layout-tests.log`: **146 PASS, 1 SKIP**; skip fixture readability-review cũ chưa có trên máy. Kiểm tra raster hình học thật, kể cả 1/2/3/4 dòng, size10/24/40, dòng do provider thêm, paragraph cache cũ, blockers/fallback, alpha/mép ảnh, số và lỗi xóa chữ. Các test pipeline fake OCR/provider là unit test, không phải suy luận AI thật.
- Năm fixture 1 dòng ở size10/24/40 và 2/3 dòng ở size24: source **5/5 PASS** và EXE **5/5 PASS**, layout source/EXE giống nhau. `output/structure-layout-20261117/source-report.json`, `frozen-report.json`, mỗi case có case.json/layout/output. So sánh trước/sau dùng chính source renderer v6 snapshot, không giả lập kết quả CV.
- EXE OCR+Argos E2E thật trên fixture tổng hợp PASS: `output/e2e-validation/20261117T154314Z-fdb3ed/`. GUI offscreen EXE PASS: `logs/gui-smoke-20261117T154322Z-8d241b/`. Không kiểm desktop vật lý hoặc dịch chương thật bằng EXE mới.
- Thử replay ba trang 0012/0025/0086 cũ dừng FileNotFoundError: thư mục nguồn chương12 đã không còn ở vị trí cache ghi nhận trước lượt này. Không tự khôi phục hoặc dùng ảnh đã dịch thay cho ảnh gốc. DB metadata hiện có cũng không trỏ tới nguồn còn tồn tại, nên không tuyên bố replay ảnh truyện thật PASS trong lượt này. Dữ liệu/ảnh QA lượt trước vẫn giữ.
- Không gọi AGY/API/dịch online, không gửi ảnh/văn bản. E2E dùng OCR/Argos offline, không tải model trong job.
- Hash bảo toàn: **2627/2627** file trong snapshot đầu lượt nguyên hash, gồm ảnh/dữ liệu cây Oracle, DB/config/journal, các EXE baseline. `logs/structure-layout-protected.json`, `output/structure-layout-20261117/preservation.json`.

## Chạy bản mới

EXE: `dist/ImageTranslatorVN-20261117T154114722381Z/ImageTranslatorVN-20261117T154114722381Z.exe`. Build.bat PASS, log `logs/build-ImageTranslatorVN-20261117T154114722381Z.log`. Giữ nguyên `_internal` bên cạnh và model ở project/models; đóng EXE cũ rồi mở bản mới trực tiếp. `run_source.bat` chạy source mới, `run.bat` chưa đổi và có thể chọn EXE baseline. Không ghi đè EXE, ảnh hoặc output cũ, không tự chạy lại chương production.

## Git & Fork Handoff

Root `C:/Workspace/WebLocal/IMAGE-TRANSLATOR-VN`, branch `main`; baseline `logs/structure-layout-baseline.txt`: 9 tracked modified và 6 untracked, không staged/xung đột. Giữ toàn bộ thay đổi có sẵn.

Thay đổi riêng: core/imaging.py; tests/test_source_structure_layout.py; điều chỉnh tests/test_gray_mask_two_lines.py, test_safe_layout_expansion.py và test_readability.py để kiểm ưu tiên cấu trúc mới, không bỏ các kiểm tra bảo toàn nội dung/va chạm/biên; PROJECT_STATUS, USER_GUIDE, EXPORT_AND_BUILD và báo cáo này. Không sửa .gitignore, mask, provider, requirements hoặc config. Source/tests/docs cần review/commit; model/log/cache/output/dist không commit. Font/OFL/báo cáo setup và sửa mask trước đó là baseline cần review riêng.

Kiểm cuối ở `logs/structure-layout-git-final.txt`, scan file lớn/credential pattern ở `logs/structure-layout-review-scan.json`; không in giá trị secret. Commit đề xuất: `fix: prefer source line structure before wrapping translations`. Không stage/commit/push/tag hoặc thao tác Git phá hủy; người dùng tự review trong Fork.

NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.
