# Thư mục xuất ngoài project và build EXE — 10/11/2026

## Oracle13: bản sửa 0152/0357/0373 — 18/11/2026

EXE `dist/ImageTranslatorVN-20261117T172809147192Z/ImageTranslatorVN-20261117T172809147192Z.exe` đã build và replay ba ảnh thật PASS, GUI offscreen PASS. Giữ `_internal`, models và `overrides` ở project root; đóng EXE cũ trước khi mở bản mới. Source mở `run_source.bat`, `run.bat` có thể vẫn chọn baseline cũ. [Báo cáo sửa và ảnh đã xuất](ORACLE13_REPAIR_20261118.md).

## Ưu tiên giữ cấu trúc nguồn — 17/11/2026

Quy tắc này thay ưu tiên mở thành hai dòng ở bản trước: nguồn một dòng ưu tiên giữ một dòng và nới ngang; nguồn nhiều dòng ưu tiên số dòng tương ứng và nới chiều ngang/chiều cao cần thiết. Khi không đủ chỗ mới dùng wrap/layout dự phòng. Không cắt nội dung, không vượt ảnh/alpha hoặc đè vùng OCR khác/chữ được bảo vệ. Vẫn có đệm 10px theo chiều cao font cho khung được nới.

Số dòng lấy từ dấu xuống dòng OCR và các hàng box; cache cũ đã gộp dòng bằng dấu cách thì phải ước lượng từ hình dạng hộp và lượng chữ. Đây là ưu tiên hình học, không đảm bảo khôi phục chính xác mọi dòng gốc. Chữ/đoạn dịch quá ngắn có thể cần ít dòng hơn nguồn. Không thay thuật toán OCR hoặc bản dịch trong cache.

EXE mới `dist/ImageTranslatorVN-20261117T154114722381Z/ImageTranslatorVN-20261117T154114722381Z.exe`. Giữ `_internal`, đóng EXE cũ trước khi dùng; `run_source.bat` cũng dùng source mới. `run.bat` vẫn có thể mở EXE baseline. 146 test liên quan PASS, 1 SKIP; EXE replay 5 fixture cấu trúc PASS, GUI offscreen và OCR+Argos E2E thật trên ảnh tổng hợp PASS. [Báo cáo](SOURCE_STRUCTURE_LAYOUT_20261117.md).

## EXE đã xác minh — 17/11/2026

Mở `dist/ImageTranslatorVN-20261117T151253787737Z/ImageTranslatorVN-20261117T151253787737Z.exe`; giữ nguyên thư mục `_internal` bên cạnh và models ở project/models. Đóng ứng dụng cũ trước khi dùng bản này; `run.bat` có thể vẫn mở EXE baseline trong dist/ImageTranslatorVN. Source mới mở bằng `run_source.bat`.

Build.bat thành công. EXE frozen replay ba ảnh lỗi thật và ba fixture khung hai dòng size10/24/40: **6/6 PASS** (`output/erase-layout-20261117/frozen-report.json`). Đây là replay bằng OCR/target đã lưu, không OCR/dịch lại. GUI offscreen EXE PASS (`logs/gui-smoke-20261117T151604Z-4543eb/`). EXE OCR+Argos E2E thật trên ảnh tổng hợp PASS (`output/e2e-validation/20261117T151611Z-52b9a8/`). Chưa kiểm desktop vật lý hoặc đầy đủ bộ truyện bằng EXE.

Bảo toàn cuối: snapshot205/205 file nguyên hash; snapshot bổ sung2620/2620 file ảnh/dữ liệu cây Oracle nguyên hash. `output/erase-layout-20261117/preservation-final.json`. Không thay đổi DB, config, journal, ảnh nguồn, kết quả cũ hoặc EXE baseline.

[Báo cáo sửa mask và khung hai dòng](ERASE_TWO_LINES_20261117.md).

## Môi trường máy hiện tại — 17/11/2026

Checkout `C:\Workspace\WebLocal\IMAGE-TRANSLATOR-VN` đã có `.venv` Python 3.10.9, requirements và PyInstaller 6.12.0; pip check và import audit PASS. Chạy `.\build.bat` trong PowerShell tại checkout này. Chưa đóng gói hoặc xác minh EXE trong lượt setup; chưa cài model. Xem [báo cáo setup](SETUP_20261117.md).

## Renderer cho phép lấn nền 0252/0257 — 14/11/2026

EXE mới: `dist/ImageTranslatorVN-20261113T185906439443Z/ImageTranslatorVN-20261113T185906439443Z.exe`.
194 test liên quan và build.bat PASS. Source replay hai trang thật PASS; EXE
smoke trên fixture cùng OCR boxes/bản dịch PASS. Không gọi AI. Ảnh source không
còn ở vị trí ban đầu sau source replay, nên không gọi EXE fixture là test ảnh
gốc. [Báo cáo và ảnh review](LAYOUT_BACKGROUND_OVERLAP.md). Giữ EXE cũ.

## Renderer LAYOUT_UNFIT 0257 — 14/11/2026

EXE: `dist/ImageTranslatorVN-20261113T183157119104Z/ImageTranslatorVN-20261113T183157119104Z.exe`.
Build.bat và replay dữ liệu thật của 0257 bằng EXE PASS; reuse OCR/bản dịch
cache, không gọi AI. Nới khung có kiểm tra nền/biên/va chạm, giữ fallback an
toàn. [Báo cáo và ảnh review](LAYOUT_UNFIT_0257_FIX.md). Không ghi đè EXE cũ.

## Qoder 20 trang, chữ trắng và giới hạn lệnh — 14/11/2026

EXE: `dist/ImageTranslatorVN-20261113T175152999651Z/ImageTranslatorVN-20261113T175152999651Z.exe`.
Build.bat và EXE Settings/Batch/Whole/resume fixture PASS. Trần 20 ảnh theo
ngân sách, mặc định chữ trắng viền đen; giới hạn Qoder riêng 128 lệnh/lần chạy.
Continue giữ snapshot cũ; lượt mới dùng style mới. [Báo cáo](QODER_BATCH_STYLE_FIX.md).

## EXE sửa Sonus MODEL_UNAVAILABLE — 13/11/2026

`dist/ImageTranslatorVN-20261113T165328912911Z/ImageTranslatorVN-20261113T165328912911Z.exe`.
Build.bat và smoke EXE Sonus Batch/Whole/resume fixture, GUI Settings PASS.
Nhận đúng metadata smodel của Sonus; giữ contract/checkpoint. Đóng bản cũ,
mở bản mới và chủ động Tiếp tục. [Báo cáo sửa lỗi](QODER_SONUS_FIX.md).

## Qoder CLI — EXE bổ sung 13/11/2026

EXE cuối: `dist/ImageTranslatorVN-20261113T162335164318Z/ImageTranslatorVN-20261113T162335164318Z.exe`.
Build bằng build.bat hiện có; module Qoder đóng gói, CLI/auth để ngoài gói.
Source live ba ảnh/một invocation PASS; EXE Settings/Batch/Whole/resume smoke
dùng fixture PASS. Xem [báo cáo](QODER_CLI_REPORT.md) và [cài CLI](QODER_CLI_SETUP.md).
Các release bên dưới là lịch sử. Không xóa/ghi đè EXE cũ.

## Release GUI/cache mới nhất

Mở `dist/ImageTranslatorVN-20261110T152147487436Z/ImageTranslatorVN-20261110T152147487436Z.exe`.
Đã chạy source/EXE pipeline, cache/fresh/cancel/reopen/resume thật; full release
607 PASS/0 FAIL/12 SKIP. Ba request AGY thật hoàn tất (2 ban đầu + 1 được
cấp thêm). Gate GUI sớm được sửa trong QA, cache AGY replay/idle trên EXE cuối
PASS và không thêm request. Production 60 module + main không đổi; release
cuối cũng chạy Offline fresh/cancel/reopen/resume thật.
Giữ `_internal` và models ngoài gói. Chưa nghiệm thu máy sạch.

Build.bat vẫn dùng PyInstaller hiện có, nay workpath riêng theo tên build để
giữ intermediates cũ. Không cần clear SQLite khi dùng **Dịch lại từ đầu**.
[Hướng dẫn cache](CACHE_UI_GUIDE.md) · [Báo cáo](CACHE_UI_REPORT.md).
Các release và ghi chú bên dưới là lịch sử.

## Bản đã nghiệm thu mới nhất

Source/EXE AGY thật, ảnh 0002/0003/0004 và GUI Windows đã PASS; regression
582 PASS/0 FAIL/12 SKIP. Mở
`dist/ImageTranslatorVN-20261110T115939410209Z/ImageTranslatorVN-20261110T115939410209Z.exe`.
Giữ `_internal` và vị trí dưới project/dist; models ngoài EXE, font Windows.
Chưa nghiệm thu máy sạch. [Báo cáo, ảnh và giới hạn](READABILITY_ACCEPTANCE_20261110.md).
EXE cũ và output cũ không tự cập nhật; tạo lượt dịch mới với binary mới.
Các ghi chú chưa chạy test/Git archive phía dưới là lịch sử setup trước đó.

## Thư mục xuất

Batch thư mục ảnh nay cho chọn đích ngoài project hoặc khác ổ đĩa, ví dụ
`D:\MangaTranslated` hoặc `E:\TruyenDaDich`. Thay đổi tại
`core/pipeline.py`: bỏ yêu cầu output nằm dưới ROOT, giữ chặn thư mục gốc/cha
của ứng dụng. Các kiểm tra nguồn, vùng mã/model/cache và containment của từng
file giữ nguyên. Output mới vẫn có tên kèm job ID; không sửa ảnh gốc.

Ảnh đơn/chương truyện đã cho phép đích ngoài ở sources/service.py. Workspace
Whole Chapter thử nghiệm (journal/OCR/receipt/rendered) vẫn dưới
`output/stage3g-*`; bản sửa này xử lý giới hạn batch, không chuyển workspace.

Đã sửa assertion cũ trong tests/test_core.py để kiểm tra ROOT/ROOT.parent bị
chặn thay cho một thư mục ngoài hợp lệ. Kiểm tra AST của hai file thành công;
**không chạy test hoặc ứng dụng** theo yêu cầu người dùng. Chưa xác minh runtime.

## Build bằng PowerShell

Môi trường `.venv` và PyInstaller đã cài. Đóng ứng dụng trước khi build.
Mở PowerShell tại PROJECT_ROOT được xác định từ workspace hiện tại.

Build mặc định chỉ kiểm tra dependency bằng pip check và đóng gói PyInstaller,
không đòi evidence GUI/E2E hoặc chạy test:

```powershell
.\build.bat
```

Nếu muốn build kèm kiểm chứng, tạo bằng chứng GUI/E2E thực rồi dùng tùy chọn:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_gui.py --platform windows
.\.venv\Scripts\python.exe scripts\validate_e2e.py
.\build.bat --validated
```

Chế độ `--validated` giữ gate cũ: hai bước đầu phải PASS thật, đúng fingerprint
và interpreter; sau đó chạy pip check, pytest và PyInstaller. Không giả báo cáo
để đạt gate. Packaging thành công không tự chứng minh EXE/GUI/OCR/dịch hoạt động.

EXE đầu tiên, nếu build thành công:

```text
dist\ImageTranslatorVN\ImageTranslatorVN.exe
```

Nếu bản mặc định đã tồn tại, build.bat tạo tên timestamp:
`dist\ImageTranslatorVN-<timestamp>\ImageTranslatorVN-<timestamp>.exe`;
đọc đường dẫn cuối trong console và `logs/build-*.log`.

Giữ toàn bộ thư mục onedir, gồm `_internal`. Để chạy trong project, giữ đúng
cấu trúc `project/dist/<tên-build>/<tên-build>.exe`: ROOT của binary lấy theo
cấu trúc này. Models nằm ngoài EXE tại `project/models`; config/cache/output
cũng thuộc project. Chỉ chép EXE hoặc một mình thư mục build sang máy khác
không mang theo model. Cần mang nguyên cấu trúc project/runtime tương ứng;
chưa nghiệm thu portable trên máy sạch. Không đưa `.venv` sang máy khác để dùng.

Sau khi sửa source lần nữa, chế độ `--validated` cần evidence GUI/E2E mới.
Ứng dụng source mới nhất mở bằng `run_source.bat`; EXE cũ không tự cập nhật.

## Git & Fork Handoff

Root `D:\WebLocal\IMAGE-TRANSLATOR-VN-main`; branch/HEAD/index không có:
GIT_REPOSITORY_NOT_INITIALIZED. Baseline là archive không `.git`; không có
staged hoặc conflict Git để xử lý. Không tự init; người dùng review/tạo repo
trong Fork. Git diff/check/stat/check-ignore không khả dụng, không ghi PASS.

Thay đổi feature: core/pipeline.py, tests/test_core.py (assertion cũ), README.md,
PROJECT_STATUS.md, docs/USER_GUIDE.md và docs/EXPORT_AND_BUILD.md. Thay đổi
setup trước đó: AGENTS.md, AI_SETUP_HANDOFF.md, INSTALL_REPORT.md,
docs/SETUP_20261110.md. `.gitignore` không đổi. Source/model đã cài giữ nguyên
ngoại trừ đúng hai file Python nêu trên; không dùng ảnh người dùng.

Nên review/commit source/test/docs; không commit venv/model/cache/log/output
hoặc config bootstrap riêng. Không có secret mới trong patch. Evidence setup
tại logs/setup-*. Commit message đề xuất:
`fix: allow batch exports outside the project directory`.
NO_COMMIT, NO_PUSH, NO_TAG, NO_DESTRUCTIVE_GIT.
