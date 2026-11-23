# Cài model OCR và dịch — 17/11/2026

## Cài đủ OCR, dịch Offline và font — 17/11/2026

- Dùng lại `.venv` Python 3.10.9; không nâng cấp requirements. Audit thực tế: imports 16/16, pins 18/18, Ready True; pip check PASS.
- Đã tải đủ 12/12 model trong CATALOG qua model manager: 8 OCR (det-ch/en/ml, cls, rec-zh/zt/ko/en), 4 Argos (en→vi, zh/zt/ko→en). Kiểm tra cấu trúc và receipt SHA-256 PASS cho tất cả.
- Đã tải NotoSans-Regular.ttf và OFL.txt bằng script của dự án.
- GUI Qt offscreen smoke PASS; OCR Trung giản thể → Argos → mask/inpaint/render/export trên fixture tổng hợp PASS thật, không mock. Không kiểm chứng desktop bằng mắt hoặc build EXE.
- Anh/phồn thể/Hàn đều nạp model và suy luận OCR/dịch được. Đây chỉ là kiểm tra chạy: OCR Hàn sai rõ trên fixture; bản dịch Anh/phồn thể mất nội dung. Không coi PASS kỹ thuật là đạt chất lượng.
- M2M100 là provider tùy chọn chưa có weights/convert; không cần cho Argos mặc định. Chưa thiết lập tài khoản/key dịch AI; không gọi API hoặc dịch vụ tính phí.
- Mở `run_source.bat` để dùng source; chọn ngôn ngữ cụ thể và Offline Argos. Chi tiết: [báo cáo model](docs/SETUP_MODELS_20261117.md).
- Evidence: `logs/setup-models-download-20261117.log`, `logs/install-audit-20261117T144928Z/`, `logs/gui-smoke-20261117T144953Z-465819/`, `output/e2e-validation/20261117T145003Z-021a74/`, `logs/setup-models-20261117-verified/`.
- NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Giới hạn kiểm chứng

Các mẫu là ảnh chữ tổng hợp, không phải truyện thật. Mẫu Hàn nhận sai thành `8Y우우`, dịch thành `8Ywoo`; mẫu Anh bỏ câu chào đầu, phồn thể nhận sai vài ký tự và bỏ ý. Không kết luận độ chính xác hoặc chất lượng dịch đã đạt. Không đổi provider hoặc sửa thuật toán trong nhiệm vụ cài đặt.

Probe phụ lượt đầu gọi sai kiểu trả về tuple của recognize và FAIL ở script chẩn đoán; đã sửa script runtime v2, giữ log cũ. Kết quả xác minh cuối nằm trong `logs/setup-models-20261117-verified/multilingual.json`, không lấy expected text làm OCR hoặc đầu vào dịch.

## Git & Fork Handoff

Root `C:/Workspace/WebLocal/IMAGE-TRANSLATOR-VN`, branch `main`. Git dùng bản đi kèm Fork, không sửa PATH. Baseline có INSTALL_REPORT.md, PROJECT_STATUS.md, docs/EXPORT_AND_BUILD.md bị sửa và docs/SETUP_20261117.md untracked; không staged hoặc xung đột. Giữ nguyên thay đổi có sẵn.

Lượt này bổ sung báo cáo, cập nhật PROJECT_STATUS/INSTALL_REPORT, models/README và assets/fonts/README; thêm font Noto và giấy phép. Không sửa source, requirements, BAT, config hoặc .gitignore. Không ghi đè ảnh gốc, không xử lý chương production. Model/caches/evidence nằm trong runtime được ignore. Font và OFL có thể commit cùng tài liệu; không commit model, venv, cache/log/output, key hoặc config cá nhân. Review bản dịch/nhận dạng sai trước khi dùng thật.

Baseline evidence: logs/setup-models-baseline-files.txt và logs/setup-models-baseline-status.txt. Kiểm tra Git cuối lưu logs/setup-models-git-final-20261117.txt. Commit đề xuất: `docs: record OCR and offline translation model installation`. Người dùng tự review/stage/commit trong Fork.

NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.
