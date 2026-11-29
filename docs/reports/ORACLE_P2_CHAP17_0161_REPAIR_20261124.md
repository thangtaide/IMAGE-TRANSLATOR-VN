# Khôi phục Oracle Chap 17 ảnh 0161 — 24/11/2026

## Kết quả

Đã xử lý ảnh nguồn `Manga/Oracle/第02话2 – tooncn_files/0161.jpg` và xuất
`Manga/Oracle/Chap 17/0161.vi-761816cf.jpg`. Kích thước giữ nguyên 1280×720.
Đã xem ảnh kết quả: thoại được thay bằng tiếng Việt, các credit/email nhỏ sát
mép vẫn giữ nguyên. Fallback tương ứng `0161.vi-612e007a.fallback-original.jpg`
đã xóa sau khi xác minh hash của nó bằng ảnh nguồn và ảnh dịch qua kiểm tra
decode. 191 file khác trong folder đích không đổi.

Sau khi cập nhật checkpoint, journal của chapter là `done`. Audit folder cho
thấy 192/192 file ảnh dịch decode được, không còn fallback hoặc file `.part`.

## Nguyên nhân và thay đổi tool

Run mới nhất dùng job `612e007a…`; 0161 dừng ở `INPAINT/TEXT_REMOVAL_FAILED`.
OCR thật nhận sáu vùng: bốn credit/email nhỏ sát mép, một hoa văn tường OCR
nhầm thành `福`, và một câu thoại thật `是真看不见了啊，看来还挺管用`. Bộ lọc mép
giữ nguyên credit như artwork. Vùng `福` ở giữa ảnh không có nét chữ để xóa,
nên mask rỗng đã dừng cả trang như thiết kế an toàn.

Đã thêm `oracle-chap17-0161-wall-pattern` vào
`overrides/ocr_regions.json`, khóa bằng SHA-256 nguồn
`c0c2901d987401e581a91d4d99afbc295538eb869485687729cf09684146b23d`, text và
polygon chính xác `[[661,375],[673,375],[673,391],[661,391]]`. Override chỉ bỏ
false positive trên đúng ảnh; OCR cache gốc không sửa. Hash hoặc polygon không
khớp thì tool vẫn giữ chặn an toàn. Thêm regression kiểm tra false positive
được bỏ theo evidence trong khi thoại thật vẫn qua inpaint/render.

## Dịch và kiểm thử bằng tool

Bản dịch do assistant hiệu đính: **“Đúng là không thấy gì thật... xem ra có
tác dụng.”** Argos offline đã được thử trước; câu trả về mất ý nên không dùng.
Không gửi ảnh/văn bản lên AGY, Gemini, Groq hoặc API tính phí.

- Chạy `ProcessingManager` trên riêng ảnh 0161 trong journal mới nhất. Tool nạp
  OCR cache thật, áp override, chạy mask/Telea inpaint, layout/render và atomic
  export: 1 hoàn tất, 0 fallback.
- Chạy QA thứ hai trong workspace riêng và bỏ qua OCR cache: PaddleOCR thật
  nhận lại ảnh, override giữ đúng một vùng thoại, rồi pipeline xóa chữ/render/
  export hoàn tất. Ảnh QA khớp byte-for-byte với output đích.
- SHA-256 output: `cec53e3c75b6b71b39f7428c51ea6a4080c28ff19c213f7ce69e77ee594e57d2`.
- QA overlay/crop và ảnh render: `output/chap17-0161-review/`; state/cache QA
  tách riêng. Regression:
  `.venv/Scripts/python.exe -m pytest -q tests/test_stage2_recovery.py tests/test_gray_mask_two_lines.py`
  → **31 passed**. Full suite không chạy.
- Máy ghi kết quả cuối ở `output/chap17-0161-review/repair-result.json`.

## Build

- `build.bat` thành công, EXE mới: `dist/ImageTranslatorVN/ImageTranslatorVN.exe`.
- GUI offscreen smoke trên EXE: PASS, evidence
  `logs/gui-smoke-20261123T174305Z-a87bdf/report.json`.
- `run.bat` và `run_updated.bat` đã trỏ tới EXE mới. Smoke GUI không chạy OCR,
  dịch hoặc xử lý ảnh bên trong frozen runtime; ảnh 0161 được kiểm bằng source
  pipeline, gồm OCR Paddle mới ở lượt QA.

## Git & Fork Handoff

- Root: `C:\Workspace\WebLocal\IMAGE-TRANSLATOR-VN`.
- Baseline branch/status/diff không đọc được vì `git` CLI không có trong
  environment; không suy đoán trạng thái thay đổi có sẵn. Không stage/commit/
  push/tag và không sửa lịch sử.
- `.gitignore` không thay đổi. Source/doc/build cần review: `overrides/ocr_regions.json`,
  `tests/test_stage2_recovery.py`, `PROJECT_STATUS.md`, `docs/TROUBLESHOOTING.md`,
  `docs/USER_GUIDE.md`, `README.md`, `run.bat`, `run_updated.bat`, `BUILD_REPORT.md`
  và báo cáo này.
- Không commit model/cache/database/journal, `Manga` outputs/sources, QA output,
  logs hoặc EXE/_internal. `output`, `cache`, `logs`, `dist`, `build`, `.venv`,
  Manga nằm trong ignore rules hiện có; không đổi ignore policy.
- `git diff --check`, baseline preservation và check-ignore không thể chạy khi
  thiếu Git CLI. Người dùng review/stage trong Fork. NO_COMMIT · NO_PUSH ·
  NO_TAG · NO_DESTRUCTIVE_GIT.
