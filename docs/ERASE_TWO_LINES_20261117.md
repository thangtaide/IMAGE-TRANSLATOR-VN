# Sửa mask chữ xám và nới khung hai dòng — 17/11/2026

## Nguyên nhân và thay đổi

Log phiên AGY chương 12 có đúng ba lỗi INPAINT/TEXT_REMOVAL_FAILED: 0012, 0025, 0086. Model đã có đủ, lỗi không ở API hoặc dependency. Tái hiện mask cũ từ source HEAD: vùng r4 ở 0012, r3 ở 0025, r2/r3 ở 0086 không có pixel mask. Đây là email/watermark thân xám, viền tối; nhiều pixel chỉ đạt mức 80–140, thấp hơn ngưỡng thân trắng 200 của detector cũ.

`core/imaging.py` thêm detector xám: ngưỡng Otsu trong polygon OCR, ROI kiểm tra rộng hơn, hạt sáng gần nét tối, component có hỗ trợ polygon, giới hạn kích thước và không nối ra mép ROI nội bộ. Cả mask thiếu một phần cũng được bổ sung, không chỉ mask rỗng. Không chọn toàn bộ hộp OCR làm mask, giữ lỗi mask rỗng thật/custom mask sai. Không đổi OCR, provider hoặc thuật toán Telea. IMAGING_REVISION tăng để phân biệt kết quả render.

Renderer thử khung hai dòng trước khi thu nhỏ font. Chiều cao tối thiểu:

`2 × (ascent + descent + 2 × stroke) + line_spacing_hiệu_dụng + 10 px`

Đồng thời kiểm bounding box thực của bản dịch +10 px, giữ chiều cao gốc nếu lớn hơn. Với Noto Sans mặc định/stroke 1: size10 cần44px, size24 cần85px, size40 cần127px. Cố giữ chiều rộng OCR, xuống đúng hai dòng; tránh OCR khác/protected regions/khung đã đặt, mép ảnh và alpha rỗng. Trường hợp không thể mở theo công thức vẫn có fallback wrap/layout cũ hoặc báo LAYOUT_UNFIT. Không cắt bản dịch, không buộc mọi câu vào hai dòng bằng cách bỏ nội dung.

## Kiểm chứng thực tế

- Regression liên quan: **135 PASS, 1 SKIP** (thiếu fixture readability-review cũ); log `logs/erase-layout-tests.log`. Bao gồm raster thật về chữ xám/nét viền, alpha/biên ảnh, số được bảo toàn, thứ tự xóa→render, fallback và khung hai dòng ở size10/24/40. Unit pipeline dùng fake OCR/provider được ghi trong tests; không coi là inference thật.
- Ba ảnh lỗi thật: replay OpenCV + renderer **3/3 PASS**, giữ nguyên OCR/cache và đối chiếu SHA-256 target với journal cũ. Không gọi OCR/AGY/API hoặc gửi ảnh/văn bản khi replay. Evidence `output/erase-layout-20261117/replay/`, so sánh `comparison.png`.
- Source offline E2E với OCR + Argos thật PASS: `output/e2e-validation/20261117T151303Z-3ae022/`. GUI offscreen PASS: `logs/gui-smoke-20261117T151309Z-6c15aa/`. Không đồng nghĩa đã kiểm desktop vật lý.
- Replay bảo toàn 205 file đã snapshot, gồm nguồn và state/config/EXE cũ: `replay/report.json`. Snapshot bổ sung toàn cây Oracle 2620 file dùng để kiểm tra cuối, không gọi đây là baseline từ trước lần sửa.
- Probe chẩn đoán trung gian tạo montage rỗng khi đã hết lỗi mask; không phải lỗi production. Kết quả cuối dựa trên replay/report và regression, không lấy trạng thái script trung gian làm PASS.

## Kết quả và giới hạn

Ảnh đã sửa lưu riêng trong `output/erase-layout-20261117/replay/0012`, `0025`, `0086`, mỗi thư mục có `erased.png`, `translated.png`, mask trước/sau và record layout. Không ghi đè ảnh nguồn hoặc kết quả production, không sửa state journal để giả thành công. Các chữ watermark không nằm trong bất kỳ vùng OCR nào vẫn còn; ví dụ banner trên cùng ở 0012/0086 không được OCR phát hiện. Nền sau inpaint có thể nhòe và chưa phải phục chế hoàn hảo. Bản dịch giữ nguyên nội dung cache, kể cả OCR sai.

## Git & Fork Handoff

Root `C:/Workspace/WebLocal/IMAGE-TRANSLATOR-VN`, branch `main`. Baseline `logs/erase-layout-baseline.txt`: 5 tracked modified (INSTALL_REPORT, PROJECT_STATUS, assets/fonts/README, docs/EXPORT_AND_BUILD, models/README), 4 untracked (font/OFL và hai báo cáo setup); không staged/xung đột. Giữ nguyên thay đổi có sẵn.

Lượt này: core/imaging.py, tests/test_gray_mask_two_lines.py, cập nhật tests/test_safe_layout_expansion.py theo chiến lược hai dòng mới, PROJECT_STATUS, docs/USER_GUIDE, TROUBLESHOOTING, EXPORT_AND_BUILD, báo cáo này. Không đổi .gitignore, requirements hoặc cấu hình người dùng. Source/tests/docs nên review/commit; model/log/cache/output/dist chỉ runtime. Font/OFL và báo cáo setup là thay đổi baseline cần review riêng. Không in secret hoặc stage/commit; kiểm cuối lưu `logs/erase-layout-git-final.txt`: diff --check PASS, không staged/unmerged, ignore runtime đúng; final 9 tracked modified và 6 untracked (bao gồm baseline), không có file review >2 MiB hoặc credential pattern trong các file thay đổi. Rà pattern không chứng minh mọi secret đều vắng mặt. Commit đề xuất `fix: remove faded outlined text and reserve two-line font height`.

NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## EXE đã xác minh — 17/11/2026

Mở `dist/ImageTranslatorVN-20261117T151253787737Z/ImageTranslatorVN-20261117T151253787737Z.exe`; giữ nguyên thư mục `_internal` bên cạnh và models ở project/models. Đóng ứng dụng cũ trước khi dùng bản này; `run.bat` có thể vẫn mở EXE baseline trong dist/ImageTranslatorVN. Source mới mở bằng `run_source.bat`.

Build.bat thành công. EXE frozen replay ba ảnh lỗi thật và ba fixture khung hai dòng size10/24/40: **6/6 PASS** (`output/erase-layout-20261117/frozen-report.json`). Đây là replay bằng OCR/target đã lưu, không OCR/dịch lại. GUI offscreen EXE PASS (`logs/gui-smoke-20261117T151604Z-4543eb/`). EXE OCR+Argos E2E thật trên ảnh tổng hợp PASS (`output/e2e-validation/20261117T151611Z-52b9a8/`). Chưa kiểm desktop vật lý hoặc đầy đủ bộ truyện bằng EXE.

Bảo toàn cuối: snapshot205/205 file nguyên hash; snapshot bổ sung2620/2620 file ảnh/dữ liệu cây Oracle nguyên hash. `output/erase-layout-20261117/preservation-final.json`. Không thay đổi DB, config, journal, ảnh nguồn, kết quả cũ hoặc EXE baseline.
