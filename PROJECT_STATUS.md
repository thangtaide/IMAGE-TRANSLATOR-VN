## Sửa 3 nhánh LAYOUT_UNFIT bóng thoại & tái tổ chức thư mục dự án — 30/11/2026

- Tái hiện và sửa triệt để 3 lỗi `RENDER / LAYOUT_UNFIT` trên ảnh thật `0844.webp` (`Chap 9`), `1060.webp` và `1130.webp` (`Chap 11`) từ cache OCR + bản dịch AI Gemini AGY đã xác thực (0 request AI mới, hash ảnh nguồn không đổi):
  1. `_recover_sparse_bands` (`core/imaging.py`): bổ sung tách đối xứng tại trung điểm phần giao (mỗi box dịch tối đa ≤ 8 px, mất diện tích ≤ 15%) khi một box riêng lẻ không gánh hết độ giao 9–16 px (`0844.webp` giao 13 px dọc nay tách 7 px + 7 px sạch sẽ).
  2. `_separate_bubble_from_outside` + truyền `source_image` vào `plan_layout` (`core/imaging.py`): nhận diện biên bóng thoại trên ảnh trước khi inpaint (tránh việc xóa watermark sát góc làm thủng viền bóng thoại như ở `1060.webp`), đồng thời tách nhóm cột thoại trong bóng khỏi nhãn/watermark ngoài bóng chạm góc (`overlap ≤ 15%`).
  3. Đệm dọc `±4 px` của `constrained_bounds` trong bóng thoại nay kẹp theo `protected_boxes` liền kề (`1130.webp` có vùng ký hiệu giữ nguyên `'2'` cách đáy câu thoại 1 px không còn bị khung đệm đè lên làm mất `inner_fit`).
- Tăng `IMAGING_REVISION` lên `readable-outline-layout-v19-panel-boundary-separation`.
- Kết quả xuất thật: `Chap 9/0844.webp`, `Chap 11/1060.webp`, `Chap 11/1130.webp` đều hoàn tất `1280×1557`, `skipped_regions=[]`, 0 fallback, bản cũ lưu dự phòng ngoài `Manga`.
- Kiểm thử: `tests/test_tolerate_small_and_panel_neighbors.py` 11 passed (thêm 3 test tổng hợp cho 3 nhánh lỗi); bộ hồi quy layout/bubble/recovery 103 passed, 0 failed.
- Dọn rác & tái tổ chức: giải phóng **1.844,36 MB (~1,84 GB)** dữ liệu tạm (`cache/pip`, `wheelhouse`, `downloads`, `build`, nội dung `output/`, `.pytest_cache`, `__pycache__`, log smoke cũ); gom 63 báo cáo lịch sử từ thư mục gốc và `docs/` vào `docs/reports/`, tạo mục lục `docs/README.md`, cập nhật `build.bat` tự xóa thư mục tạm `build/` sau khi đóng gói `dist/ImageTranslatorVN/ImageTranslatorVN.exe`.
- NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Giảm fallback cả trang và sửa lỗi bóng thoại — 29/11/2026

- Nền: sau commit `b14dfd9` (bỏ mọi vùng OCR có mask rỗng trước khi dịch; người dùng chấp nhận hành vi này), nguyên nhân còn lại khiến cả trang về ảnh gốc là một nhóm chữ không xếp được bản dịch (`LAYOUT_UNFIT`).
- Nới có giới hạn (người dùng chốt: chỉ vùng nhỏ/ngắn): nhóm chỉ gồm vùng có ≤ 4 ký tự hoặc diện tích ≤ 0,2% ảnh mà không xếp được (`TRANSLATION_DOES_NOT_FIT`, `SPARSE_OVERLAPPING_BOXES`) thì giữ nguyên pixel gốc quanh vùng đó và vẫn xuất trang kèm cảnh báo; `metadata.kept_source_region_indices` ghi các vùng này. Thoại dài không vừa, hoặc mọi nhóm đều bị nới, vẫn fallback cả trang như cũ. Chỉ áp dụng khi pipeline truyền `source_image`; gọi `render` không có ảnh nguồn (script cũ) giữ hành vi cũ.
- Khung nới 1,5× của bóng thoại trước đây không kiểm vật cản: tái hiện được chữ lấn sang bóng thoại bên cạnh và đè lên vùng chỉ có số/ký hiệu được giữ. Nay mỗi cạnh nới độc lập (0/50/100% về phía khung 1,5×), tránh box chữ khác, vùng giữ nguyên, khung đã đặt và lòng thật (kèm viền) của bóng thoại khác; vẫn cho phép chữ ra ngoài bóng của chính nó.
- Bước dọn trong bóng thoại trước đây tô theo khung chữ nhật của bóng nên ở góc có thể tô trắng lên viền/tranh. Nay chỉ tô trong lòng thật của bóng (vùng sáng lấp lỗ chữ, co 1 px). Mask viền chữ (`_outlined_glyph_mask`) bỏ qua mảng sáng nối ra ngoài vùng chữ (lòng bóng) để halo không gom viền bóng. Đánh đổi: chữ dính liền vào viền bóng có thể còn sót vài nét thay vì xoá luôn viền; chữ cách viền 2–6 px không đổi kết quả.
- Cỡ chữ dễ đọc trong bóng thoại (người dùng chốt): nếu bản dịch chỉ vừa làn của bóng khi thu nhỏ dưới `READABLE_FONT_SIZE = 12` (hoặc `font_min` nếu lớn hơn), thử khung nới 1,5× ở cỡ ≥ 12 trước; không vừa thì vẫn dùng cỡ nhỏ trong làn như cũ. Ảnh tổng hợp: làn 3,5× từng ra 11 px nay 15 px khung nới; các trường hợp đã ≥ 12 px không đổi.
- Vùng mask rỗng bị bỏ qua (từ `b14dfd9`) không được tính là vật cản layout — người dùng chốt giữ nguyên để không tăng `LAYOUT_UNFIT`.
- `IMAGING_REVISION` lên v18.
- Test mới `tests/test_tolerate_small_and_panel_neighbors.py` (8 test, 3 test bóng thoại xác nhận fail trên code cũ). Bộ test xoá/layout/pipeline liên quan (trước bước cỡ chữ dễ đọc): 267 passed; sau bước cỡ chữ dễ đọc, bộ layout/xoá 167 passed, 1 skipped, chỉ còn 2 test layout cũ đỏ, 14 skipped, 10 failed + 2 error đều có sẵn trên `b14dfd9` (2 test layout cũ, GUI/Qt và resume trong môi trường không có PySide6/Paddle). Môi trường kiểm: venv tạm Python 3.10.9 chỉ có numpy/Pillow/opencv-headless/pytest. Chưa chạy full suite, chưa build EXE, chưa replay job thật (máy hiện tại không có cache/output job).
- Ảnh tổng hợp (bóng thoại, chữ trắng viền đen trên tranh, khung kem, bản dịch dài 2–3,5× tiếng Trung): 24/24 layout và 12/12 xoá+render đạt; xoá chữ trắng viền đen trên tranh giữ mức sót 1,1% như trước.
- Nhánh chữ nhãn sát mép hạ cỡ chữ tới 6 px (`plan_layout`, box ≤ 180×36 cách mép ≤ 36 px): người dùng chốt **giữ nguyên** (29/11/2026). Trong pipeline gần như không chạm tới vì `_is_edge_art_text` đã loại box cùng điều kiện; vì giữ nhánh này nên `tests/test_source_structure_layout.py::test_structure_never_allows_overflow_or_truncation_when_no_space_exists` vẫn đỏ (test mong `font_min` không bị hạ). `tests/test_selective_recovery.py::test_nearby_region_blocks_expansion` đỏ vì lý do khác (đường nới ngang chữ Latin), chưa điều tra.
- NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Sửa fallback/layout bóng thoại khi đọc truyện — 29/11/2026

- Nguyên nhân được tái hiện trên 7 trang cũ: một câu trong cùng bóng thoại bị OCR tách thành nhiều box. Box phụ sát viền bóng suy nghĩ không tự phát hiện được panel; vùng mở rộng của box chính sau đó lấn box kế tiếp, làm renderer báo `FINAL_LAYOUT_COLLISION` và xuất fallback ảnh gốc.
- `core/imaging.py`: liên kết mảnh OCR ngắn với panel sáng gần nhất chỉ khi tâm và phần lớn box nằm trong panel; dọn thêm 2–5 px quanh nét OCR nhưng cắt theo biên panel. Các box chung panel được chia làn dọc theo vị trí dòng gốc. Làn ưu tiên độ rộng box OCR, chỉ thử mở rộng tới 1,5× trong giới hạn panel/làn; loại bỏ layout mở rộng cũ nếu nó vượt làn và phương án an toàn không vừa. Tăng `IMAGING_REVISION` lên v16.
- Test liên quan: `tests/test_speech_bubble_cleanup.py`, `tests/test_safe_layout_expansion.py`, `tests/test_error_fallback.py` — 49 passed, 2 cảnh báo dependency, 0 failed.
- Tool integration trên 7 trang lỗi cũ, dùng đúng ảnh chương, OCR đã kiểm tra và bản dịch thật có trong cache; không gọi mạng/provider: `ProcessingManager` báo `done`, 7 completed, 0 failed, 0 fallback. 7 output decode được, đúng 1280×720; hash ảnh nguồn không đổi. Đã xem bằng mắt 0033 (bóng suy nghĩ), 0039 và contact sheet 0244/0329/0376/0463/0602. QA output: `%TEMP%\itvn-thought-bubble-replay-3i6ma76j\translated-pipeline-final2\`; báo cáo: `%TEMP%\itvn-thought-bubble-replay-3i6ma76j\pipeline-final2-report.json`.
- Full suite run trước refinement giới hạn làn cuối: 766 passed, 11 failed, 8 skipped; các lỗi trùng baseline v15 đã ghi phía dưới (API/Gemini, OCR tiếng Hàn, UI resume, output naming, hai layout test cũ, ba ToonCN). Sau refinement đã chạy lại focused suite 49 passed; chưa rerun full suite trên đúng revision cuối. Hai test layout cũ vẫn đỏ và cần điều tra riêng.
- Trạng thái phần sửa bóng thoại: kiểm thử focused và replay ảnh thật đạt; commit nội bộ `724406626cf0ea6e35e9a9b57363b42467a74fb2` đã tạo, không push.
- Hướng dẫn sử dụng và tra cứu lỗi đã cập nhật. Chỉ năm file thuộc phần sửa này được commit; các file/hunk bẩn có sẵn vẫn được giữ unstaged sau commit.
- Công việc tiếp theo: điều tra riêng hai lỗi layout cũ và 9 lỗi nền còn lại trong full suite; không xem 11 lỗi đó là kết quả đã đạt.

## Nới khung thoại tối đa 1,5× — 28/11/2026

- Giữ nguyên ưu tiên bố cục trong panel; nếu nội dung không vừa panel gốc, layout được mở rộng khung tối đa 1,5× chiều rộng và chiều cao panel, cắt ở biên ảnh và chia làn để tránh chồng các vùng OCR kề nhau. Bump `IMAGING_REVISION` lên v15.
- Thêm test bắt buộc đường mở rộng 1,5× với đoạn dài, giữ nguyên toàn bộ ký tự. Test liên quan đạt 35 passed, 1 skipped; `py_compile` đạt. `git diff --check` đạt sau khi sửa khoảng trắng cuối file hướng dẫn.
- Pipeline smoke trên ảnh thật 0002/0003 sau đổi giới hạn đạt 2/2, 0 lỗi/fallback; ảnh được mở kiểm tra, bố cục thường vẫn giữ trong panel gốc. Kết quả tại `%TEMP%\itvn-balloon-forensics\pipeline-smoke-150\output\`.
- Full suite v15: 764 passed, 11 failed, 8 skipped; 11 lỗi ở API/Gemini, OCR tiếng Hàn, UI resume, output naming, hai test layout hiện hữu và ToonCN. Không có lỗi mới trong test panel; không tuyên bố toàn repo đã xanh.
- Trạng thái: triển khai, test liên quan và smoke ảnh thật đạt; commit `0bc48fa` đã tạo, không push. Giữ nguyên các thay đổi chưa commit khác trong working tree.
- Tiếp theo: tiếp tục điều tra 11 test full-suite lỗi ở công việc sau.

## Làm sạch chữ và giữ bản dịch trong bóng thoại sáng — 28/11/2026

- Đã bổ sung nhận diện panel sáng trung tính dạng phẳng; bước xóa làm sạch trọn box OCR bên trong panel và giữ an toàn biên panel. Layout mở rộng được giới hạn trong biên; nhiều box chung một panel được chia làn dọc. `IMAGING_REVISION` hiện là v14 để invalid cache kết quả cũ.
- Thêm `tests/test_speech_bubble_cleanup.py` với cảnh thoại tổng hợp, kiểm tra pixel đã xóa và giới hạn bản dịch.
- Test liên quan: 34 passed, 1 skipped. Pipeline smoke trên hai ảnh thật 0002/0003: lấy OCR Paddle từ cache job thực, dùng lại nội dung dịch đã có, chạy `ProcessingManager` qua erase/render/export: 2/2 hoàn tất, 0 lỗi, 0 fallback. Đã mở xem kết quả ở `%TEMP%\itvn-balloon-forensics\pipeline-smoke\output\0002.webp` và `0003.webp`; chữ gốc sạch trong box, bản dịch nằm trong các panel thoại.
- Full test suite: 763 passed, 11 failed, 8 skipped. Các lỗi còn lại thuộc API/Gemini pipeline, OCR tiếng Hàn, UI resume, output naming, hai test layout hiện hữu và 3 test ToonCN `PermissionError`; chưa xác minh hết các lỗi này là baseline nên không coi toàn repo là đã đạt.
- Trạng thái: chức năng dọn panel / giới hạn layout đã triển khai, test liên quan đạt và smoke test ảnh thật đạt. Commit riêng `508bca9` đã tạo; không push. Nghiệm thu toàn repo chưa hoàn tất do 11 test lỗi. Chưa build EXE.
- Tiếp theo: điều tra các 11 test full-suite đang lỗi, xác định lỗi nền và chạy lại test hồi quy trước khi xác nhận toàn repo ổn định.

## Sửa chẩn đoán và điều tra Oracle Chap 44 — 24/11/2026

- Cache xác nhận job `06a9406126fa117f1e9e651950e3a27afb8892732084ab4c68ac1c740ad23eb5` trên `神谕 第四季 04` → `Chap 44`: cả 7 lỗi INPAINT ở 0016/0026/0030/0073/0078/0173/0207 đều chính xác là `mask rỗng trong vùng OCR`. OCR cache và ảnh nguồn cho thấy đây là watermark/website fansky sát mép; các vùng thoại có mask dương.
- 0098 có nguyên nhân khác: `LAYOUT_UNFIT` do `SPARSE_OVERLAPPING_BOXES`. OCR đưa watermark `买家：...` (box rộng 236 px sát cạnh dưới) vào chung layout với box thoại; edge-art cũ bỏ qua box trên 180 px nên hai vùng chồng nhẹ và hợp thành nhóm có vùng trống lớn. Thêm ngoại lệ hẹp theo prefix watermark, mép <=36 px, cao <=36 px và rộng <=280 px để giữ nó làm artwork. Chưa replay ảnh này.
- Diagnostic nay có `error_detail_code` allowlist: phân biệt `EMPTY_REGION_MASK`, `INPAINT_FAILED`, `INVALID_INPAINT_OUTPUT` và các nhánh layout. Generic image error trong mode AGY không còn gắn protocol `TRANSPORT` tổng hợp; chỉ giữ protocol thực nếu exception có bằng chứng AGY. Record vẫn loại đường dẫn và nội dung OCR/target.
- Bump `IMAGING_REVISION` lên v13 và whole-chapter lên v4. `py_compile` cho bốn module thành công. Build packaging-only ghi đè `dist/ImageTranslatorVN/ImageTranslatorVN.exe` (20,085,692 byte, 24/11/2026 07:31); log `logs/build-ImageTranslatorVN.log`. Chưa chạy tests, GUI smoke hoặc pipeline ảnh; chưa sửa folder kết quả Chap44.
- Evidence: `cache/state.sqlite3` (đọc readonly), `Manga/Oracle/神谕 第四季 04` và `logs/diagnostics/06a9406126fa117f1e9e651950e3a27afb8892732084ab4c68ac1c740ad23eb5/errors.jsonl`. Git CLI không khả dụng. NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Ngăn lăn chuột vô tình đổi lựa chọn — 24/11/2026

- Nguyên nhân: `QComboBox` đổi lựa chọn theo wheel event khi con trỏ đặt trên hộp đóng; khi lăn trang, chế độ dịch có thể bị chuyển ngoài ý muốn.
- Thêm `NoWheelComboBox`: bỏ qua wheel khi danh sách đóng, giữ wheel khi popup đang mở. Áp dụng cho lựa chọn chế độ/ngôn ngữ/provider ở cửa sổ chính, nguồn comic, dịch toàn chương và cài đặt; click và bàn phím vẫn dùng bình thường.
- Đã thay các combo ở `ui/settings_dialog.py`; không chạy test hoặc GUI smoke. Build packaging-only thành công, ghi đè `dist/ImageTranslatorVN/ImageTranslatorVN.exe` (20,085,145 byte, 24/11/2026 06:52); log `logs/build-ImageTranslatorVN.log`. PyInstaller báo hoàn tất. Chưa xác minh runtime giao diện trong EXE.
- NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Phục hồi ảnh 0023 Oracle Chap 42 — 24/11/2026

- Job `f12440ea…` của nguồn `Manga/Oracle/神谕 第四季 02` dừng ở trang 23 (`TEXT_REMOVAL_FAILED`): OCR nhầm watermark nhỏ `zgw`; mask của vùng này rỗng dù hai vùng thoại có mask hợp lệ.
- Thêm OCR override SHA-256 + text + polygon riêng cho watermark của ảnh này trong `overrides/ocr_regions.json`. Không bỏ qua `zgw` toàn cục; ảnh khác vẫn qua kiểm tra bình thường.
- Tự dịch hai vùng thoại, chạy ProcessingManager thật ở chế độ Offline với bản dịch đã chuẩn bị; pipeline hoàn tất 1/1, xóa chữ/render/export thành công. AGY không được gọi. Kết quả `Manga/Oracle/Chap 42/0023.webp`, 1280×720, decode được; SHA-256 khác ảnh nguồn.
- Đã xóa đúng `0023.fallback-original.webp` sau khi xác minh hash fallback trùng ảnh nguồn và output dịch khác hash. Chap42 hiện không còn fallback.
- Build PyInstaller 6.12.0 thành công tại `dist/ImageTranslatorVN/ImageTranslatorVN.exe` (20,084,524 byte, 24/11/2026 06:04); log `logs/build-ImageTranslatorVN.log`. Build là packaging-only, không chạy GUI smoke. Kiểm tra toàn bộ Chap42: 225 ảnh giải mã được, 0 fallback, 0 `.part`.
## Tên ảnh kết quả và fallback — 24/11/2026

- Ảnh dịch hoàn tất giờ giữ basename nguồn và đuôi file theo định dạng output; bỏ `.vi-<job-id>` khỏi tên. Nếu cùng thư mục output đã có bản do ứng dụng xác nhận, lần chạy với recipe khác xuất tên ảnh tương tự trong `runs/<job-id>/` để không ghi đè/checkpoint cũ. File không có receipt hợp lệ hoặc đã bị sửa vẫn được bảo vệ.
- Ảnh fallback giữ hậu tố `.fallback-original` trước phần mở rộng, ví dụ `page.fallback-original.jpg`; giữ nguyên thư mục `original` cho bản chương.
- Bản publish của comic chapter dùng basename từ pipeline, không đổi thành tên chỉ số trang; fallback publish cũng giữ hậu tố fallback.
- Chưa chạy test theo yêu cầu công việc hiện tại; chưa build EXE. Thay đổi áp dụng khi chạy source, EXE cần build lại để nhận code mới.
## AGY INVALID_RESPONSE và build ghi đè — 24/11/2026

- Hai diagnostic cùng một batch/job ghi nhận đầu ra gồm đúng hai object JSON nối liền: parser legacy báo `JSON_PARSE / Extra data`. Event stream kết thúc `ERROR` rồi `DONE`; `structured_output` khớp object thứ hai. Receipt backend vẫn `UNKNOWN`, nên không kết luận request trước đã được backend chấp nhận.
- `providers/agy.py` nay chỉ chấp nhận trường hợp phục hồi hẹp: đúng hai JSON object, bằng chứng finish `ERROR` rồi `DONE`, schema terminal đúng với ID dự kiến, `structured_output` khớp object cuối; sau đó vẫn kiểm tra đầy đủ số hàng/ID/field/text. Không có đủ bằng chứng thì tiếp tục từ chối.
- `tests/test_agy.py`: 33 PASS. AGY live test dùng dữ liệu tổng hợp vô hại, 39/39 kết quả, 1 request, 11.59 giây; không retry/đổi provider. Không gửi lại ảnh truyện hoặc job cũ.
- Build mới ghi đè vào `dist/ImageTranslatorVN/ImageTranslatorVN.exe` (20,084,220 byte, 24/11/2026 02:02); `dist` chỉ còn thư mục `ImageTranslatorVN`. `build.bat` dùng tên cố định; hai launcher dùng cùng đường dẫn. GUI smoke EXE PASS (`logs/gui-smoke-20261123T190249Z-43bc32/report.json`). Đây không phải OCR/MT E2E trong EXE.
- Git CLI không khả dụng trong môi trường, không stage/commit/push. Xem handoff trong phản hồi lượt này.
# Trạng thái Image Translator VN

## Bỏ OCR giả đã xác nhận khi mask rỗng — 24/11/2026

- Các chuỗi được xác nhận từ lỗi thật là `福` (hoa văn cột/tường/thảm ở Oracle13, Chap17 và Chap18) và `3子` (hoa văn rèm ở trang74). Chuỗi khác chỉ bị nghi ngờ chưa thêm vào danh sách.
- Lượt thử đầu sau thay đổi báo `RENDER_ERROR: Số vùng OCR không khớp số bản dịch`: trang pipeline đã lọc `福`, nhưng nhánh lập AGY batch vẫn tính vùng đó. Đã dùng chung `load_effective_ocr_page` ở batch preflight, page renderer và tạo manifest dịch chương; bump recipe whole-chapter để manifest cũ không tái sử dụng danh sách vùng chưa lọc.
- Pipeline chỉ bỏ vùng có text khớp danh sách khi mask riêng rỗng. Nếu mask có nét, vùng vẫn đi qua xử lý; ký tự/vùng khác vẫn dùng fail-safe fallback. Tăng imaging revision để bỏ checkpoint của logic chưa đồng bộ.
- Ảnh 0131 và fallback hiện tại trùng SHA-256, được giữ nguyên; không chạy pipeline trên ảnh này.
- Regression recovery/readability/fallback/whole-chapter và test multipage tái hiện lỗi: 112 PASS, 1 SKIP. Synthetic xác nhận batch và render dùng cùng vùng sau lọc. Không chạy pipeline trên ảnh 0131 và không sửa/xóa fallback.
- Build và GUI smoke PASS: `dist/ImageTranslatorVN-20261123T182933455779Z/ImageTranslatorVN-20261123T182933455779Z.exe` cùng `_internal`; log build `logs/build-ImageTranslatorVN-20261123T182933455779Z.log`, smoke `logs/gui-smoke-20261123T183105Z-a9d5ba/report.json`. Hai launcher đã trỏ đến bản này. Smoke không chạy OCR/MT/ảnh thật.
- Chi tiết trong `docs/TROUBLESHOOTING.md`. NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Khôi phục ảnh Oracle Chap 17 — 0161 — 24/11/2026

- Phiên mới nhất lỗi `TEXT_REMOVAL_FAILED` vì OCR đọc nhầm hoa văn tường thành `福`; vùng đó tạo mask rỗng. OCR cache cho thấy một câu thoại thật và bốn credit/email nhỏ sát mép (được giữ làm artwork).
- Thêm OCR override chỉ khớp SHA-256, text và polygon đã đối chiếu cho ảnh 0161; cache OCR nguồn giữ nguyên. Regression mô phỏng false positive cùng câu thoại thật xác nhận pipeline không còn fallback.
- Tự hiệu đính câu thoại thành “Đúng là không thấy gì thật... xem ra có tác dụng.” và chạy pipeline tool riêng ảnh 0161; sau đó chạy thêm QA riêng với PaddleOCR thật, bỏ qua OCR cache. Cả hai lượt đều hoàn tất OCR/override → xóa chữ → render → ghi ảnh 1280×720; output QA và production trùng SHA-256.
- Ghi kết quả vào `../Manga/Oracle/Chap 17/0161.vi-761816cf.jpg`; xóa đúng fallback 0161 sau khi kiểm hash/đọc ảnh. Journal giờ `done`; kiểm tra folder thấy 192/192 ảnh dịch giải mã được, 0 fallback, 0 `.part`. Ảnh nguồn và 191 output khác được giữ nguyên. Không gọi AGY/Gemini/Groq/API hoặc dịch vụ tính phí.
- `tests/test_stage2_recovery.py tests/test_gray_mask_two_lines.py`: 31 PASS. Full suite chưa chạy. Build `dist/ImageTranslatorVN/ImageTranslatorVN.exe` thành công; GUI smoke EXE PASS. `run.bat` và `run_updated.bat` đã trỏ tới bản mới. Smoke GUI không kiểm OCR/MT trong frozen runtime.
- Chi tiết, hash và ảnh QA: [báo cáo sửa Chap 17/0161](docs/reports/ORACLE_P2_CHAP17_0161_REPAIR_20261124.md). Git CLI không có trong môi trường; xem Git & Fork handoff trong báo cáo.

NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Sửa Oracle13 0152/0357/0373 — 18/11/2026

- Nguồn `../Manga/Oracle/13aaa`, đã tự dịch và xuất `../Manga/Oracle/Chap 13/0152.vi-fixed-20261118.jpg`, `0357.vi-fixed-20261118.jpg`, `0373.vi-fixed-20261118.jpg`. 0 AGY/API requests, không sửa DB/cache/journal hoặc ghi đè ảnh nguồn/kết quả cũ.
- 0152: override có bằng chứng/hash bỏ OCR giả trên hoa văn cột. 0357: tách cụm nhãn dày khỏi thoại chỉ giao nhẹ, dùng khung đã tách làm blockers. 0373: ghép hàng nhãn quá thấp/sát nhau khi font_min không vừa. Mask bổ sung nét trắng không viền tối trên nền trung độ.
- 173 test liên quan PASS/1 SKIP; ba ảnh replay với target cache và bản dịch thủ công đều PASS. Bản xuất thủ công mở vùng chứa dấu câu OCR bỏ sót, cache gốc giữ nguyên. Nền inpaint còn vệt, không coi là phục chế hoàn hảo.
- EXE mới `dist/ImageTranslatorVN-20261117T172809147192Z/ImageTranslatorVN-20261117T172809147192Z.exe` đã build, replay ba ảnh thật source/EXE PASS, GUI offscreen EXE PASS; xem kiểm chứng cuối trong [báo cáo](docs/reports/ORACLE13_REPAIR_20261118.md).
- NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Ưu tiên giữ cấu trúc nguồn — 17/11/2026

Quy tắc này thay ưu tiên mở thành hai dòng ở bản trước: nguồn một dòng ưu tiên giữ một dòng và nới ngang; nguồn nhiều dòng ưu tiên số dòng tương ứng và nới chiều ngang/chiều cao cần thiết. Khi không đủ chỗ mới dùng wrap/layout dự phòng. Không cắt nội dung, không vượt ảnh/alpha hoặc đè vùng OCR khác/chữ được bảo vệ. Vẫn có đệm 10px theo chiều cao font cho khung được nới.

Số dòng lấy từ dấu xuống dòng OCR và các hàng box; cache cũ đã gộp dòng bằng dấu cách thì phải ước lượng từ hình dạng hộp và lượng chữ. Đây là ưu tiên hình học, không đảm bảo khôi phục chính xác mọi dòng gốc. Chữ/đoạn dịch quá ngắn có thể cần ít dòng hơn nguồn. Không thay thuật toán OCR hoặc bản dịch trong cache.

EXE mới `dist/ImageTranslatorVN-20261117T154114722381Z/ImageTranslatorVN-20261117T154114722381Z.exe`. Giữ `_internal`, đóng EXE cũ trước khi dùng; `run_source.bat` cũng dùng source mới. `run.bat` vẫn có thể mở EXE baseline. 146 test liên quan PASS, 1 SKIP; EXE replay 5 fixture cấu trúc PASS, GUI offscreen và OCR+Argos E2E thật trên ảnh tổng hợp PASS. [Báo cáo](docs/reports/SOURCE_STRUCTURE_LAYOUT_20261117.md).

## Sửa mask xám và khung hai dòng — 17/11/2026

- EXE mới `dist/ImageTranslatorVN-20261117T151253787737Z/ImageTranslatorVN-20261117T151253787737Z.exe` đã build; frozen replay 6/6, GUI offscreen và OCR+Argos E2E thật PASS. Giữ `_internal`, đóng EXE cũ trước khi dùng. Chi tiết/bằng chứng trong báo cáo bên dưới.

- Sửa TEXT_REMOVAL_FAILED ở 0012/0025/0086 do watermark thân xám/viền tối bị detector trắng bỏ qua; bổ sung mask tương phản cục bộ, vẫn giữ lỗi mask rỗng thật.
- Khung hai dòng ưu tiên cỡ chữ lớn, dùng 2×(ascent+descent+2×stroke)+spacing+10px, kiểm bbox thật/va chạm/mép ảnh/alpha. Noto size10/stroke1 cần44px, không dùng 2×10+10 để ước lượng thiếu dấu.
- Regression liên quan 135 PASS/1 SKIP. Replay ba ảnh lỗi thật 3/3 PASS bằng OCR/target cache có hash journal, không gọi AI. Source OCR+Argos E2E và GUI offscreen PASS. Chưa coi là nghiệm thu chất lượng/phục hồi texture; chữ không được OCR phát hiện vẫn có thể còn.
- Kết quả sửa riêng `output/erase-layout-20261117/replay/`; giữ ảnh gốc, output cũ, journal/cache. [Báo cáo](docs/reports/ERASE_TWO_LINES_20261117.md).
- NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Cài đủ OCR, dịch Offline và font — 17/11/2026

- Dùng lại `.venv` Python 3.10.9; không nâng cấp requirements. Audit thực tế: imports 16/16, pins 18/18, Ready True; pip check PASS.
- Đã tải đủ 12/12 model trong CATALOG qua model manager: 8 OCR (det-ch/en/ml, cls, rec-zh/zt/ko/en), 4 Argos (en→vi, zh/zt/ko→en). Kiểm tra cấu trúc và receipt SHA-256 PASS cho tất cả.
- Đã tải NotoSans-Regular.ttf và OFL.txt bằng script của dự án.
- GUI Qt offscreen smoke PASS; OCR Trung giản thể → Argos → mask/inpaint/render/export trên fixture tổng hợp PASS thật, không mock. Không kiểm chứng desktop bằng mắt hoặc build EXE.
- Anh/phồn thể/Hàn đều nạp model và suy luận OCR/dịch được. Đây chỉ là kiểm tra chạy: OCR Hàn sai rõ trên fixture; bản dịch Anh/phồn thể mất nội dung. Không coi PASS kỹ thuật là đạt chất lượng.
- M2M100 là provider tùy chọn chưa có weights/convert; không cần cho Argos mặc định. Chưa thiết lập tài khoản/key dịch AI; không gọi API hoặc dịch vụ tính phí.
- Mở `run_source.bat` để dùng source; chọn ngôn ngữ cụ thể và Offline Argos. Chi tiết: [báo cáo model](docs/reports/SETUP_MODELS_20261117.md).
- Evidence: `logs/setup-models-download-20261117.log`, `logs/install-audit-20261117T144928Z/`, `logs/gui-smoke-20261117T144953Z-465819/`, `output/e2e-validation/20261117T145003Z-021a74/`, `logs/setup-models-20261117-verified/`.
- NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Setup môi trường build trên máy hiện tại — 17/11/2026

- Project root: `C:\Workspace\WebLocal\IMAGE-TRANSLATOR-VN`; Git `main`, baseline sạch, không staged file hoặc xung đột.
- Đã cài Python 3.10.9 x64 per-user từ python.org, xác minh chữ ký Python Software Foundation hợp lệ; giữ Python 3.15 và không thêm Python 3.10 vào PATH.
- Tạo `.venv` mới, cài `setuptools==80.9.0` và toàn bộ `requirements.txt`; PyInstaller 6.12.0 chạy được.
- Kiểm tra thực tế: pip check PASS, imports 16/16 PASS, pins 18/18 PASS, audit Ready True. Evidence: `logs/install-audit-20261117T123538Z/`.
- Chưa chạy build.bat, test suite, GUI hoặc OCR/dịch thật. Chưa tải model: model ngoài EXE không phải prerequisite cho build mặc định.
- Có thể chạy `.\build.bat` tại project root. Không suy ra EXE/runtime PASS từ kết quả setup.
- Chi tiết: [báo cáo setup](docs/reports/SETUP_20261117.md). NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Renderer: cho phép mở rộng chữ lấn nền — 14/11/2026

Phản hồi mới dùng bản dịch nhãn `Tùy Tính ACG`, làm nhóm [0,1] của 0252
(64×30) và 0257 (64×32) không vừa; khác với case nhóm [2] trước đó.
Thêm fallback cuối được phép lấn texture/artwork theo yêu cầu người dùng,
tìm rộng đến mép ảnh nhưng tránh OCR/protected/planned frames và alpha rỗng.
Giữ đủ từ, font metrics/stroke/padding/clipping; layout cũ hợp lệ không đổi.

Source replay cả hai trang từ receipt/cache mới PASS: nhóm [0,1] lên 160×46
và 160×44, font 20/hai dòng. Case 0257 receipt cũ giữ nguyên layout. 194 test
liên quan PASS (không full suite); không OCR/dịch lại, không ghi checkpoint.
Thư mục source chương 11 không còn ở vị trí cũ sau source replay; không tự
khôi phục dữ liệu. Giữ ảnh QA và phân biệt EXE fixture với source thật.
[Báo cáo](docs/reports/LAYOUT_BACKGROUND_OVERLAP.md), evidence
`output/layout-overlap-20261113T185141Z/`.
Build.bat PASS; EXE frozen fixture PASS, bytecode renderer khớp source.
EXE: `dist/ImageTranslatorVN-20261113T185906439443Z/ImageTranslatorVN-20261113T185906439443Z.exe`.
Các EXE baseline giữ nguyên hash. DB/settings/journal có thay đổi trong lúc
ứng dụng đang hoạt động; ghi nhận riêng trong data-preservation.json, không
hoàn nguyên hoặc tự nhận toàn bộ dữ liệu runtime bất biến.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Renderer: khung thấp 179×23 và 0257.jpg — 14/11/2026

Tái hiện đúng nhóm [2] từ cache: Arial font 10 wrap hai dòng cao 27 px, box
179×23 không đủ; renderer đã có wrap nhưng chưa mở vùng cho đoạn dịch này.
Thêm fallback layout trên nền phẳng liên thông cục bộ, nới khung có giới hạn,
giữ mép ảnh/biên/texture/alpha, OCR khác và protected numbers. Khung mới được
đo/padding và clip, không cắt chữ; hết chỗ vẫn fallback trước khi vẽ.

0257 thật source và EXE PASS với năm bản dịch khớp hash receipt/checkpoint,
không OCR/dịch lại: nhóm [2] mở lên 8 px thành 179×31, font 11/hai dòng, không
giao email phía dưới. Pixel các vùng vốn hợp lệ giống renderer HEAD. Giữ
font/target nguyên trạng; Arial vẫn thiếu glyph của bốn ký tự CJK trong cache.
Không đổi OCR/provider/mask/inpaint/checkpoint/fallback; pipeline chỉ truyền
preserved_regions để chặn mở rộng lên chữ cần giữ. Không invalidate ảnh done.

187 test liên quan PASS, gồm 15 case layout mới; không full suite. Build.bat
và EXE replay 0257 PASS; 402 file dữ liệu/source/fallback/EXE baseline nguyên
hash. Ảnh sửa để review riêng, không ghi đè output production.
EXE: `dist/ImageTranslatorVN-20261113T183157119104Z/ImageTranslatorVN-20261113T183157119104Z.exe`.
[Báo cáo](docs/reports/LAYOUT_UNFIT_0257_FIX.md), evidence `output/layout-wrap-20261113T181450Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Qoder 20 trang/batch, chữ trắng và REQUEST_BUDGET — 14/11/2026

Trần Qoder Batch/Whole tăng 10→20 ảnh, vẫn bị giới hạn bởi prompt/vùng/output.
Preference và default mới: chữ trắng, viền đen 1 px; renderer không đổi.
Diagnostic trang 0239 là chạm 64 lệnh cục bộ dùng chung AGY, không phải lỗi
Qoder server. Tách qoder_max_requests mặc định 128/lần chạy, chỉnh riêng trong
Settings; chạm trần báo REQUEST_BUDGET, chưa gửi batch, chờ Continue chủ động.
Giữ giới hạn AGY/Groq, không tự retry/fallback.

Continue Qoder giữ màu/viền snapshot cũ và bỏ qua ảnh đã xong; lượt mới dùng
kiểu trắng/đen. Field hạn mức không đổi recipe/fingerprint; journal cũ tương
thích. Không sửa run production (186 done/4 fallback/35 pending khi kiểm tra).

141 test liên quan PASS, Qoder cuối 45 PASS; source/EXE Batch/Whole/resume
fixture và GUI dark PASS. Không gọi Qoder thật. 382/384 file baseline nguyên
hash; hai thay đổi mong đợi là config hiện tại/config mẫu. Index 8 file staged
có sẵn giữ nguyên. Không sửa pipeline ảnh hoặc EXE cũ.

EXE: `dist/ImageTranslatorVN-20261113T175152999651Z/ImageTranslatorVN-20261113T175152999651Z.exe`.
[Báo cáo](docs/reports/QODER_BATCH_STYLE_FIX.md), evidence `output/qoder-batch-style-20261113T174540Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Sửa Sonus báo MODEL_UNAVAILABLE — 13/11/2026

Nguyên nhân adapter so tên Sonus với modelUsage.sonus, trong khi CLI 1.1.89
thật dùng khóa smodel. Thêm ánh xạ đã xác minh; giữ kiểm tra model/JSON/ID,
không đổi model, contract/cache identity hoặc tự retry. Run 225 ảnh của người
dùng vẫn pending nguyên trạng; không gửi lại chương trong QA.

Một invocation Sonus thật mới tái hiện lỗi cũ; CLI trả success, ba ảnh/ba vùng.
Adapter sửa nhận lại nguyên response thật, lưu/reuse receipt PASS, không thêm
generation. 74 test liên quan PASS. Source/EXE Sonus Batch/Whole/resume fixture
và EXE Settings GUI PASS; không phải full suite/live Whole. 319 file baseline
giữ nguyên hash, gồm config/DB/checkpoint/EXE cũ. Không sửa pipeline ảnh/AGY/Groq.

EXE sửa: `dist/ImageTranslatorVN-20261113T165328912911Z/ImageTranslatorVN-20261113T165328912911Z.exe`.
Đóng bản cũ, mở bản này và chủ động Tiếp tục; không xóa cache. Batch bị bản cũ
loại chưa có response trong receipt nên phần pending cần gửi lại, có thể tốn
Credits. [Chi tiết](docs/reports/QODER_SONUS_FIX.md), evidence
`output/qoder-model-fix-20261113T164915Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Qoder CLI provider, Batch/Whole/resume và EXE — 13/11/2026

Đã thêm Qoder CLI vào Cài đặt → AI dịch thuật. CLI thật 1.1.89 đã đăng nhập;
catalog hiện trả Ultimate/Sonus, chưa có effort capability nên không ép flag.
Batch gom nhiều ảnh/một invocation, trần 10 ảnh và ngân sách text/output;
Whole tự chia batch, giữ manifest/receipt/progress. Unknown attempt cần xác
nhận gửi lại một lần; quota dừng, không fallback. Không đổi OCR/imaging/AGY/Groq.

36 test Qoder PASS; bộ cuối 206 PASS/1 deselected (không full suite). Một test
UI baseline kỳ vọng start không có resume=True, trong khi HEAD đã có; ghi riêng,
không sửa để ép PASS. Qoder thật 2/3 invocation: headless JSON PASS; ba ảnh OCR
Trung chung một invocation → render 3/3 PASS, resume skip 3 không gọi thêm.
Whole/EXE Batch và Whole dùng fixture; GUI source/EXE Save/Cancel/reopen/dark
popup PASS ở 100% DPI. 315 file dữ liệu/config riêng/EXE baseline nguyên hash;
config mẫu là thay đổi source có chủ đích. Không xóa cache/DB/output/EXE cũ.

Build.bat và EXE smoke PASS, module Qoder có trong gói; không bundle CLI/auth.
EXE cuối: `dist/ImageTranslatorVN-20261113T162335164318Z/ImageTranslatorVN-20261113T162335164318Z.exe`.
[Setup](docs/QODER_CLI_SETUP.md), [báo cáo và giới hạn](docs/reports/QODER_CLI_REPORT.md),
evidence `output/qoder-integration-20261113T160329Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## GroqCloud chính thức, test cơ bản và EXE — 12/11/2026

Đã thêm nguồn GroqCloud và ba model cố định trong Settings hiện có. Dùng
requests/HTTPS và strict JSON schema, chỉ gửi OCR text. Key lấy từ environment
process hoặc đúng biến User Windows, không lưu/log/bundle key. Reuse Batch/
Whole, snapshot provider/model, tách identity cache, 429/Retry-After dừng an
toàn không auto retry/fallback. Không đổi OCR/mask/inpaint/renderer/layout.

201 testcase liên quan PASS (200 regression và Groq cuối 14, trùng 13).
Source/EXE GUI Save/Cancel, Groq/model, popup tối, DPI 100/150 và mở lại PASS.
Groq thật 3/3 request: đầu 429, sau giới hạn trần output đoạn nhỏ 512 token
kết nối Qwen 200; ảnh OCR → Qwen → render từ EXE 200, 1/1 PASS. Không suy
đoán billing hoặc nguyên nhân duy nhất của 429. Không gọi thêm; không AGY thật.
Whole live/GPT-OSS live chưa chạy, chỉ fixture; không phải full repo regression.

Đã build.bat và chạy EXE mới:
`dist/ImageTranslatorVN-20261111T230840399194Z/ImageTranslatorVN-20261111T230840399194Z.exe`.
Build lại sau sửa nhãn tiến trình Gemini → Groq, 56 test PASS; bản cuối GUI/
reopen/DPI/HTTP fixture PASS. Live chạy ở build đầu; bytecode provider/pipeline/
OCR/render hai bản giống nhau, không gọi live thêm sau khi đủ ba request.
Config/DB/checkpoint/EXE cũ nguyên hash. [Hướng dẫn](docs/GROQCLOUD_SETUP.md),
[báo cáo](docs/reports/GROQCLOUD_REPORT.md), evidence `output/groq-setup-20261111T224304Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Bắt đầu dịch giữ Sonnet đã chọn — 12/11/2026

Tái hiện config Sonnet nhưng Start còn truyền resume_id của journal Gemini
khi skip bật. Sửa GUI tách Start/Continue: Start tạo journal mới theo Settings;
Continue/Retry pin run cũ vào options copy, không ghi model cũ ngược vào
preference. Đổi model khi Start không sửa namespace run riêng trước đó.

117 test liên quan PASS (43 model/cache/UI + 74 multipage/resume/Whole);
GUI source và EXE click Start/Continue, Save/
Cancel, mở lại, DPI 100/150% PASS với worker fixture, 0 request AGY thật.
Đã build và chạy EXE mới:
`dist/ImageTranslatorVN-20261111T192625787431Z/ImageTranslatorVN-20261111T192625787431Z.exe`.
Config, DB/checkpoint và EXE cũ nguyên hash. Không đổi OCR/renderer/parser.
[Chi tiết và kết quả regression bổ sung](docs/reports/SONNET_START_FIX.md), evidence
`output/sonnet-start-fix-20261111T192349Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Renderer offline: OCR boxes giao nhẹ ở góc — 12/11/2026

Đã sửa fallback cho nhóm box thưa vốn gây LAYOUT_UNFIT: chỉ thu hẹp tối đa
8 px/cạnh, giữ ≥85% diện tích box và đủ nội dung ở font_min. Không mở vùng
sang hình khác, không đổi nhóm vốn hợp lệ. OCR engine/grouping, mask/inpaint
giữ nguyên; mask rỗng vẫn báo TEXT_REMOVAL_FAILED. Tăng imaging revision cho
lượt xử lý mới, không migrate/xóa cache hoặc đổi ảnh đã xong.

174 test liên quan PASS (hợp ba bộ, không cộng trùng); không phải full suite.
PaddleOCR + Argos zh→en→vi + inpaint/render offline thật PASS trên ảnh trung
tính, network/AGY 0 lần gọi. E2E Anh ban đầu FAIL do thiếu det-en; không tự
tải model. Không xử lý lại ảnh Chap 27 có nội dung tình dục trực diện, không
xuất thêm ảnh vào thư mục truyện. Chưa build EXE, config/DB/checkpoint/EXE cũ
nguyên hash. [Báo cáo và cách dùng](docs/reports/OFFLINE_LAYOUT_FIX.md), evidence
`output/offline-layout-20261111T185101Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Model AI trong Cài đặt — 11/11/2026

Đã bổ sung catalog cố định AGY 1.5.5, bốn nhóm model trong Cài đặt hiện có;
Gemini ba effort khớp ID/flag, Claude/GPT dùng mặc định model. Config cũ hợp lệ
được giữ; Save/Cancel/persistence, Batch/Whole và snapshot/resume đã kiểm tra.
Không đổi OCR/mask/inpaint/render hoặc content validation.

Regression liên quan 211 PASS; smoke model + ToonCN 40 PASS (trùng chín test).
Ba FAIL đầu do Node thiếu PATH đã chạy lại PASS với Node cài sẵn, không sửa
Bridge. Source và EXE GUI DPI 100/125/150%, popup tối, lưu/đóng/mở lại PASS.

AGY thật dùng đủ 4/4 invocation: Gemini Low Batch PASS, Sonnet Batch PASS,
GPT-OSS Batch FAIL INVALID_RESPONSE/AGENT_TURNS (CLI trả hai lượt), Opus Whole
từ EXE PASS. Không nới guard, không gọi thêm hoặc fallback. **Settings/config
PASS; CHƯA ĐẠT toàn bộ model vì GPT-OSS.** Không gọi regression liên quan là
full suite hoặc khẳng định mức effort nội bộ khi CLI chỉ echo model ID.

Đã chạy build.bat và kiểm EXE mới:
`dist/ImageTranslatorVN-20261111T165120860976Z/ImageTranslatorVN-20261111T165120860976Z.exe`.
Config người dùng và EXE baseline nguyên hash; dữ liệu QA riêng dưới output.
[Báo cáo](docs/reports/AI_MODEL_SETTINGS_REPORT.md),
[hướng dẫn](docs/AI_MODEL_SETTINGS.md), evidence
`output/ai-model-settings-20261111T162337Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## AGY lỗi mới và đồng bộ model — 11/11/2026

Đã được quyền giải mã ba bundle trong RAM, kiểm tra hash/length. Trang 18
`eb5c6904…`: HTTP/2 GOAWAY/server_shutting_down → NETWORK_ERROR. Trang 112
`2e8d41af…`, `6b49ae45…`: terminal ERROR/content safety filters dù exit 0 →
RESPONSE_BLOCKED. Sửa parser classification, diagnostic và banner; không nhận
ERROR/candidate/multi-turn làm thành công. **Trang 112 vẫn BLOCKED_BY_PROVIDER**.

Config thực tế đã trở lại Medium. Tái hiện được stale MainWindow ghi đè lựa
chọn Low trên đĩa khi lưu/đóng; sửa đồng bộ model trước collect/save, cho phép
đổi chủ động trong dialog như cũ. Default source/provider và config hiện tại
đã đặt Low. Trước sửa model 2 FAIL/2 PASS, sau sửa model 48 PASS; regression
toàn phần liên quan **201 PASS**. AGY Low thật thêm 1 request (3 fixture/17
ký tự) PASS 3/3 OCR/dịch/render, 7,875 s; tổng các lượt của agent 2/6, còn 4.
Không gửi lại batch bị chặn, không đổi validator online hoặc pipeline ảnh.

Đã chạy build.bat và EXE mới: GUI/classifier/model Low PASS; offline E2E
normal/cache/fresh/cancel/reopen/resume PASS, không gọi AGY thêm. Lần QA đầu
FAIL do truyền 3 fixture cho driver đòi 1, đã chạy lại đúng 1 fixture PASS.
527 file dữ liệu và EXE cũ nguyên hash. Không tuyên bố hết lỗi provider/filter.
EXE: `dist/ImageTranslatorVN-20261111T144631162670Z/ImageTranslatorVN-20261111T144631162670Z.exe`.
[Báo cáo và dữ kiện](docs/reports/AGY_RECURRING_20261111.md), evidence
`output/agy-recurring-20261111T045708Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Tin cậy bản dịch online và Flash Low — 11/11/2026

Theo yêu cầu mới: mọi provider `online=True` (AGY Batch/Whole, Gemini API,
MyMemory/LibreTranslate) bỏ kiểm tra lại số và marker thuật ngữ sau dịch.
Offline giữ validator; JSON/ID/schema, lỗi provider, checkpoint và mask/layout
guard giữ nguyên. Không làm mất cache/receipt đã có.

Cấu hình hiện tại đã đổi duy nhất model sang `gemini-3.8-flash-low`; catalog
AGY có slug này, source và EXE kiểm tra model/effort low đúng. Không gọi dịch
thêm. 0020 là false positive `归零` → `0`; đã nhận lại payload cũ và render riêng
5 vùng thành công. Hai lỗi mask rỗng 0076/0111 vẫn chưa sửa (target Latin/email
giữ nguyên nhưng pipeline vẫn đòi xóa); không coi đó là lỗi validator nội dung.
Job kiểm tra đã kết thúc: 141 done / 3 fallback; ba lỗi quota 67 là lịch sử.

**283 test liên quan PASS**, source GUI PASS. Đã chạy build.bat và chạy EXE mới
trên Windows: GUI + contract smoke của chính sách online/offline PASS, exit 0.
Smoke dùng target fixture; không tuyên bố có lượt dịch Low thật mới hoặc full
regression toàn project. Không sửa OCR/mask/inpaint/renderer, không đổi EXE cũ.

EXE: `dist/ImageTranslatorVN-20261110T191355235181Z/ImageTranslatorVN-20261110T191355235181Z.exe`.
[Báo cáo/cách dùng/giới hạn](docs/reports/ONLINE_TRANSLATION_TRUST.md), evidence
`output/ai-numeric-policy-20261110T185605Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## AGY Trang 67: quota và phân loại lỗi — 11/11/2026

**BLOCKED_BY_PROVIDER, chưa đạt dịch/render/EXE end-to-end.** Ba attempt
`92565269…`, `74271ef9…`, `ca7cd079…` cùng payload/batch 14 trang/57 vùng,
exit 3: stdout báo `Individual quota reached`, stderr RESOURCE_EXHAUSTED/429.
DPAPI CurrentUser giải mã/đối chiếu hash trong RAM theo quyền nhiệm vụ; không
có bản dịch để khôi phục. Sửa tối thiểu `providers/agy.py` nhận diện explicit
quota string thành QUOTA_EXCEEDED, giữ strict validation và no-auto-retry.

AGY thật **1/6** request: source xử lý riêng OCR đã lưu của 0067 (3 vùng/43
ký tự), cùng model; sau 2,938 s vẫn quota, phân loại/dừng đúng. Không tiêu 5
lượt còn lại, không tạo cache dịch/ảnh giả thành công. Backend/chi phí UNKNOWN.
Trước sửa 58 test PASS; fixture tái hiện 2 FAIL; sau sửa regression liên quan
**148 PASS**, gồm Batch/Whole/timeout/guard/checkpoint/resume. Không sửa OCR,
mask/inpaint/renderer; không chạm production journal hoặc output đã thành công.

Chưa build/chạy EXE vì provider vẫn chặn kiểm thử source end-to-end. Cần quota
khả dụng trở lại trước khi tiếp tục nghiệm thu; EXE cũ chưa chứa sửa đổi này.
[Báo cáo](docs/reports/AGY_PAGE67_QUOTA_REPORT.md), evidence
`output/agy-page67-20261110T181103Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Khôi phục chọn lọc 0014 / 0029 / 0085 — 11/11/2026

**CHƯA ĐẠT chất lượng toàn bộ ba ảnh.** Job `832ba2b6…`: hai NUMERIC_MISMATCH
là false positive `百分之20/70` so với `20%/70%`; đã sửa có namespace cache
riêng, không nới lỏng chữ số/dấu/thứ tự. 0085 LAYOUT_UNFIT do nhãn Latin
62×11 px; fallback mở ngang an toàn 7 px mỗi bên, giữ font_min 8 và toàn target.
Parser AGY cũ ACCEPT 23/23; giải mã đúng capture được cấp quyền trong RAM,
render thử đúng ba ảnh, **không gọi AGY (0/6), không ghi DB production**.

0085 kiểm tra ảnh thật ĐẠT. 0014 còn chữ ngoài OCR; 0029 mask còn sót chữ
trắng/hồng gây nhiễu sau inpaint. Giữ nguyên thuật toán OCR/mask theo giới hạn
nhiệm vụ, không báo ba ảnh hoàn tất chỉ vì numeric/layout PASS.

Regression chọn lọc 182 test khác nhau PASS sau sửa PATH tiến trình cho Node
(lần tổng 181 PASS/1 FAIL môi trường, chạy lại test đó 1 PASS); JS ToonCN 3 PASS.
137 layout ảnh khác giống baseline; 294 file dữ liệu và 12 EXE cũ nguyên hash.
Không chạy full suite/live AGY, không build EXE. Bản EXE cũ chưa chứa sửa đổi.

[Báo cáo/ảnh trước sau/giới hạn](docs/reports/SELECTIVE_RECOVERY_0014_0029_0085.md).
Evidence `output/selective-recovery-20261110T165759Z/`.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## GUI, cache và dịch lại từ đầu — 10/11/2026, 15:25 UTC

**ĐẠT nhiệm vụ trên máy hiện tại.** Fresh tạo UUID/DB/journal/output riêng;
không đọc OCR/translation/checkpoint/output receipt cũ. Checkbox skip hoạt
động; tắt tạo job/output mới, giữ bản cũ. Khôi phục sau mở lại giữ đúng DB
riêng và không che checkpoint chung. Cleanup chỉ OCR/translation của run
riêng đã done, có lease/backup/transaction; không xóa DB, journal hoặc output.

GUI sáu khu vực, nút fresh trực tiếp, cache open/manager, menu/combo/dialog
dark palette. Source/frozen DPI 100/125/150% PASS. Source và EXE thực hiện
normal/cache/fresh, cancel sau OCR thật, reopen/resume đúng namespace; PNG
offline cùng fixture giống hệt byte. Full release 607 PASS/0 FAIL/12 SKIP.

EXE bàn giao đã build/chạy:
`dist/ImageTranslatorVN-20261110T152147487436Z/ImageTranslatorVN-20261110T152147487436Z.exe`.
AGY thật 3 request hoàn tất (2 ban đầu + 1 được cấp thêm), lượt cuối xử lý
3/3 ảnh. Gate GUI cũ kiểm trước queued finished bị FAIL; đã sửa QA chờ đúng
và replay cache thật trên EXE cuối PASS, không gọi thêm. Production bytecode
60 module + main giữ nguyên so với bản AGY đã chạy. Giữ 5 EXE trước nhiệm vụ và mọi
output/cache cũ. Không thêm dependency/model hoặc Stage.

[Hướng dẫn](docs/CACHE_UI_GUIDE.md) · [Báo cáo/ảnh/giới hạn](docs/reports/CACHE_UI_REPORT.md).
Evidence `output/cache-ui-acceptance-20261110T140037Z/`. Không cam kết máy sạch
hoặc website live của các mục SKIP. NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Nghiệm thu source và EXE xóa chữ — 10/11/2026, 12:05 UTC

**ĐẠT bộ ảnh 0002/0003/0004 trên máy hiện tại.** Đã xem inpaint và JPEG xuất
thật, không còn chữ Trung gây nhiễu trong vùng dịch, chữ Việt không chồng/cắt
và giữ đầy đủ target. Còn vệt nền tại dải chữ, được chấp nhận theo tiêu chí đọc.
0011 và 0005–0010 kiểm tra mở rộng bằng payload cũ; 10 ảnh có inpaint/final/layout
giống hệt giữa source và frozen EXE khi dùng cùng payload.

AGY thật: 4/6 lần gọi, tất cả thành công (source Batch/Whole, EXE Batch/Whole),
mỗi request chỉ ba ảnh lỗi. Nguồn và database/output cũ không đổi SHA256.
Regression cuối 582 PASS/0 FAIL/12 SKIP; Node portable đã xử lý ba FAIL môi
trường cũ, không đổi PATH hệ thống hoặc Bridge. Source/exe GUI Windows PASS.

EXE mới đã build và kiểm thử pipeline thực:
`dist/ImageTranslatorVN-20261110T115939410209Z/ImageTranslatorVN-20261110T115939410209Z.exe`.
Giữ toàn bộ onedir và `_internal` dưới project/dist; dùng models/font hiện có,
chưa nghiệm thu máy sạch. Bốn EXE cũ giữ nguyên hash.

[Báo cáo nguyên nhân, ảnh, test, build và giới hạn](docs/reports/READABILITY_ACCEPTANCE_20261110.md).
Evidence mới `output/acceptance-20261110T114108Z/`. Các mục phía dưới là lịch
sử, bao gồm trạng thái chưa build/chưa có Node của lượt trước.
NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.

## Ưu tiên khả năng đọc — mask và layout, 10/11/2026

PROJECT_ROOT được xác định từ workspace/module hiện tại; không dùng đường dẫn
máy cũ. Debug cũ không có tại root này, nên tạo evidence mới từ metadata/cache
hiện có tại output/readability-review, không OCR/dịch/AGY lại.

Kết quả cuối: test liên quan92PASS/0FAIL/0SKIP; hợp đồng chọn lọc42PASS/3FAIL/
0SKIP.3FAIL là JavaScript không tìm thấy Node, Python host hiện có và test host
mock chạy được. Không full regressionPASS, không tự cài Node để làm xanh test.

Sửa mask nét sáng/viền/bóng sát biên; giữ OpenCV Telea và không thêm dependency.
Renderer lập toàn bộ layout trước khi vẽ: đóng nhóm box giao nhau qua envelope,
flow đủ nội dung một lần trong vùng chữ hiện có, không đè vùng dịch khác.
Chỉ loại bản trùng khi polygon+OCR text+target giống hệt; không bỏ câu lặp ở
vị trí khác hoặc bản dịch khác. Nhóm không vừa/sparse không an toàn báo
LAYOUT_UNFIT; mask rỗng/lỗi inpaint báo TEXT_REMOVAL_FAILED, không báo dịch xong.
Lưu render_layout trong metadata; revision mới tách cache ảnh cũ, không sửa job cũ.

Đã xem Original/OCR/mask/inpainted/final của0002,0007,0011.25mục dịch được giữ
đủ,17nhóm render không giao nhau;0011 từ14box xuống8nhóm, nhóm đầu3dòng24px.
Nội dung chính16–28px, credit10px. Theo tiêu chí mới chấp nhận vệt nền nhẹ:
**ĐẠT khả năng đọc trên3ảnh này**, không khẳng định phục hồi nền hoàn hảo hay
chất lượng mọi ảnh. Không full regressionPASS; xem số liệu cuối và giới hạn
môi trường Node trong [báo cáo](docs/reports/READABILITY_REPORT.md).

Chỉ source mới được sửa; không build EXE, không thêm Stage/model hoặc gọi AGY.
Ảnh nguồn/output cũ và database được kiểm hash; không xóa cache/DB/output.
Git & Fork Handoff trong báo cáo. NO_COMMIT, NO_PUSH, NO_TAG, NO_DESTRUCTIVE_GIT.

## AGY AUTH_REQUIRED — chẩn đoán attempt b9a0f3df, 10/11/2026

Attempt `b9a0f3df379d4c019e44445fee05aece` exit 1 sau 60,5s, không phải timeout
300s của batch. Sau khi người dùng cho phép riêng, đọc hai ciphertext bằng
DPAPI trong RAM: terminal ERROR `authentication failed or timed out`; stderr
yêu cầu OAuth và báo hết thời gian đăng nhập 60s. Không lưu plaintext/token/URL
OAuth hoặc gửi raw ra ngoài. CLI hiện tại 1.5.4; chỉ gọi --version/--help.

Sửa providers/agy.py nhận thông báo auth dạng chuỗi thành AUTH_REQUIRED thay
PROVIDER_UNAVAILABLE; ui/provider_notice.py hướng dẫn đăng nhập AGY thủ công.
Không đổi model, guard, tài khoản, key hoặc tự retry. Người dùng cần chạy agy
trong PowerShell và hoàn tất đăng nhập, rồi chủ động Tiếp tục. Chưa chứng minh
backend nhận OCR hoặc model khả dụng. Không sửa journal/cache/output cũ.
Chỉ kiểm tra AST, không chạy bộ test/GUI/dịch. Xem
[báo cáo](docs/reports/AGY_AUTH_REQUIRED_20261110.md) và BUILD_REPORT cho binary mới.

Build bản sửa thành công tại
`dist/ImageTranslatorVN-20261110T091547241775Z/ImageTranslatorVN-20261110T091547241775Z.exe`.
Người dùng xác nhận quên đăng nhập và sẽ tự thử lại trong tool. Chưa ghi nhận
đăng nhập/dịch lại thành công; không tự resume job.

## Build không bắt buộc test — 10/11/2026

Theo yêu cầu chỉ cài/build không test, `build.bat` mặc định chạy pip check và
PyInstaller, không yêu cầu evidence GUI/E2E hoặc chạy pytest. Chế độ
`build.bat --validated` giữ đầy đủ gate thật + pytest cũ; không sửa hoặc giả
evidence. Sửa lỗi SKIPPED do máy mới chưa có latest-gui-smoke/latest E2E.
Packaging thành công không tương đương nghiệm thu ứng dụng. Xem
[hướng dẫn build](docs/EXPORT_AND_BUILD.md) và kết quả thực tế tại BUILD_REPORT.
Không chạy test/GUI/dịch trong lượt này. Git chưa khởi tạo; không commit/push.

Đã chạy build mặc định thật thành công, exit 0; EXE
`dist/ImageTranslatorVN/ImageTranslatorVN.exe` (19.969.246 byte), kèm `_internal`.
Log `logs/build-ImageTranslatorVN.log`; SHA256 và handoff trong BUILD_REPORT.
Chưa mở binary hoặc nghiệm thu runtime/quality. Build mới chứa sửa xuất batch
ngoài project, không sửa gate/evidence để giả trạng thái kiểm chứng.

## Cho phép thư mục xuất batch ngoài project — 10/11/2026

Đã bỏ điều kiện `ProcessingManager.validate()` bắt output nằm dưới ROOT.
Người dùng có thể chọn thư mục xuất riêng ngoài project hoặc khác ổ đĩa.
Giữ chặn output trùng/cha của nguồn, trùng/cha của ứng dụng hoặc nằm trong
khu vực mã/model/cache đã bảo vệ; kiểm tra đường dẫn từng file và bảo toàn
nguồn giữ nguyên. Luồng ảnh đơn/chương truyện đã hỗ trợ xuất ngoài qua
`sources.service.validate_output`, không sửa. Workspace Whole Chapter thử
nghiệm vẫn nội bộ, không mở rộng phạm vi trong bản sửa batch.

Cập nhật assertion cũ trong tests/test_core.py để không còn yêu cầu từ chối
thư mục ngoài project. Chỉ kiểm tra cú pháp AST, không chạy test/GUI/OCR/dịch
hay build theo yêu cầu người dùng; runtime chưa được nghiệm thu. Hướng dẫn
build và đường dẫn EXE: [EXPORT_AND_BUILD.md](docs/EXPORT_AND_BUILD.md).
Git chưa khởi tạo; không stage/commit/push/tag. Xem Git & Fork Handoff tại đó.

## Setup máy hiện tại — 10/11/2026, chỉ cài đặt

Người dùng chọn gốc `D:\WebLocal\IMAGE-TRANSLATOR-VN-main` và yêu cầu
**chỉ cài đặt, không chạy test**. Đã cài Python 3.10.9 x64 cho toàn máy tại
`C:\Program Files\Python310`, song song Python 3.15 hiện có; tạo `.venv` mới
trong project. Cài đủ 18/18 phiên bản trong requirements.txt, setuptools 80.9.0;
pip check: `No broken requirements found.` Đây là kiểm tra metadata cài đặt,
không phải import audit hoặc xác minh runtime.

Đã tải từ danh mục chính thức và verify checksum 5 model: det-ch, rec-zh, cls,
translate-zh_en-1_9, translate-en_vi-1_9. Không cài M2M100/model ngôn ngữ khác.
Không chạy unittest/pytest/import audit/GUI/E2E/build; không xác nhận ứng dụng
hoặc EXE chạy thành công trên máy này. Mở source bằng `run_source.bat`.

Evidence và Git & Fork Handoff: [SETUP_20261110.md](docs/reports/SETUP_20261110.md).
Checkout là bản giải nén không có `.git`: GIT_REPOSITORY_NOT_INITIALIZED.
NO_COMMIT, NO_PUSH, NO_TAG, NO_DESTRUCTIVE_GIT.

## ToonCN qua Chrome — live metadata/tải mẫu/GUI đạt, 10/11/2026

Đã xác minh đăng ký Native Messaging, nhận DOM thật từ Chrome cá nhân sau
Reload, không đọc profile/cookie/token. Truyện为民服务App hiện có32liên kết
chương trên DOM; chương1 có316ảnh data-src trong #readerarea. Tải mẫu3JPEG
720×800 qua chính Chrome, unique hash/thứ tự/bitmap đều hợp lệ; không gọi dịch.
Không coi số chương mới nhất33 là tổng số: danh sách thực có khoảng trống19.

Adapter ToonCN đã đăng ký, hỗ trợ topic/chapter ID tổng quát. GUI Qt offscreen
qua Chrome thật nhận32dòng, chọn1chương, phân tích316ảnh và bật nút Tải và dịch.
Kết nối BẬT/TẮT nằm ngoài vùng input bị khóa, không cần Gửi thủ công mỗi trang.
Chỉ thu thập theo request, giữ lease20s và dữ liệu truyền tạm10phút; không
giám sát/lưu mọi trang duyệt. Quyền vẫn chỉtooncn.net, chưa mở www/domain khác.

Full pytest561PASS/10SKIP/0FAIL; full unittest571ca=561PASS/10SKIP/0ERROR;
targeted cuối67PASS sau bổ sung startup và dọn file tạm an toàn. Dữ liệu bảo vệ
30.950stat/244SHA không đổi. AGY Batch/Whole, model, OCR/renderer không sửa.
Không build/Git commit. Giới hạn: chỉ3/316ảnh được tải QA, không nghiệm thu
OCR/MT/render ToonCN thật. Người dùng Reload bridge mã cuối rồi mở lại source,
bật kết nối và chọn chương cần dịch. Xem [hướng dẫn](extensions/tooncn_bridge/README.md)
và [báo cáo](docs/reports/TOONCN_ADAPTER_INVESTIGATION.md).

## ToonCN — chưa tích hợp, truy cập bị challenge, 09/11/2026

Lịch sử dưới đây đã được thay thế bởi kết quả live ở trên; giữ để đối chiếu.
Chrome cá nhân của người dùng mở được trang nhưng chưa có DOM cho ứng dụng.
Kiểm tra28process Chrome không thấy TCP listener loopback, không tự bật CDP,
đóng/restart/profile/cookie. Đã chuẩn bị extension chỉ ToonCN + Native Messaging
cục bộ và20test local bridge đạt; chưa tự cài/đăng ký host. Người dùng cần
chạy register_host.bat, Chrome Load unpacked thư mục extensions/tooncn_bridge,
rồi bấm Gửi trang trên truyện/chương. Chưa có parser/adapter hoặc ảnh tải thật;
không tính bridge là đã hỗ trợ ToonCN. Xem
[hướng dẫn cấp quyền](extensions/tooncn_bridge/README.md).

Regression cầu nối cuối: full pytest541PASS/10SKIP/0FAIL; unittest riêng bridge
20PASS.30.710stat/242SHA bảo vệ không đổi; source AGY/OCR/renderer nguyên vẹn.
Registry thật/profile Chrome không sửa, native host chưa được đăng ký/cài tự
động. Trạng thái NEEDS_USER_EXTENSION_PERMISSION, không phải adapter PASS.

Bổ sung lượt Chrome có giao diện/profile QA riêng: sau171giây vẫn VERIFYING,
main document HTTP403, chưa có DOM truyện. Đã giữ cửa sổ cho người dùng tự
xác minh, không click CAPTCHA hoặc xuất cookie/token; đang chờ tương tác,
chưa có adapter hoạt động. Evidence logs/tooncn-browser-20261109T162445Z/.

Đã thử URL https://tooncn.net/webtoon/5701569/ bằng HTTP của ứng dụng và
Chrome headless profile QA mới. HTTP bị AccessRestricted, Chrome chỉ nhận
Cloudflare "Just a moment..."; dừng, không vượt challenge. Công cụ web đọc
được tên为民服务App và11liên kết chương (có thể cached), không đọc được reader.
Chưa có danh sách ảnh hoặc mẫu tải hợp lệ, không viết parser phỏng đoán/
đăng ký hỗ trợ giả. AGY/source production không sửa,0lượt dịch;40test nguồn
local/mock PASS,30.710stat/243SHA giữ nguyên. Xem
[khảo sát ToonCN](docs/reports/TOONCN_ADAPTER_INVESTIGATION.md). Không gọi đây là
nghiệm thu ToonCN hoặc yêu cầu người dùng cung cấp DOM.

## AGY Batch chương5 đã đủ109ảnh sau sửa runner, 09/11/2026

Batch và Whole đều109/109bitmap hợp lệ,93vùng dịch trên51trang có chữ;
58trang không có vùng cần dịch,0fallback lỗi. Đã dùng đủ6/6invocation thật,
không gửi thêm. Hai lượt cuối81.750s/22.328s, pacing8s (gap10.078s); giữ nguyên
59ảnh Batch và109ảnh Whole trước đó theo168SHA/receipt, chỉ xử lý50pending QA.

Đã chứng minh wrapper cũ cắt tại90.250s, trùng ngân sách CLI90s, và fixture
runner cũ có thể để child sống sau root exit. Runner mới dùng Windows Job
Object cách ly cây riêng, cleanup kiểm tra active0, không kill session khác;
CLI Batch300s trong setting10–300s, wrapper thêm15s, Whole600s không đổi.
Init/input không phải terminal, không kéo dài deadline; partial không được
chấp nhận. Nguyên nhân upstream lượt cũ không có terminal vẫn chưa chứng minh.

Không đổi planner, guard hooks/MCP, numeric/glossary, model hoặc provider khác.
Source/default và setting cá nhân AGY đổi300s có backup riêng. Không sửa DB,
journal/output lịch sử; journal/DB của đúng QA Batch tiếp tục bằng ResumeStore
có sẵn. Xem [nghiệm thu và lịch sử](docs/reports/AGY_CHAPTER5_ACCEPTANCE_REPORT.md).

Regression cuối: pytest521PASS/10SKIP/0FAIL; unittest531ca=521PASS/10SKIP/
0ERROR,208.609s. Lượt unittest đầu có1lỗi fixture downloader không tái hiện khi
chạy riêng và full tuần tự; giữ log và ghi giới hạn, không sửa downloader.
30.240stat không mất file; thay đổi chỉ đúng QA DB/journal/SHM và setting
timeout.2.514SHA lịch sử chỉ khác hooks đã đổi trước đó và setting có chủ đích.
Git10tracked modified/6untracked,0staged, diff --check exit0; .gitignore không đổi.

## AGY chương5 — khôi phục guard, live QA còn bị timeout, 09/11/2026

Mục dưới giữ kết quả của lượt trước; đã được cập nhật bởi nghiệm thu ở trên.

**Whole109/109đã nghiệm thu pipeline; Batch59/109.** CLI1.5.3 strict validator xác
nhận enabled=false boolean; đã backup DACL riêng và chỉ tắt một hook, giữ
nguyên handlers/MCP. Guard nhận disabled-only nhưng vẫn fail-closed với
active/default/unknown/plugin/MCP; recheck trước invocation. Session dịch
bỏ plan (chèn /plan), giữ strict deny/sandbox. Parser chỉ nhận finish nội bộ
khớp đủ schema/terminal; các tool khác kể cả denied vẫn chặn. Numeric/glossary,
planner24trang/60vùng/3.000ký tự, timeout90s/600s và model giữ nguyên.

4/6invocation thật: lượt đầu parser từ chối; lượt sửa dịch44vùng và render59
trang (24trang có chữ,35không có vùng cần dịch); batch sau TIMEOUT tại trang60.
0fallback lỗi. Partial không có terminal result, backend UNKNOWN nên đã
khóa gửi thêm. Người dùng sau đó cho phép riêng1Whole mới: CLI91.562s,
93vùng hợp lệ,109output,0fallback;51trang có chữ/58không có vùng cần dịch.
Không tự retry Batch; chờ quyết định về50pending. Output cũ giữ riêng.

Regression cuối:pytest510pass/10skip/0fail; unittest bootstrap510pass/10skip/
0error. Lượt unittest trực tiếp lỗi import typing.Self được giữ riêng; chạy
bootstrap runtime trước Qt khắc phục, không đổi dependencies/runtime source.
29.285stat/2.514SHA bảo vệ: chỉ hooks.json đổi có chủ đích, không mất file.

Xem [báo cáo nghiệm thu AGY chương5](docs/reports/AGY_CHAPTER5_ACCEPTANCE_REPORT.md)
và evidence logs/agy-chapter5-20261109T105339Z/. Không build/commit/push.

## Điều tra AGY guard: 59/109 trang và attempt e0b09af0, 09/11/2026

Chỉ đọc source/Git/metadata/config structure; không sửa source/config, chạy
test/GUI/AGY/API hoặc resume. Guard có từ Stage3B commit1a47b15; AST predicate
không đổi qua HEAD và working tree Stage3J. Attempt e0b09af0… ghi APP_PREFLIGHT,
AUTOMATIC_EXTENSIONS, process_started=false, NOT_ATTEMPTED; outcome paused_provider.
Journal hiện tại e95578e9… có109pending; journal cũ bc961120… vẫn59done/50pending/
44region receipts, TIMEOUT ở lần gọi dịch thứ2. Không phải cùng giai đoạn lỗi.

Tài liệu AGY hiện hành xác nhận hooks root là map tên hook, enabled mặc định
true. Cấu hình hiện tại thiếu enabled nên không có bằng chứng disabled-only;
thiếu wrapper hooks không phải sai schema. Guard chưa hiểu trạng thái tắt
tường minh nhưng chưa chứng minh chặn nhầm file hiện tại. File hooks có thời
điểm tạo/sửa06:53Z sau TIMEOUT05:01Z; thiếu snapshot lúc constructor cũ chạy
nên chưa chứng minh đầy đủ lịch sử thay đổi hoặc người ghi. Docs không pin
CLI1.5.3; cần xác minh effective configuration riêng trước hotfix schema.

Xem [điều tra lịch sử guard và attempt e0b09af0](docs/reports/AGY_GUARD_HISTORY_AND_ATTEMPT_E0B09AF0_FORENSIC.md).
Giữ toàn bộ thay đổi Stage3G/H/I/J và dữ liệu cũ; không thực hiện phương án sửa
được đề xuất. Không tuyên bố root cause backend TIMEOUT/quota đã xác định.

## Stage3J — AGY preflight, dịch mới và error-only evidence, 09/11/2026

**STAGE_3J_IMPLEMENTED_NOT_TESTED**. Không chạy test/GUI/OCR/MT/AGY/API/BAT/
build. Chỉ triển khai, rà AST/diff và hash dữ liệu bảo vệ. Không sửa cấu hình
hooks/MCP hoặc predicate guard, không retry/fallback/provider switch tự động.

AGY factory chuyển lỗi khởi tạo đã xác định sang ProviderSuspended; pipeline
dùng nhánh pause hiện có tại pending đầu tiên, không tạo hàng loạt Origin.
Whole kiểm tra guard local sau consent, trước chốt ngân sách của lượt mới,
rồi vẫn kiểm tra lại trong constructor. Không reset cờ workspace cũ.

Menu Thêm của nguồn chương có **Dịch lại toàn bộ chương (AGY)…**, yêu cầu
xác nhận và một chương được chọn. Batch dùng workspace/cache ảnh/staging riêng;
job/page/context ID mới làm cache dịch AGY khác, OCR hợp lệ có thể reuse theo
hash. DB chung chỉ thêm record lượt mới theo cơ chế cũ; không ghép journal,
khôi phục59trang hoặc sửa pointer của job109Origin. Whole dùng nút tạo lượt
mới có xác nhận, DB/output riêng và consent gửi AGY sau OCR như cũ.

Thêm capture lỗi tự động: metadata an toàn và stdout/stderr thực nhận khi
lỗi, lưu **mã hóa DPAPI CurrentUser** dưới logs/diagnostics/agy_errors/<attempt>/,
DACL owner/SYSTEM. Không có raw plaintext/temp, không upload; không bảo vệ
được thì metadata-only. Timeout giữ partial bytes với read1 và giới hạn cũ;
không đổi90s/600s. Success không tạo error bundle; receipt vận hành giữ nguyên.
Windows DACL/DPAPI và mọi hành vi GUI/runtime đều chưa được chạy nghiệm thu.
Kiểm tra cuối:30.921file bảo vệ không đổi; settings.json thay đổi đồng thời,
người dùng xác nhận đóng app đúng khung giờ, phù hợp closeEvent tự lưu. Giữ
config mới, không hoàn nguyên; chi tiết trong báo cáo, không ghi toàn bộ hash
giữ nguyên. Cache/DB/journal/output/model/EXE/hooks/MCP không đổi.

Xem [báo cáo Stage3J](docs/reports/STAGE3J_AGY_PREFLIGHT_AND_FRESH_RERUN.md), hướng dẫn
người dùng và troubleshooting. Giữ nguyên lịch sử/tất cả thay đổi Stage3G/H/I
chưa commit; không Stage3K, không commit/push/tag hoặc build EXE.

## Stage3I — forensic AGY extension block / toàn Origin, 09/11/2026

**STAGE_3I_FORENSIC_COMPLETE**. Chỉ điều tra local read-only và cập nhật tài
liệu; không sửa source, cấu hình AGY, cache/journal/DB/output hoặc thử lại.
Guard hiện tại chặn ở `%USERPROFILE%/.gemini/config/hooks.json`: JSON hợp lệ,
1084byte, thiếu key hooks cấp đầu nên guard xét toàn object không rỗng. Cấu
trúc chứa5trường command trong khai báo sự kiện, gồm Stop/PreToolUse/PostToolUse;
không chứng minh các lệnh đã chạy. MCP file hiện rỗng, không phải lỗi parse/size.
Giữ BLOCKED, không thêm key rỗng/đổi file để vượt guard.

Whole workspace `stage3g-20261109T072406Z-9cf0024a`:109trang/93vùng/536ký tự,
AGY_AUTOMATIC_EXTENSIONS, không subprocess dịch/response/render. Cờ
agy_attempt_used=true đã chốt trước constructor theo Stage3G; không reset cờ.
Batch toàn Origin là job **9646fde0…**, journal **bef9d2d9…**, không phải job
timeout cũ **e8ddd939…** / journal **bc961120…**. 109 diagnostic cùng lỗi
OnlineProviderError local được preflight lưu rồi nhánh fallback áp dụng cho
từng ảnh, không phải109lần gọi AGY. 109output mới khớp byte/hash nguồn.

Job cũ giữ59done/50pending,44region receipts và44target cache khớp hash;
59pipeline/published output cũ còn nguyên. Manifest dùng chung hiện trỏ sang
journal mới109fallback, nên không hướng dẫn resume mù để dùng lại59trang cũ.
Không phải numeric/cache/recipe mismatch; recipe và options cũ/mới khớp.
Tái dựng job ID khớp khi service identity đổi từ hợp lệ sang unavailable do
constructor lỗi. Cần xử lý cấu hình ngoài app an toàn; thay đổi chính sách
pause preflight thay fallback là đề xuất riêng, chưa triển khai/kiểm thử.

Xem [báo cáo Stage3I](docs/reports/STAGE3I_AGY_BLOCK_AND_ORIGIN_FORENSIC.md) để đọc
bằng chứng, bảo toàn và hướng dẫn thủ công. Không chạy test/GUI/AGY/API/build,
không commit. Giữ nguyên source Stage3G/3H chưa commit và các kết luận lịch sử.

## Stage3H — Whole AGY từ provider chính và timeout forensic, 09/11/2026

**STAGE_3H_IMPLEMENTED_NOT_TESTED**. Thêm lựa chọn **AI Gemini AGY — Toàn
chương (1 lần)**, identity UI riêng; AGY cũ hiển thị **Batch** nhưng giữ identity.
Từ chương online/ảnh đơn/thư mục đang chọn → Chuẩn bị toàn chương → đọc chữ
trong worker → thống kê → xác nhận riêng trước một invocation AGY. Một chương
mỗi lượt; không cần chọn lại provider/thư mục. Menu cũ chuyển vào Công cụ.

Đọc cache chương đã stage đầy đủ và khớp hash, không sửa cache/journal Batch.
Nếu chưa có cache, chỉ đường chạy GUI do người dùng bấm mới dùng adapter/gate
cũ để tải vào cache nhánh mới. Cache không hoàn chỉnh/khác hash thì chặn.
Output/SQLite/receipt Whole riêng trong `output/stage3g-*`; không nhập output
Whole vào manifest hoặc tổng kết Batch. Mở lại cùng chương tìm lượt Whole đã
lưu nhưng không tự xử lý/gửi AGY. Không đưa Whole vào Auto Fallback.

Forensic read-only khớp diagnostic `05:01:21.057963Z`: chapter276880, Batch,
model gemini-3.8-flash-medium, subprocess timeout90s, request_number2; batch ID
tái dựng khớp, 24 trang có chữ (60–102), 39 vùng/226 ký tự. 109 nguồn, 59
pipeline/published output và receipt khớp hash; 50 pending60–109, OCR tới103.
Không có bằng chứng quota hoặc lý do sâu hơn; không tăng timeout hoặc resume.

Không chạy test/GUI/AGY/API/build; chỉ AST/diff và đọc/hash dữ liệu. Git đang có
thay đổi Stage3G chưa commit, giữ nguyên và tách delta Stage3H trong evidence.
Xem [báo cáo Stage3H](docs/reports/STAGE3H_MAIN_UI_AND_TIMEOUT_FORENSIC.md) để đọc phạm
vi bảo toàn, giới hạn và hướng dẫn tự nghiệm thu. Các PASS bên dưới là lịch sử.

## Stage3G — whole AGY một lần và batch24, 09/11/2026

**STAGE_3G_IMPLEMENTED_NOT_TESTED** theo yêu cầu người dùng tự nghiệm thu.
Whole dialog có Argos/AGY, OCR/manifest trước → thống kê → hộp xác nhận riêng
gắn hash → tối đa1generation CLI/workspace. Không chia batch hoặc dùng chờ5–10s.
Tái sử dụng command/runner/parser AGY; whole không --help/--version, không
retry/fallback, không gọi AGY khi mở/chọn/OCR/nạp journal/resume. Response lưu
riêng và guard/render Stage3F; budget đã chốt không reset khi mở lại.

Batch AGY tối đa24trang/60vùng/3.000ký tự; chờ hủy được5–10giây trước lần dịch
thật tiếp theo sau validation, kể cả cache hit xen giữa. Không chờ lần đầu/
cuối/cache-only; không tăng concurrency. API giữ planner16, Argos không pacing.
Không đổi numeric/glossary, BATCH_VERSION/provider cache keys hoặc schema
ResumeStore; grouping mới đã vào context hash. Tương thích chưa chạy nghiệm thu.

Chỉ AST/diff tĩnh; **không chạy test/GUI/AGY/API/BAT/build**, không request dịch
mạng, không sửa dữ liệu/cache/DB/journal/output production hoặc artifact Stage3F.
Whole stdin16MB/argv30kUTF16/output1MB là giới hạn an toàn, không khẳng định
CLI/model chấp nhận mọi chương lớn. Timeout whole600s, cấu hình10–1800.
Git baseline main/a0ea3bb sạch; không stage/commit/push. Xem
[STAGE3G_AGY_WHOLE_CHAPTER_IMPLEMENTATION.md](docs/reports/STAGE3G_AGY_WHOLE_CHAPTER_IMPLEMENTATION.md).
497PASS/10SKIPPED bên dưới là lịch sử Stage3F, không phải test Stage3G.

## Stage3F — Whole Chapter Translation offline/mock, 09/11/2026

**STAGE_3F_COMPLETED_WITH_WARNINGS**. Thêm coordinator và cửa sổ QA riêng qua
menu Whole Chapter Translation (thử nghiệm). OCR tuần tự một worker → manifest
toàn chương có ID/hash/schema → Argos từng vùng hoặc response mock toàn chương
→ numeric/glossary guard cũ → lưu accepted durable → render/receipt tuần tự.
Không giữ bitmap cả chương trong RAM. Resume OCR/MT/render qua restart, không
tự dịch tiếp nếu chưa cho phép; nguồn/manifest/accepted/receipt đổi thì chặn.
Kiểm tra lại artifact sát publish, không render target bị guard từ chối.

43test mới; full pytest và unittest cuối mỗi bộ **497PASS/10SKIPPED/0FAIL**
(507ca). Qt/QThread offscreen responsive, batch/provider/cache/resume/native
guard regression PASS. QA mock120trang/240vùng →120output hợp lệ; OCR Paddle +
Argos thật3ảnh tổng hợp/6vùng →3output hợp lệ. Không dùng chương production,
không live AGY/API/MyMemory/Groq/DeepSeek, không request dịch mạng/chi phí,
không tải ảnh/model, cài dependency hoặc build EXE. Argos không phải một
request AI toàn chương và chưa cải thiện context/ngữ nghĩa toàn chương.

**24.067/24.067file có sẵn giữ SHA256**, gồm4EXE, model/config/BAT/spec, ảnh/
output/cache/DB/journal/receipt. Lượt regression đầu tạo60PNG fixture mới dưới
staging chung online_comics_work; không ghi đè file cũ nhưng chưa cô lập vị trí
artifact hoàn toàn. Giữ nguyên chúng, có danh sách/hash riêng. Đã tách hằng
staging mặc định trong sources/service (giá trị app giữ nguyên), harness chuyển
staging sang QA rồi chạy lại hai runner. Kiểm tra cuối không có file thêm khác
trong các vùng production đã kiểm kê;60artifact cũ cũng giữ nguyên hash.

Không thay Options/batch recipe/journal schema, TranslationService/numeric
literal-numbers-v2-signed hoặc provider/default cũ. Whole mode hiện chỉ local
Argos/mock, chưa nối AGY thật. Git main/HEAD9e20d09, giữ thay đổi Stage3D.3 có
sẵn, không stage/commit/push. Báo cáo:
[STAGE3F_WHOLE_CHAPTER_OFFLINE_REPORT.md](docs/reports/STAGE3F_WHOLE_CHAPTER_OFFLINE_REPORT.md).
Evidence logs/stage3f-20261109T024010Z, preservation-acceptance.json và hai
runner acceptance. Người dùng tự review trong Fork; không chuyển stage khác.

## Gemini HTTP403 forensic — 08/11/2026

**HTTP_403_CONFIRMED** cho GUI lúc14:39:36UTC: diagnostic job
e26eec3c…/chapter276880/page1 có RESPONSE_RECEIVED, HTTP403,
PERMISSION_DENIED, attempt ID riêng. Đây là response mới, không phải hai thông
báo SAVED_ERROR. Nguyên nhân quyền cụ thể vẫn **ACCESS_DENIED_ROOT_CAUSE_UNPROVEN**:
message/details/ErrorInfo.metadata không được lưu. Không kết luận phải bật
billing, đổi key hoặc model; hướng kiểm tra Console chỉ đọc nằm trong
[báo cáo forensic](docs/reports/STAGE3D3_HTTP403_FORENSIC_REPORT.md).

60 test local/mock PASS, 0FAIL/0SKIP; không chạy lại full regression vì không
đổi source. 2.500/2.500 file bảo vệ giữ nguyên SHA256, gồm bốn EXE. Lượt này
không API/live provider, resume, tải ảnh/model hoặc build. Giữ nguyên lịch sử
smoke Codex KEY_MISSING/0request bên dưới; sự kiện GUI không phải smoke đó.
Git main/9e20d09; chỉ bổ sung tài liệu, không stage/commit/push.

## Resume Stage3D.3 — 08/11/2026,13:50UTC

Vẫn **STAGE_3D3_BLOCKED_KEY_MISSING**: KEY_PRESENT=false trong QA process hiện
tại, Free=true/model2.5Flash không đổi. Lệnh nạp biến User trước đó chỉ kiểm tra
presence=true trong shell con của lệnh ấy, chưa gửi HTTP trước gián đoạn; không
truyền biến ngược về parent. Resume mới không tìm registry/.env/file/process khác.
Ngân sách vẫn0/1, không có retry hoặc HTTP response.4local/mock checks PASS;
không nhận là live smoke. Baseline Git vẫnmain/9e20d09 với3tài liệu đang thay đổi
từ lần trước; giữ nguyên công việc đó. Snapshot2.498file để đối chiếu, không sửa
source, DB/journal/output/model hoặc EXE. Xem mục Resume trong báo cáo Stage3D.3.

## Stage3D.3 — live smoke bị chặn trước HTTP, 08/11/2026

**STAGE_3D3_BLOCKED**, reason **STAGE_3D3_BLOCKED_KEY_MISSING**. Người dùng cho
phép tối đa1generateContent2.5Flash với3câu tổng hợp, nhưng QA process hiện không
có GEMINI_API_KEY. Config Free=true/model đúng; không tìm key trong file hoặc
kho bí mật, không đổi key/billing/model.0request/0retry; ngân sách1lượt chưa dùng.

Baseline main/HEAD9e20d09, repo sạch.4test local/mock preflight PASS/0FAIL/0SKIP;
không gọi đó là live smoke. HTTP/schema/ID/numeric/translation/Google403 đều
NOT_TESTED. Full pytest/unittest không chạy lại vì không sửa production source;
454/10 mỗi runner ở Stage3D.2 vẫn là baseline lịch sử. Không tạo harness/live
job/resume/download/AGY/MyMemory/build hoặc cài dependency.

Snapshot2.498/2.498file production/resource giữ nguyên SHA256; chỉ thêm báo cáo và
troubleshooting. Cần khởi chạy Codex từ môi trường đã có biến key rồi tiếp tục
preflight trước khi dùng lượt request còn nguyên; không dán key vào hội thoại.
Xem docs/STAGE3D3_GEMINI_API_LIVE_SMOKE_REPORT.md và logs/stage3d3-20261108T125549Z.

## Stage3D.2 — access diagnostics và luồng chương, 08/11/2026

**STAGE_3D2_WITH_WARNINGS**. Baseline main/HEAD2226723, repo sạch. Lỗi mới
ACCESS_DENIED lúc18:50:21/job e26eec3c…/chapter276880; config và journal mới đều
Free=true. Source chỉ mapping403 sau HTTP, nhưng log lịch sử thiếu status/
attempt/response/reason độc lập. Có suy luận nhánh403, chưa chứng minh request
tới Google hoặc nguyên nhân quyền cụ thể; không gán HTTP_403_CONFIRMED cho
lượt lịch sử. Không tự thay key/model/billing hoặc kết luận quota.

Thêm observer Gemini metadata với NOT_ATTEMPTED/ATTEMPT_STARTED/RESPONSE_RECEIVED/
UNKNOWN, UUID attempt/batch/job/pending/status/reason allowlist, hai lớp lọc log.
Không key/header/body/prompt/OCR/target; không sửa log cũ. Banner gọn có Chi tiết,
phân biệt HTTP403 có evidence, lỗi chưa rõ, lỗi đã lưu, source denied và AGYguard.
Không nới guard/auto retry/switch, cache identity và HTTP mapping giữ nguyên.

URL→chọn chương→Phân tích chương đã chọn trực tiếp trên bảng→Tải và dịch.
Không cần mở cache/advanced để phân tích; giữ giới hạn worker1–10, selection/
order/access gate. Thư mục/cache phía dưới, nút dịch dưới bảng, banner mặc định
69logicalpx trong9case Qt100/125/150%. Resume descriptor được kiểm tra trước
enable; validation receipt/hash vẫn ở worker như trước. Không đổi ResumeStore.

27test mới; pytest/unittest mỗi bộ454PASS/10SKIPPED/0FAIL (464ca). Qt Windows
offscreen9layout và OCR/Argos/E2E thật PASS, chưa nghiệm thu nativeWindowsmonitor
hoặc Gemini API thật.2.444/2.444file bảo vệ giữ hash,4EXE/config/model/DB/journal/
output cũ nguyên vẹn. Không API/AGY/MyMemory/source live, không resumeproduction,
build hoặc cài dependency. Xem docs/STAGE3D2_ACCESS_DIAGNOSTICS_CHAPTER_UI_REPORT.md,
evidence logs/stage3d2-20261108T120529Z. Người dùng review/commit trong Fork.

## Stage3D.1 — API preflight và compact GUI, 08/11/2026

**STAGE_3D1_WITH_WARNINGS**. HEAD baseline mới7ee5962/main, repo sạch khi bắt
đầu. Đã xác minh jobe26eec3c…/chapter276880 dừng vì flag Free=false trong config/
journals, không phải quota/model/key đã bị API từ chối. Nhánh gây lỗi ở trước
HTTP. Journal109pending/0done,35ocr_ready; không suy mọi lượt lịch sử đều0request.

Thêm local preflight API_KEY_MISSING/FREE_TIER_UNCONFIRMED/READY_UNVERIFIED trước
Start/begin/restore worker. Có key/đủ cấu hình không chứng minh quyền model hoặc
billing. Cảnh báo có hướng dẫn/nút mở đúng Cài đặt, log metadata được lọc, × không
resume. Guard AGY Unexpected tool use không bị gán thành quota/invocation đã xác
minh. Không nới guard/bật billing/auto retry/switch. Preflight diagnostic không OCR.

Thanh OCR/mode/model/Cài đặt gọn, provider phụ/consent ở Settings; URL/output/cache
thu gọn, bảng4cột mặc định và dữ liệu kỹ thuật ở tooltip/nâng cao, thao tác phụ
ở Thêm. Giữ lựa chọn/order và Offline default mới, không đổi mode đã lưu. Restore
GUI giữ provider/xác nhận hiện tại thay vì Options cũ ghi đè; ResumeStore/journal/
recipe/cache/numeric/glossary/multipage/AGY/Argos/MyMemory giữ nguyên semantics.

26test mới; pytest/unittest cuối mỗi bộ427PASS/10SKIPPED/0FAIL (437ca). Qt Windows
offscreen/OCR Trung/Argos/E2E thật PASS.9layout cases3độ phân giải ×100/125/150%
với QtDPR thật PASS; chưa nghiệm thu monitor/Windows scaling thủ công hoặc Gemini
API thật.2.310/2.310file bảo vệ giữ SHA256, gồm job276880/các job cũ/model/config/
DB/journal/output/4EXE. Không resume/download/dependency/build hoặc API/AGY live.
Xem docs/STAGE3D1_API_PREFLIGHT_COMPACT_UI_REPORT.md và logs/stage3d1-20261108T103529Z.

## Stage3D — Gemini API REST, 08/11/2026

**STAGE_3D_IMPLEMENTED_QA_PENDING**. Thêm phương thức AI Gemini API, độc lập AGY,
dùng REST chính thức qua requests sẵn có, GEMINI_API_KEY header-only, không cài
SDK. Model allowlist gemini-2.5-flash; chưa kiểm tra quyền model/key/project thật.
Google vẫn có Free tier nhưng hạn chế truy cập2.5 theo dự án. Cài đặt yêu cầu
người dùng đã kiểm tra project Free/không billing; app không tự xác minh billing,
không tự chuyển model/paid tier. Offline vẫn default, Argos/MyMemory/AGY giữ nguyên.

Reuse planner3.000ký tự/60vùng/16trang và context8vùng/1.600ký tự, exact JSON ID,
guard literal-numbers-v2-signed/glossary cũ, cache API riêng, OCR/receipt/resume
cũ. Quota/auth/network/protocol lỗi pause, không auto retry/provider switch.
UI hiển thị key presence/model/token counters nếu có; không bịa quota còn lại.

33test mới. Pytest và unittest cuối mỗi bộ401PASS/10SKIPPED/0FAIL (411ca), Qt
Windows offscreen và E2E OCR/Argos thật PASS. Một lượt pytest trung gian có1lỗi
StopIteration ở test downloader mock cũ; giữ evidence, không sửa/xóa test;
focused và full chạy tuần tự lại PASS. Không coi đó là lỗi live website/API.

1.058/1.058file bảo vệ giữ hash. Baseline276337 đã được người dùng tiếp tục từ
trước:113output/112normal+fallback106, không rollback về56/57. Chương274872 giữ
120output/119normal+fallback111. Normal không đồng nghĩa mọi trang đều đã dịch chữ.
Không resume/download/build/cài dependency; không gọi Gemini/AGY/MyMemory thật.
Giữ13file thay đổi Stage3C.1 có sẵn, không tự stage/commit/push. Xem
docs/STAGE3D_GEMINI_API_REPORT.md và logs/stage3d-20261108T100403Z.

## Stage3C.1 — safe AGY protocol diagnostics, 08/11/2026

**STAGE_3C1_DIAGNOSTICS_WITH_WARNINGS**. Thêm observer/classification/path/type/
redacted fingerprint, transport counters và batch metadata vào lỗi AGY. Guard
predicate/verdict, prompt/CLI settings, budget, cache identity, numeric/glossary,
packing/context và journal schema giữ nguyên. Metadata vẫn reject như trước;
chưa chứng minh false positive của lỗi lịch sử276337. Không live AGY/MyMemory.

19test mới +20manual fixture cases; pytest/unittest mỗi bộ368PASS/10SKIPPED/
0FAIL (378ca).1058/1058file bảo vệ giữ hash. Người dùng đã tự tiếp tục job trước
stage này: baseline thật113output/112pipeline-normal+fallback106,needs_retry106;
không rollback về56output/57pending và không retry. Không build/dependency mới.
Xem docs/STAGE3C1_AGY_TOOL_USE_DIAGNOSTICS_REPORT.md và
docs/STAGE3C1_WORK_PROGRESS.md; metadata chỉ chuẩn bị cho lỗi tương lai, không
tự sửa/parser-relax hoặc tái hiện jobproduction.

## Điều tra pause Stage3C — 08/11/2026 (không hotfix)

Job09fdd522…/chapter276337 tạm dừng tại57 vì diagnostic ghi
INVALID_RESPONSE / Unexpected tool use, không phải content permission UNKNOWN
hay quota.113ảnh cache/56output/receipt hợp lệ,57pending; chưa biết tool event
thực hay metadata false positive vì protocol không được persist. Chỉ điều tra
read-only và viết docs; không Resume/AGY/HTTP/test/build/sửa source. Xem
`docs/STAGE3C_PAUSE_ROOT_CAUSE_INVESTIGATION.md`; hotfix diagnostic/UI chờ duyệt.

## Mới nhất — Stage3C multi-page AGY và persistent resume, 08/11/2026

**STAGE_3C_COMPLETED_WITH_WARNINGS**. Đã thêm planner OCR nhiều trang dùng engine/
cache/renderer cũ, batch ID job/chapter/page/region/reading order; mặc định3.000
ký tự/60vùng, tối đa16trang có chữ,6.000ký tự/vùng,12.000ký tự cứng,128KB input/
1MB stdout. Trang còn vừa được giữ nguyên; oversized page chỉ chia tại vùng.
Context tùy chọn tối đa8vùng đã validated/1.600ký tự JSON; cache có version/context.
Numeric guard literal-numbers-v2-signed không đổi, không dùng date handler QA.

Journal JSON version1 cạnh DB không migration SQLite, lưu OCR/region receipt và
publication intent. Resume xác minh source/output/hash/recipe, giữ receipt cũ,
chỉ dịch phần pending; hỗ trợ đổi AGY→Argos/MyMemory, restart và crash lúc publish.
UI không tự gửi online khi mở. Source resume ưu tiên cache; chương chưa tải được
kiểm tra access/policy lại, chỉ trong lệnh tiếp tục chủ động. Không nới downloader.

Người dùng duyệt đúng1liveQA:3trang tổng hợp/3vùng OCR thật/17ký tự,1AGY CLI,
3ảnh export/0fallback/0retry. Không có request bổ sung.60vùng/3.000ký tự và carryover
nhiều batch mới được test local/mock; chưa nghiệm thu cả chương/độ chính xác nghĩa.
Pytest349PASS/10SKIPPED/0FAIL; unittest349PASS/10SKIPPED/0FAIL (359ca), thêm31test.
Windows GUI restart/source batch mock PASS; Windows ảnhđơn/folder/OCR+Argos thật
PASS;595/595file bảo vệ giữ hash,120output/119normal+fallback111 nguyên vẹn.
Không build/cài/tải model/ảnh hoặc chạy jobproduction. Journals áp dụng từ lượt
chạy mới, không tự migration job lịch sử. Xem
`docs/STAGE3C_MULTIPAGE_BATCH_RESUME_REPORT.md`, logs/stage3c-20261108T052551Z.

## Mới nhất — điều tra IMAGE_LIST_READY, 08/11/2026

**DIAGNOSIS_COMPLETE / LIVE_CASE_NOT_VERIFIED**. Chương 第8话 驯马 là277859,
thứ tự10 trong topic DOM đã lưu; snapshot có PUBLIC/free/not-locked/not-VIP.
Chưa tìm thấy reader response/log của lượt107 URL, nên không khẳng định quyền
hiện tại hoặc HTTP/JavaScript PASS. Không gửi request website/ảnh/provider.

Source chứng minh IMAGE_LIST_READY chỉ hoàn tất discovery, không gọi process;
cần giữ chương chọn rồi bấm Tải và dịch khi decision.allowed. Câu "quyền nội
dung vẫn UNKNOWN" thuộc ALLOWED_BY_USER_POLICY, không phải gate DOWNLOAD_UNKNOWN.
Nhánh images_ready giữ nguyên từ Stage2, adapter/transport/policy không đổi bởi
Stage3A/3B. Chưa chứng minh bug điều kiện/worker nên **không sửa production
source, không thêm auto-download hoặc nới access/policy**.

Thêm9 test local/mock: discovery không tải, phân biệt UNKNOWN, VIP/verified_only,
3phương thức, QThread→download bitmap/cache/progress, lỗi worker và controls.
Pytest318PASS/10SKIPPED/0FAIL; unittest318PASS/10SKIPPED/0FAIL (328ca).
Xem `docs/IMAGE_LIST_DOWNLOAD_FLOW_REPORT.md` và
`logs/hotfix-image-list-20261108T045247Z`. Không build/commit hoặc chạy jobproduction.

## Mới nhất — Stage3B AGY, 08/11/2026

**STAGE_3B_COMPLETED_WITH_WARNINGS**. AGY1.5.3 tìm thấy trong
LocalAppData/agy/bin dù PATH tiến trình cũ thiếu; version/help/models thật PASS,
không cần restart/cài/đăng nhập lại. Official headless/stdin JSON/schema/settings
session-only có sẵn. Đã thêm provider/UI3phương thức, pinGemini3.8FlashMedium,
denytools/không thêmcredits/APIkey, cache riêng, batchID/numeric guard cũ và
timeout/cancel/quota/protocol stop. FieldAGY không đổi recipeOffline cũ.

Người dùng duyệt1batch3mẫu development17ký tự quaOCR thật trênfixture tổng hợp;
CLI attempt1 bị INVALID_RESPONSE,0target chấp nhận,0ảnh dịch,1QA fallback.
Người dùng duyệt thêm1lượt cùng3mẫu: terminalSUCCESS,3target/numericPASS,ảnhPNG
1600x1000export thật/0fallback. Không córawprotocol lần1 nên không khẳng định
rootcause hoặc sửa dứt điểm; metadata an toàn đã thêm, không nới parser/guard.
Tổng2attempts/17ký tựOCR mỗi lượt/0auto retry, không request3. GUI Windows còn
render1ảnh từ cache live có lineage,0generation mới. Không đổi AGY globalconfig.

Full pytest/unittest mỗi runner309PASS/10SKIPPED/0FAIL. GUI Windows3phương thức+
notice× PASS; ảnhđơn/thưmục/OCR+ArgosOffline thật PASS. Data595file giữhash,
chương274872 vẫn120output/119normal+fallback111/needs_retry=[111],4EXE nguyên.
Live E2E làfixture tổng hợp,không nghiệmthu truyệnthực hoặc benchmark ngữ nghĩa.
Không tải/cài/bậtAPI riêng/build hoặcStage3C. Xem
`docs/STAGE3B_AGY_TRANSLATION_REPORT.md` và evidence logs/stage3b-agy-20261108T023844Z.

## Mới nhất — Stage3A Online Free, 08/11/2026

**STAGE_3A_COMPLETED_WITH_WARNINGS**. MyMemory API chính thức,ẩn danh5.000ký tự/ngày,
không key/billing. Người dùng duyệt QA6 mẫu development/1.000ký tự/tối đa8request;
thực tế6request/37ký tự/0retry,5numeric pass/1date reject; không đo accuracy hoặc
nới guard. Tách identity cacheOnline mới, giữ Argos/default/signed guard/nguồn111.
GUI chọn Online Free chung3tab, privacy note, notice ×, quota/rate/auth pause an toàn,
không tự đổi provider. Tiếp tục có thể đổi phương thức cho phần pending với recipe
mới, giữ receipt/output cũ; chapter resume chỉ chương đang dở từ cache. Khôi phục
pending UI đổi provider sau restart chưa triển khai, không chạy cảfolder dưới
provider mới để giả resume. Xem giới hạn trong báo cáo Stage3A.

Pytest281PASS/10SKIPPED/0FAIL và unittest281PASS/10SKIPPED/0FAIL. Windows3tab+
Offline E2E thật PASS; GUIquota realOCR/mockHTTP→realArgos resume PASS,279heartbeat.
Không gọi GUIquota mock là liveAPI E2E ảnh. 595file runtime/resource bảo vệ giữhash,
120output/119normal+fallback111, needs_retry=[111],models/config/DB/4EXE nguyênvẹn.
Không tải model/ảnh, cài dependency/buildEXE/Stage3B. Hướng dẫn/test/evidence và
Git & Fork Handoff: `docs/STAGE3A_ONLINE_FREE_TRANSLATION_REPORT.md`.

## Bổ sung quy trình Git/Fork — 08/11/2026

Áp dụng yêu cầu từ Stage 3A trở đi: baseline Git trước sửa, kiểm tra ignore/diff/
file review sau Stage; Codex không stage/commit/push/tag hoặc quản lý lịch sử.
Đã cập nhật AGENTS.md và .gitignore; xem `docs/GIT_FORK_WORKFLOW.md` cho bàn giao,
phân loại file, evidence và cách tự commit trong Fork. Chỉ thay quy trình/tài liệu,
không triển khai Stage 3A/provider mới hoặc Stage 4/5. Repository main có thay đổi
nhiều Stage chưa commit; giữ nguyên và yêu cầu review theo file/hunk.

## Mới nhất — Stage3 đánh giá chất lượng, 08/11/2026 (+07)

**STAGE_3_RESEARCH_ONLY**, không promotion hoặc phục hồi111. Từ183 vùng OCR thật
của chương274872 +ImgTest, chọn150 mẫu source-only sau khử trùng,99development/
51holdout theo family gần trùng.146 cần MT,4 preserve control. **0 independent
human references**;1 kỳ vọng ngày từ task ghi riêng, không tính accuracy/BLEU/COMET.

Argos baseline thật hai chặng giữ decode0.2:145/146 qua literal numeric guard,
1 reject ngày111; Name2 tái hiện tại en→vi.158 historical cache occurrences
khớp output mới, không phải bằng chứng dịch đúng. Lỗi còn ở zh→en (tên riêng,
Rule13/birthday) và OCR/clipping/hoa văn cần rà soát; không quy toàn bộ cho pivot.

Thử4 ứng viên QA riêng, freeze trước holdout: NFC0 output đổi; split6; LP1.0
đổi61 và bỏ Name2 nhưng **thêm1 lỗi số holdout** (`分镜：墨墨子`→`Lỗi:% 1`), loại
khỏi production. QA typed date tạo đúng `Từ ngày20/5 đến ngày30/5` cho source
có delimiter;128 fixture/192 mutation qua,20 date inference bổ sung không được
gọi là20 lỗi model. Natural date chỉ1 ở dev, holdout0; early-year0001 roundtrip
proof chưa đạt. Handler chưa nối với production guard/cache; không coi QA pass
là production pass, không nới guard hoặc dò lại LP theo holdout.

Đọc nguồn/model card và3 GET metadata HF200 (~19KB), **không gửi OCR**,không
Kuaikan/ảnh/weights. Xác minh OPUS zh-vi312MB Apache2.0,M2M1001.94GB MIT,
NLLB600M2.46GB CC-BY-NC4.0; đều **chưa inference cục bộ**. Chưa Transformers,
không cài/convert/tải. Máy chỉ có Argos2model pivot; không đổi default provider.

**Pytest261 PASS,10 SKIPPED,0 FAIL; unittest261 PASS,10 SKIPPED,0 FAIL**.
Thêm9 test QA. GUI Qt Windows/E2E pipeline cũ thật PASS,149heartbeat,2 vùng OCR/
2 MT ở ảnh đơn; không phải candidate đã vào GUI.688/688 file bảo vệ giữ hash,
DB/cache/manifest/checkpoint/120 output và4EXE nguyên vẹn.119 normal +1fallback,
needs_retry=[111] không đổi. Production fingerprint bằng Stage2, không sửa core/
providers/sources/ui/config, không đổi cache version/recipe hoặc build EXE.

Code mới chỉ `qa/` và `tests/test_stage3_quality.py`; evidence
`logs/stage3-translation-quality-20261107T204426Z/`: dataset-manifest.json,
development/,holdout/,baseline.json,candidate-results.json,benchmark-metrics.json,
human-reference-template.csv,outputs-for-review.csv,model-comparison.md,
promotion-decision.json,regression-results.json,preservation.json,summary.json.
Xem `docs/STAGE3_TRANSLATION_QUALITY_REPORT.md`; docs người dùng/model cập nhật.
Dừng trước Stage4/5. Cần human review và chấp thuận thử model/integration trước
khi nâng production; các lệnh chạy source/EXE hiện tại không đổi.

## Mới nhất — Stage 2 phục hồi hai trang, 08/11/2026 (+07)

**STAGE_2_COMPLETED_WITH_WARNINGS; dừng trước Stage3.** Đúng job
`e82b4eb8abed1050602c5d01b62322bd021684c54cebb1715d62b206fd9feca8`, chương274872.
Qua nút Retry/QThread Qt Windows thật, chỉ xử lý0074/0111 từ cache:
**120/120 output hợp lệ,119 hoàn tất bình thường,1 FALLBACK_ORIGINAL,0 thiếu
output; needs_retry=[111]**. 119 là hoàn tất pipeline, không phải119 ảnh có văn
bản đã dịch. Trang74 không có vùng cần MT sau override; output giống nguyên
byte nguồn, không fallback. Hash118 output và118 checkpoint cũ giữ nguyên.

Override mới `core/ocr_overrides.py`, profile `overrides/ocr_regions.json`:
hash+text+polygon chính xác, evidence/version/enabled; không hardcode filename
trong OCR core, không sửa raw OCR cache. Hash/polygon mismatch giữ fallback và
diagnostic; có thể thu hồi. Job ID không đổi; chỉ fingerprint trang74 thêm
revision override. Cache OCR gốc của mọi job giữ nguyên.

Raw target **mới Stage2** trang111: `20 giờ 30 tháng 5`; zh→en: `20-30 May`,
en→vi sai nghĩa khoảng ngày thành thời gian. Source cache thật có dấu gạch:
`5月20日—5月30日`. **PROVIDER_NUMERIC_ERROR ở kết quả pivot cuối**, guard từ
chối phù hợp; không nới kiểm tra ngày, không sửa số bằng thay chuỗi. Raw target
lịch sử vẫn không có. Trang111 giữ nguồn nguyên byte tại `original/0111.jpg`.

Test C2 phát hiện riêng guard cũ bỏ qua dấu đầu số. Siết thành
`literal-numbers-v2-signed`; có3 test đỏ trước sửa, sau sửa PASS. Cache có dấu
dùng namespace v4, không tin legacy signed cache; unsigned cache v3 giữ nguyên.
Giữ pipeline identity cũ để resume;118 output cũ không được gọi là đã revalidate
v2. Không đổi model, provider, tokenizer/beam/Online hoặc native import guard.

**Pytest252 PASS,10 SKIPPED,0 FAIL; unittest252 PASS,10 SKIPPED,0 FAIL**.
Thêm21 test. Qt Windows recovery GUI/review dialog PASS, heartbeat71; E2E
fixture tổng hợp OCR/MT/CV/Pillow thật PASS, không mock. Phục hồi dùng OCR cache
thật, không inference OCR lại. **0 network attempts/0 download/0 build**.

Evidence `logs/stage2-recovery-20261107T200532Z/`: preflight.json,
snapshot/, before-commit/, after-commit/, probe-results.json, recovery-result.json,
pytest-final.xml, unittest-final.json, synthetic-e2e-result.json, preservation.json.
Chỉ job row mục tiêu,2 item checkpoint và2 page manifest được cập nhật; thêm
3 cache row output-hash/metadata. Mọi cache row có sẵn,118 page entry, checkpoint
thành công và job khác giữ nguyên. Model/config/BAT/spec/DOM/4 EXE giữ hash.

Chạy run_source.bat; EXE cũ chưa có Stage2. Xem
`docs/STAGE2_NUMERIC_OCR_RECOVERY_REPORT.md`; USER_GUIDE, TROUBLESHOOTING,
README và adapter guide đã cập nhật. Trang111 vẫn cần sửa chất lượng dịch ở
stage sau; chưa Stage3/4/5, chưa portable/new model/benchmark chất lượng.

## Mới nhất — Stage 1 diagnostic/fallback/retry, 08/11/2026 (+07)

**Stage 1 hoàn thành và kiểm thử source; dừng trước Stage 2 theo yêu cầu.**
Ảnh lỗi được thử xuất bản sao nguyên byte đã kiểm tra ở đường dẫn riêng,
không dùng ảnh inpaint dở. `FALLBACK_ORIGINAL` không phải dịch thành công, item
checkpoint `fallback_original`, vẫn needs_retry; ảnh hỏng/không ghi được là
`FAILED_NO_OUTPUT`. Chưa bật xuất dịch một phần. Đủ file còn fallback là
`completed_with_warnings` / GUI COMPLETED_WITH_WARNINGS, đếm riêng dịch hoàn
chỉnh, gốc, thiếu output, bỏ qua và xem lại. Output thành công có hash/checkpoint
hợp lệ luôn giữ nguyên, kể cả config cũ skip_success=false.

Diagnostic giới hạn 4 MB/1.000 record/job, văn bản2.048 ký tự/trường, numeric
tokens có giới hạn; fsync/giữ dòng dở cũ, ẩn URL/credential, tắt ghi nội dung
trong Cài đặt. Raw target chỉ có cho lỗi **mới**. Thêm danh sách Trang cần xem
lại / mở log. Download error trước pipeline dùng transfer job riêng. Retry
URL/ảnh đơn từ ChapterCache xác minh hash, không HTTP/CDN, chỉ gửi trang cần
xem lại vào pipeline, ánh xạ theo đường dẫn giữ đúng trang. Schema SQLite không
đổi; manifest v1 thêm field tương thích. diagnostic_text không tham gia recipe.
Tính lại ID job chương274872 khớp chính xác ID cũ; không chạy job đó.

**Pytest231 PASS,10 SKIPPED,0 FAIL; unittest231 PASS,10 SKIPPED,0 FAIL**.
Thêm24 test; một test cũ đổi kỳ vọng theo hành vi fallback mới. Test lỗi dùng
mock OCR/MT có phân loại riêng. OCR zh / MT en→vi và zh→en→vi thật PASS.
GUI **Qt Windows** và ProcessingManager thật: ảnh đơn/thư mục,2 vùng OCR/MT
trong ảnh đơn, pause/resume, heartbeat155, nguồn/config không đổi,0 request mạng.
Captured DOM/cache/output/native guard còn PASS. Live web/download và EXE mới
NOT_TESTED trong stage này. Không build, không cài dependency/model.

Evidence `logs/stage1-errors-20261107T174933Z/`: pytest-final.xml,
unittest-final.json, existing-job-identity.json, preservation.json. GUI/E2E:
`output/source-tabs-validation/20261107T181015Z-d76439/report.json`.
556 file đã theo dõi: chỉ9 file source/test dự kiến đổi hash, không có thay
đổi dữ liệu bảo vệ; database/checkpoint/manifest chương274872,120 nguồn/cache,
118 output, config/DOM/BAT/model receipt và4 EXE giữ hash.

**Chưa retry hai trang thật 0074/0111, chưa sửa validator/OCR override**, chưa
benchmark chất lượng, chưa làm portable dependency management, chưa build EXE,
chưa sửa .gitignore (Stage5). Các stage sau chờ xác nhận. Dùng run_source.bat.
Xem `docs/STAGE1_ERROR_HANDLING_REPORT.md`, `docs/USER_GUIDE.md`,
`docs/TROUBLESHOOTING.md`; AGENTS và website adapter guide đã cập nhật.

## Mới nhất — DEFAULT_ALLOW_PUBLIC và downloader, 07/11/2026 từ 10:19 UTC

Theo chỉ dẫn chủ ứng dụng, cấu hình mới `config/download_policy.json` mặc định
`default_allow_public`. Quyền nội dung vẫn UNKNOWN; kết quả app là
**ALLOWED_BY_USER_POLICY / USER_POLICY_DEFAULT_ALLOW**, không OFFICIAL_PERMISSION.
Evidence/source/verified/applicability, owner policy, technical access và quyết
định cuối tách riêng. Verified restriction luôn chặn; PUBLIC cần URL manifest
an toàn; locked/VIP/paywall/login/DRM/CAPTCHA/unsafe redirect/401/403/429 dừng.

Downloader Kuaikan mới: TLS/DNS pin/allowlist, redirect validation, tuần tự,
200 ảnh/chương,32MB/ảnh,512MB/chương,2GB cache, deadline/retry hữu hạn, MIME/magic/
Pillow verify+decode, hash/atomic receipt, resume/cancel. Không sửa signature,
cookie/Referer/UA/proxy. Không tự tải khi nhập/phân tích URL; chọn chương và
bấm Tải và dịch mới chạy, worker kiểm tra policy lại. GUI tái dùng progress/
QThread, cache manifest ghi provenance user policy. Không đổi core OCR/MT.

**LIVE_IMAGE_DOWNLOAD_PASS:2 ảnh đầu chương281106,2 GET CDN200,689114 byte,
JPEG1280×1000**, bitmap/cache/hash PASS, không401/403/429. Cache hit và GUI QA
không tải lại ảnh. **KUAIKAN_URL_TO_TRANSLATION_E2E_PASS (2-image sample)**:
2 vùng OCR/2 bản dịch thật,2 output, nguồn không đổi. GUI button/QThread/
LocalComicJob sample PASS, pause/resume và responsive. Chưa thử toàn116 ảnh.

**Pytest/unittest207 PASS,10 SKIPPED,0 FAIL**; thêm27 ca. Captured DOM, local
single/folder/Offline E2E/Windows Qt smoke/cache/output/native guard còn PASS.
2 lỗi diagnostic QA được giữ bằng chứng và kiểm tra độc lập lại; app/core không
sửa để né lỗi QA. Không cài package/model, không đổi .venv/BAT/spec/DOM/settings
hoặc4 EXE. 93 file bảo vệ giữ hash,5 model integrity PASS. Không build EXE.

Evidence `logs/kuaikan-default-allow-20261107T101940Z/`:
`live-sample-audit.json`, `gui-sample.json`, `pytest-final.xml`, `unittest-final/`,
`preservation.json`. Output mẫu dưới `output/kuaikan-user-policy-validation/`.
Chi tiết source/config/giới hạn/test và lịch sử Stage A giữ nguyên tại
`docs/KUAIKAN_IMAGE_DOWNLOAD_VALIDATION.md`; guide cập nhật policy mới.
Chạy `run_source.bat` để dùng source mới; EXE cũ chưa chứa thay đổi. Bước tiếp:
nghiệm thu lựa chọn lớn hơn/chương thực tế, giữ mọi chặn kỹ thuật và evidence
UNKNOWN tách riêng. Không gọi user default allow là website cấp phép.

## Mới nhất — Kuaikan download policy gate, 07/11/2026 từ 09:58 UTC

Giai đoạn A hoàn thành: đọc nguồn chính thức, đối chiếu đúng serviceData và
policyData trong `/webs/agreement`, không dựa riêng search snippet/upload terms.
Chưa có grant đủ phạm vi cho tải tự động CDN/cache/OCR/MT/export qua app ngoài.
**DOWNLOAD_UNKNOWN, case C; Stage B BLOCKED_BY_POLICY** do thiếu bằng chứng,
không phải FAIL kỹ thuật hoặc kết luận mọi cách đọc cá nhân bị cấm.

Live metadata/parser vẫn PASS: topic26/23main, chương281106 PUBLIC/unlocked,
116 URL ảnh manifest có sign/t, đúng tn1.kkmh.com. **0 HEAD/GET ảnh,0 ảnh/0 byte**;
TTL/CDN connectivity/bitmap/cache ảnh web NOT_TESTED. Không triển khai downloader
hoặc Kuaikan E2E, không sửa production/pipeline/native guard, không build EXE.

Thêm `tests/test_kuaikan_download_policy.py`8 ca. **Pytest/unittest180 PASS,
10 SKIPPED,0 FAIL**. Captured DOM/SSR/HTTP fixture, Windows Qt local single/folder,
OCR/MT/cache/output, GUI smoke và LOCAL_OFFLINE_E2E_PASS. Không dùng mocked
permission/HTTP hoặc local E2E thay cho live download. 102 file trước nhiệm vụ
giữ hash,5 model integrity PASS; config/DOM/BAT/spec/4 EXE bảo toàn.

Báo cáo: `docs/KUAIKAN_IMAGE_DOWNLOAD_VALIDATION.md`; evidence
`logs/kuaikan-download-policy-20261107T095823Z/`. Cập nhật guide về gate và phạm
vi giấy phép. Bước tiếp: nguồn/chấp thuận đủ quyền tải và xử lý dự kiến; giữ
metadata/discovery và nhập ảnh đã lưu hợp lệ trong lúc chờ. Không cần DOM mới.

## Mới nhất — Kuaikan LIVE_HTTP_PASS, 07/11/2026 từ 09:33 UTC

Phiên mới có mạng, không network-disabled flag/proxy. Đúng transport
`fetch_public_html` trả **HTTP200 HTML UTF-8 cho cả topic6677 và chapter281106**.
Đã xác minh qua MainWindow tab URL/QThread thật, không mock, không preload DOM:
topic **26 mục / 23 main / 3 phụ**, chương15 ID281106; reader **116 URL ảnh từ
public manifest trong response thật**, chỉ2 URL trong thẻ img SSR. Thứ tự ID
chương và116 URL path khớp captured DOM. GUI responsive, không tự chọn/crawl.

Root cause: initial HTTP HTML chưa có `.title-item` và chỉ render2 img-box,
trong khi Nuxt state công khai có đủ chapter records/manifest. Chỉ sửa
`sources/kuaikan_dom.py` để dùng state được kiểm chứng theo topic/chapter ID,
title/order/domain khi DOM chưa đủ; giữ DOM path cũ và warnings/provenance rõ.
`sources/kuaikan.py` cập nhật mô tả/support status. Transport/GUI/OCR/MT/native
guard/models/dependencies không đổi. Không thêm endpoint/browser automation.

**Pytest/unittest172 PASS,10 SKIPPED,0 FAIL**; thêm10 ca SSR. Captured DOM và14
mocked HTTP cũ vẫn PASS; dedicated live GUI PASS độc lập. Local single/folder,
OCR/Argos thật, cache/output, GUI smoke Windows Qt và E2E Offline PASS.
99 file bảo vệ giữ hash ngoài2 source sửa có chủ đích,5 model integrity PASS;
config, DOM gốc, .venv/BAT/spec và4 EXE cũ bảo toàn. Không tải ảnh hoặc build.

Evidence: `logs/kuaikan-http-20261107T093330Z/gui-live-verified.json`, pytest/
unittest/preservation cùng thư mục. Initial parser FAIL và lỗi script QA đầu
giữ nguyên bằng chứng, giải thích tại `docs/KUAIKAN_CHAPTER_281106_ANALYSIS.md`.
Guide cập nhật live state fallback và registry. Fixture mới là public HTTP state
đã lọc + DOM skeleton viết tay, không gọi là raw HTTP hoặc live test.

**DOWNLOAD_UNKNOWN / downloader NOT IMPLEMENTED**; URL → ảnh → dịch chưa hoàn
thành. Source hiện phân tích URL được; không cần DOM thủ công mỗi chương, không
cần browser automation cho hai mẫu. Bước tiếp: xác minh điều kiện tải trước khi
triển khai downloader; dùng ảnh đã lưu hợp lệ trong lúc chờ. EXE cũ chưa chứa
sửa parser SSR, không build trong nhiệm vụ này. Mục ENVIRONMENT_BLOCKED dưới là
lịch sử phiên cũ.

## Mới nhất — LIVE HTTP runtime Kuaikan, 07/11/2026 09:05 UTC

**ENVIRONMENT_BLOCKED.** Đã gọi transport thật `fetch_public_html` cho đúng hai
URL topic6677 và chapter281106. Phiên Windows/Python `.venv` 3.10.9 x64 đang có
`CODEX_SANDBOX_NETWORK_DISABLED=1` và HTTP/HTTPS/ALL proxy loopback port9;
transport từ chối trước DNS/TCP/HTTP send (đều0). Không nhận response, status/type/
charset/Nuxt/parser trên live response đều chưa xác minh. Không kết luận website
chặn, không bỏ proxy/guard, không sửa parser theo lỗi mạng.

Không sửa production source/GUI/core/providers/native guard/transport; chỉ thêm
`tests/test_kuaikan_http_runtime.py`: **14 ca MOCKED_HTTP_PASS** (11 transport/
adapter và3 GUI/QThread thật với simulated responses). Kiểm tra200/redirect/
timeout/DNS/proxy/401/403/429/nonHTML/missing state, reuse page, direct reader,
metadata giữ khi lỗi chương, GUI responsive. Không gọi mock là LIVE_HTTP_PASS.

**Pytest/unittest 162 PASS, 10 SKIPPED, 0 FAIL**, captured DOM vẫn26/23/3 và116
URL. GUI Windows Qt ảnh đơn/folder/OCR/MT thật + cache/output/pause-resume,
E2E Offline và GUI smoke PASS. Không tải ảnh, DOWNLOAD_UNKNOWN, downloader chưa
triển khai. Không build hoặc kiểm thử EXE mới; 4 EXE cũ bảo toàn hash. 100 file
chụp hash giữ nguyên và5 model integrity PASS, config/DOM/ảnh nguồn không đổi.

Evidence: `logs/kuaikan-http-20261107T090510Z/` (environment, runtime-probe,
pytest, unittest, preservation). Báo cáo/đường dẫn GUI/E2E và việc còn lại tại
`docs/KUAIKAN_CHAPTER_281106_ANALYSIS.md` (mục LIVE HTTP RUNTIME VALIDATION);
guide có mục LIVE HTTP ACQUISITION VALIDATION. Bước tiếp là phiên có mạng hợp lệ
để kiểm chứng response bằng cùng adapter; không cần gửi DOM mỗi lần đọc chương.

## Mới nhất — parser Kuaikan kiểm chứng bằng DOM người dùng, 07/11/2026

Hai file thật dưới `output/kuaikan-capture/` đọc UTF-8 được, giữ nguyên SHA.
Parser topic hiện ánh xạ **26 mục / 23 main / 3 supplementary** từ DOM title
và ID thật trong public Nuxt state; **0 href literal nhưng 26 canonical URL**
theo route reader đã xác minh. Chương 15 khớp ID281106 và URL từ dữ liệu nhúng.
Reader có **122 img nội dung / 116 URL duy nhất / 6 bản trùng**, khớp 116 mục
manifest snapshot; image_list_complete vẫn None, chưa kiểm tra bitmap hoặc mạng.

Đã thêm literal/alias reader không JS execution, sửa parser scope/lazy/signed
URL discovery, thêm provenance/thống kê và redaction report. PUBLIC chỉ là đọc
theo snapshot; DownloadDecision vẫn UNKNOWN, downloader Kuaikan chưa có.
Không đổi GUI, core OCR/MT, native guard, transport HTTP, service/cache,
dependencies, model, .venv, BAT/spec hoặc EXE. Không build trong nhiệm vụ này.

**Pytest/unittest: 148 PASS, 10 SKIPPED, 0 FAIL** (thêm 14 ca, trong đó 2 ca
chạy toàn bộ DOM gốc). Hai CLI rendered_dom PASS, zero network/download.
GUI Windows Qt ba tab với ảnh đơn/folder/OCR/MT thật, E2E Offline và GUI smoke
PASS; config/ảnh nguồn không đổi. Physical desktop nghiệm thu thủ công chưa làm.
**Live HTTP, image download và EXE mới: NOT TESTED trong nhiệm vụ DOM**, không
coi parser PASS là daily URL → ảnh → dịch PASS hoặc tái kết luận mạng BLOCKED.

Evidence/tests/bảo toàn: `logs/captured-dom-20261107/`; CLI báo cáo tại
`output/kuaikan-html-analysis/20261107T082007Z-14ec3b/` (topic) và
`20261107T082007Z-f9cb99/` (reader). Chi tiết/đường dẫn GUI/E2E trong
`docs/KUAIKAN_CHAPTER_281106_ANALYSIS.md`. Hai DOM nguyên bản không commit;
fixture capture đã lọc riêng tư và thay query chữ ký bằng dummy, có provenance.

`docs/WEBSITE_ADAPTER_AI_GUIDE.md` cập nhật ứng dụng cá nhân, USER-PROVIDED DOM
WORKFLOW, prompt thêm domain, API và checklist nghiên cứu/runtime riêng.
Bước tiếp: kiểm chứng HTTP acquisition khi được yêu cầu/phép; chỉ thêm tải khi
điều kiện tải được xác minh. Không cần thêm DOM cho parser snapshot hiện tại.
Các trạng thái chưa nhận DOM/fixture-only ở mục cũ phía dưới là lịch sử.

## Mới nhất — adapter URL chương Kuaikan, 07/11/2026

Đã bổ sung router `/webs/comic-next/<id>`, parser HTML/DOM topic/reader/ảnh tách khỏi
download, partial lists/warnings, parent comic ID nullable và IMAGE_LIST_READY.
GUI chính/pipeline không viết lại; worker phân tích URL chương độc lập topic list,
thêm thao tác nhỏ phân tích ảnh chương đã chọn. Chưa tải ảnh hoặc bật downloader.

**Chưa nghiệm thu live Kuaikan.** Trang chương không truy cập được qua công cụ web;
runtime bị sandbox/proxy guard chặn mạng. Chưa xác minh HTTP status/DOM/prev-next/
link 15 từ topic/URL ảnh thật. Đã yêu cầu HTML/DOM đã lưu; fixture hiện tại viết tay,
không thay bằng chứng website. Chi tiết `docs/KUAIKAN_CHAPTER_281106_ANALYSIS.md`.
Regression source: **pytest/unittest 134 PASS, 10 SKIPPED (144 ca)**; GUI Windows
ảnh đơn/folder/OCR/MT thật, E2E Offline và GUI smoke PASS. 18 ca parser/worker mới
chỉ dùng fixture; 3 ca live Kuaikan SKIPPED. Chưa build mới khi chưa có DOM thật.
EXE GUI tab đã nghiệm thu ở các mục dưới được giữ nguyên, chưa chứa sửa adapter này.

## Mới nhất — GUI ba tab và luồng URL độc lập, 07/11/2026

MainWindow nhúng **Ảnh đơn / Thư mục ảnh / Link truyện online**, có cuộn, không mở
dialog nguồn lớn. ComicSourcesPanel dùng lại worker và pipeline; folder cũ giữ nguyên.
Phân tích URL không phụ thuộc cờ quyền tải toàn website. Metadata giữ khi lỗi chương;
chương UNKNOWN chọn được; tải xét DownloadDecision từng chương và worker kiểm tra lại.
Lỗi parser/network/access/usage_limit/download_policy/kỹ thuật tách riêng.

Kuaikan: metadata browser quan sát được, raw chapter/parser/image list chưa xác minh;
policy UNKNOWN, downloader chưa triển khai. Không bịa chương hoặc endpoint. Chưa có
live URL → ảnh PASS. Ảnh người dùng cung cấp vẫn dịch Offline bình thường.

Pytest/unittest **116 PASS, 7 SKIPPED (123 ca)**; tab GUI Windows với ảnh truyện/
OCR/MT thật PASS, folder workflow cũ/E2E/GUI smoke PASS. Build mới PASS qua build.bat;
chính EXE đã PASS tab workflow, GUI Windows smoke và E2E Offline ảnh truyện thật.
Binary `dist/ImageTranslatorVN-20261107T045417969128Z/ImageTranslatorVN-20261107T045417969128Z.exe`,
SHA-256 `99baadc76bc0836781ac7db43674f1a4e7b93be3e5344d6d47c0b5357bbe517c`.
Không ghi đè bản cũ; không đổi dependencies/model/core pipeline/native guard/BAT/spec.
QA đã được tách khỏi lưu config thật; xem lỗi đã khắc phục và evidence đầy đủ tại
`docs/GUI_URL_FLOW_REPORT.md`. Các trạng thái lịch sử phía dưới không phải trạng thái mới nhất.

## Mới nhất — nguồn ảnh/chương/URL, 07/11/2026

**Phần ảnh cục bộ đã tích hợp; Kuaikan URL đầy đủ vẫn BLOCKED.** Không tạo lại
dự án/.venv, không cài/nâng package, không tải/đổi model, không sửa core pipeline,
provider, native import guard, BAT/spec hoặc EXE cũ.

- `sources/`: contract/registry/Kuaikan metadata thử nghiệm, HTTPS/DNS validation,
  ImageCollection, cache manifest kiểm tra ảnh/hash/quota, LocalComicJob dùng
  ProcessingManager gốc và publisher xuất theo chương không ghi đè.
- `ui/comic_sources.py`: ảnh đơn/thư mục chương/link; QThread, chọn chương chủ động,
  pause/resume/cancel/retry, output riêng. MainWindow chỉ thêm nút mở dialog.
- `scripts/qa_common.py` đưa `sources/*.py` vào source fingerprint để gate build
  không tái dùng bằng chứng của adapter cũ. Không nới các điều kiện build khác.
- Mở source mới bằng **`run_source.bat`**, rồi **Ảnh đơn / chương ảnh / link truyện
  online**. BAT cũ vẫn trỏ luồng cũ; EXE cũ chưa có UI nguồn mới.
- Kuaikan: quan sát metadata topic 6677 và 15425 qua công cụ web; topic 3791 chưa
  đọc được. Chưa có raw HTML/chapter IDs/image list được xác minh, chưa có quyền
  tải tự động. Không triển khai downloader ảnh HTTP. Runtime metadata báo mạng bị
  sandbox/proxy giới hạn; không bỏ proxy hoặc vượt kiểm soát truy cập.
- Thay thế hợp lệ đã chạy: nhập ảnh người dùng cung cấp, 2 chương/2 ảnh truyện thật,
  3 vùng OCR + 3 bản dịch, xuất PNG, nguồn nguyên vẹn; GUI Qt Windows và offscreen
  đã có evidence. Không coi ảnh này có provenance Kuaikan hoặc chất lượng dịch đạt.
- Audit `.venv`: 16/16 imports, 18/18 pins, Ready True; 5 model còn hợp lệ.
  **Pytest/unittest cuối: 106 PASS, 7 SKIPPED (113 ca)**. GUI smoke, workflow thư
  mục cũ và E2E Offline chuẩn PASS; GUI chương ảnh Windows/offscreen PASS.
  Test/đường dẫn evidence cuối xem `docs/ONLINE_COMIC_TEST_REPORT.md`.
- EXE mới chưa build/NOT TESTED: luồng URL chưa đủ điều kiện nghiệm thu. Không ghi
  đè bản EXE cũ. Các phần lịch sử bên dưới không thay thế trạng thái mới này.

Tài liệu: `docs/KUAIKANMANHUA_ANALYSIS_REPORT.md`,
`docs/ONLINE_COMIC_TEST_REPORT.md`, **`docs/WEBSITE_ADAPTER_AI_GUIDE.md`**.
Bước tiếp: xác minh cấu trúc HTML/chương thật trong môi trường mạng được phép;
chỉ thêm downloader khi quyền tải và các giới hạn đã được xác minh. Tiếp tục cải
thiện chất lượng MT/mask theo báo cáo cũ; không thay model trong tác vụ URL này.

## Quản lý Git — 06/11/2026

Đã `git init -b main`; chưa có commit và chưa thêm được remote vì sandbox chặn ghi `.git/config`/index. Remote dự kiến `https://github.com/thangtaide/IMAGE-TRANSLATOR-VN.git`. `.gitignore` loại model, môi trường Python, EXE/build, backup, cache, log, output/evidence, ảnh ImgTest và cấu hình riêng. Giữ mã nguồn/test/script, cấu hình mẫu và các báo cáo Markdown. Không xóa dữ liệu cục bộ. Truy cập GitHub cũng lỗi proxy `127.0.0.1:9`. Yêu cầu nâng quyền ghi Git metadata đã bị chính sách `sandbox_approval=false` từ chối. Cần môi trường cho phép ghi `.git` và HTTPS tới GitHub để commit/push; không đổi quyền ACL hoặc bỏ proxy để vượt giới hạn. Xem `GIT_PUBLISH_REPORT.md`.

## Kết quả cuối lượt khôi phục — 06/11/2026, sau 10:26 UTC

**MVP đã khôi phục và mở rộng, chưa nghiệm thu chất lượng dịch.** Audit cuối `logs/install-audit-20261106T102603Z`: **16/16 imports, 18/18 pin, Ready True**; 5 model vẫn hợp lệ. Không cài package, đổi model/.venv/setuptools/CT2 hoặc DLL hệ thống.

- Unittest **83 ca: 76 PASS, 7 SKIPPED**, `logs/real-image-fix-unittest-20261106/`. Pytest cuối **76 PASS, 7 SKIPPED**, trong `logs/build-ImageTranslatorVN-20261106T101857052219Z.log`.
- Corpus người dùng `D:\TransTool\ImgTest`: **61/61 ảnh xuất, 0 lỗi**, nguồn giữ hash và kích thước; **75 vùng chữ dịch thật**, 2 vùng số/ký hiệu bảo toàn. 24 ảnh raw OCR không tìm thấy chữ; không gọi mọi ảnh là bản dịch đạt. Evidence `output/real-image-validation-20261106-numeric-fix/`.
- Lượt trước có 3 lỗi marker số, đã sửa bằng giữ nguyên vùng chỉ có số/ký hiệu và kiểm tra số nguyên dạng sau dịch; mất/đổi/thêm số vẫn bị chặn. Các output/cache/job có revision mới, không ghi đè kết quả cũ. Backup trước sửa `backups/pre-numeric-fix-20261106T101537Z`.
- GUI với 61 ảnh thật: PASS, 494 heartbeat, 61 hàng, progress 100%. Chính EXE cuối: GUI smoke, workflow nút và E2E ảnh truyện thật PASS kỹ thuật. Ảnh dài ghép panel 1280×3385 cũng PASS kỹ thuật; ghi rõ là fixture ghép, chưa chấm accuracy.
- Mở bản mới bằng **`run_updated.bat`**. EXE `dist/ImageTranslatorVN-20261106T101857052219Z/ImageTranslatorVN-20261106T101857052219Z.exe`, SHA-256 `bc3227317d216e32ed34831402df159f8aad8b21540d5670a93887a7376db1b0`. Bản gốc và bản build trung gian đều giữ nguyên; `run.bat` vẫn mở bản gốc.
- **Còn hạn chế:** Argos sai nghĩa/tên riêng trên truyện, còn nét màu/dấu câu ở một số mask. M2M100 chỉ tích hợp adapter, chưa có trọng số/Transformers; so sánh thật SKIPPED do sandbox mạng tắt. Không tuyên bố bản dịch đã tốt hoặc M2M100 đã chạy được.

Đọc **RECOVERY_REPORT.md, REAL_IMAGE_REPORT.md, BUILD_REPORT.md, M2M100_SETUP.md** trước khi tiếp tục. Bước tiếp theo: cung cấp môi trường thực thi có HTTPS hợp lệ/model M2M100 chính thức để chuyển đổi và so sánh; đánh giá corpus có bản chép chuẩn và mask trên nền phức tạp. Các phần dưới ghi lịch sử từng giai đoạn, không thay thế trạng thái này.

## Khôi phục sau mất điện — trạng thái mới 06/11/2026, sau 10:00 UTC

Đã xác minh lại MVP trước khi sửa: fingerprint nguồn và SHA-256 EXE khớp, SQLite quick_check ok, 5 model hợp lệ, audit 16/16 imports và 18/18 pins, Ready True. Baseline unittest/pytest 63 PASS, 6 SKIPPED; GUI và E2E Offline chính EXE cũ PASS. Không tạo lại dự án/.venv, không cài package hoặc đổi model. Backup 70 file tại `backups/recovery-20261106T095010Z`.

Sau sửa: **unittest và pytest 73 PASS, 7 SKIPPED**; GUI smoke và E2E chuẩn không mock PASS. Mask thích ứng giảm pixel tối còn sót **600 → 0**, viền màu thay đổi **0** trên fixture đã kiểm tra. GUI nút thật + QThread/OCR/MT thật PASS cả pause/resume/cancel/retry/skip/error/preview/zoom/settings/verify model; có cache QA riêng và khôi phục cấu hình.

Provider M2M100 CPU riêng đã tích hợp, không thay Argos mặc định. **Chưa có model M2M100; suy luận/so sánh thực tế SKIPPED**, không có bản dịch giả. Sandbox vẫn tắt mạng, không tải lớn hoặc cài Transformers. Chi tiết `M2M100_SETUP.md`, `RECOVERY_REPORT.md`. Chưa có corpus truyện thực tế được cung cấp; chưa nghiệm thu ngữ nghĩa/nền phức tạp/chữ dọc.

`build.bat` giữ gate và ghi build mới vào tên timestamp để bảo vệ bản EXE cũ. Log hiện tại `logs/build-ImageTranslatorVN-20261106T100146952450Z.log`: pip check PASS, pytest 73 PASS/7 SKIPPED; PyInstaller đang chạy. Xem BUILD_REPORT để biết kết quả kiểm chứng binary sau đó.

Kiến trúc chỉ mở rộng factory/provider local M2M100, mask và injection đường dẫn SQLite QA cho MainWindow; native runtime guard vẫn giữ nguyên. Cache/job identity bổ sung `adaptive-mask-v2` để không tái sử dụng ảnh xuất mask cũ.

Ưu tiên tiếp: có quyền mạng thực thi hợp lệ và model M2M100 chính thức → chuyển đổi/kiểm thử CPU → so sánh 24 câu; nhận đường dẫn corpus truyện thực tế để nghiệm thu. Giữ nguyên model/EXE cũ hợp lệ. Các trạng thái phía dưới là lịch sử trước lượt khôi phục này.

**Hiện trạng mới nhất 06/11/2026:** audit `.venv` **16/16 imports, 18/18 pin, Ready: True**. Đã sửa WinError 127 trong luồng chuẩn, **E2E kỹ thuật không mock PASS**. GUI offscreen và native Windows platform PASS, screenshot hiển thị chữ Việt. Unittest và pytest đều **63 PASS, 6 SKIPPED**. **Build onedir PASS, chính EXE đã chạy GUI smoke và E2E Offline thành công**. Chất lượng model pivot còn lỗi ngữ nghĩa và mask còn sót nét; không coi sản phẩm đã nghiệm thu chất lượng. Dữ liệu/model/bằng chứng cũ được giữ nguyên.

## Kết quả binary và công việc tiếp theo hiện tại

- Chạy bằng `run.bat` hoặc `D:\TransTool\dist\ImageTranslatorVN\ImageTranslatorVN.exe`. Giữ nguyên thư mục onedir và model ngoài tại `D:\TransTool\models`.
- EXE GUI: `logs/gui-smoke-20261106T085536Z-fb0e84/report.json` PASS, Windows Qt platform; đã xem screenshot tiếng Việt. Desktop vật lý/native Windows picker chưa xác minh.
- EXE E2E: `output/e2e-validation/20261106T085546Z-e14cdf/report.json` PASS kỹ thuật, OCR/dịch thật, đủ artifact, kích thước giữ nguyên và nguồn không đổi. Đây là fixture tổng hợp.
- Build: `logs/build.log`, binary SHA-256 và ma trận nghiệm thu trong `BUILD_REPORT.md`; không có model/dependency nào bị thay trong lượt sửa DLL.
- Sau kiểm thử EXE, chạy lại E2E chuẩn `.venv` PASS tại `output/e2e-validation/20261106T085912Z-51c063/` và build prerequisite check PASS. Đây là evidence Python mới nhất; evidence EXE riêng vẫn giữ nguyên.
- Việc tiếp theo: đánh giá và tích hợp model trực tiếp zh→vi sau khi quyết định dung lượng/RAM; sửa mask còn sót nét dựa trên ảnh thật; kiểm thử corpus truyện/photo, OCR chữ dọc và các ngôn ngữ thiếu model; kiểm thử workflow thao tác đầy đủ trên desktop người dùng và máy sạch. Chưa thực hiện các mục này.
- Mục “Công việc tiếp theo” trong lịch sử phía dưới mô tả thời điểm môi trường còn thiếu thư viện; **không chạy lại install hoặc tải lại model đã hợp lệ**.

## Lượt sửa WinError 127 và hoàn thành E2E
- Root cause đã xác minh bằng PE imports/exports và loaded-module path: Paddle nạp `paddle/libs/libiomp5md.dll`, bản này thiếu `__kmpc_masked` và `__kmpc_end_masked` mà `torch/lib/torch_cpu.dll` yêu cầu. Torch bị import gián tiếp tại `ctranslate2/specs/model_spec.py:18`; loader báo WinError 127 tại shm.dll/dependency.
- Bằng chứng chính xác: `output/runtime-validation/20261106T084730Z-ca8bd9/report.json` (negative control `REPRODUCED`, không phải pipeline thành công).
- Thêm `core/runtime.py`: khóa và cache khởi tạo CT2/Torch trước Paddle. Entry point và package UI cũng gọi trước Qt để tránh lỗi typing.Self phát hiện ở worker Python 3.10/PySide6. Hai adapter OCR/Offline tự bảo vệ đường gọi trực tiếp. Model vẫn lazy/reuse, suy luận ở QThread.
- Không đổi dependencies/setuptools, không sửa site-packages/PATH/DLL hệ thống; không xóa/tải lại model. Chưa cần kiến trúc subprocess suy luận: thứ tự nạp ổn định qua các ca fresh-process.
- Worker hỗ trợ SQLite state riêng qua tham số tùy chọn; validation dùng DB mới để đảm bảo OCR/MT thực sự chạy thay vì cache. Hủy trước/sau khởi tạo runtime được xử lý an toàn.
- `tests/test_runtime_integration.py` chạy 7 ca tiến trình mới: tái hiện raw legacy order; CT trước Paddle; chuẩn bị runtime rồi import Paddle; OCR adapter trước dịch; 4 lần OCR/MT cùng model; restart QThread worker hai lần; cancel job thật. Các đường được guard PASS; raw legacy order vẫn tái hiện lỗi đúng như negative control.
- `logs/runtime-final-unittest-20261106/test-results.json`: 69 ca, **63 PASS, 6 SKIPPED**, không lỗi. `logs/runtime-final-pytest.log` và XML: **63 PASS, 6 SKIPPED**, không lỗi. Các skip: OCR en/ko/zt, MT ko/zt thiếu model; Online opt-in.
- Full suite đầu phát hiện một test dùng literal `.venv/python.exe` làm ví dụ “Python khác”; khi chạy bằng chính `.venv` giả định này sai. Đã sửa test tạo đường dẫn khác interpreter thực tế; không thay logic build gate hay sửa output test.
- E2E chuẩn mới nhất `output/e2e-validation/20261106T084804Z-4a9386/`: PASS toàn bộ, đủ source/OCR/translation/mask/erased/final/report, input fixture Trung tổng hợp, không hardcode OCR/MT. Đã xem ảnh cuối; còn vết nhỏ ở rìa mask và bản dịch câu thứ hai sai nghĩa.
- Font: Qt offscreen không có font directory/family mặc định. `ui/fonts.py` đăng ký font đã cài tại Windows qua đường dẫn, kiểm tra glyph bằng Unicode codepoint; không sao chép/phân phối font Windows. Screenshot đã đọc được tiếng Việt, native Windows platform cũng PASS trong desktop của sandbox, chưa xác minh desktop vật lý của người dùng.
- GUI bằng chứng mới nhất `logs/gui-smoke-20261106T084804Z-d4ffe4/`. Khởi tạo, picker Qt, bảng ảnh, model dialog, preview, heartbeat, glyph và screenshot PASS.
- Corpus 24 câu và từng chặng: `output/translation-quality/20261106T083515Z-bdb3f5/`. Tokenizer khớp Argos; pivot khớp hai chặng riêng, direction đúng, không lỗi giới hạn token. Câu mục tiêu zh→en đã lệch cách diễn đạt, en→vi làm mất nghĩa hoàn toàn. Xem `TRANSLATION_QUALITY_REPORT.md`.
- Đã nghiên cứu `facebook/m2m100_418M` MIT, hỗ trợ zh/vi, trọng số chính thức 1.94 GB; CT2 4.6 hỗ trợ chuyển đổi CPU/int8. Chưa tải hoặc kiểm thử model lớn này.
- `build.bat` đã hoàn tất sau khi gate PASS và full tests đạt; binary đã PASS GUI smoke và E2E thật. Xem BUILD_REPORT để biết phạm vi kiểm chứng và giới hạn.

Các phần lịch sử bên dưới mô tả những trạng thái FAIL cũ, không thay thế bằng chứng hiện tại.

## Lượt sửa import CTranslate2 (sau evidence 20261106T080950Z)
- Import duy nhất FAIL: `ctranslate2` 4.6.0, `ModuleNotFoundError: No module named 'pkg_resources'` tại `ctranslate2/__init__.py:8`.
- Nguyên nhân: setuptools 84.2.1 đã bỏ pkg_resources; không phải thiếu model hay DLL trong lỗi import ban đầu.
- Đã hạ riêng setuptools xuống 80.9.0 từ wheel cache, SHA-256 khớp PyPI. Inventory trước/sau xác nhận **chỉ setuptools thay đổi**. Không tạo lại `.venv`, không cài lại requirements, không đổi CTranslate2/Torch/Paddle và không sửa mã runtime chính.
- Chạy lại check_installation.py: **Imports PASS 16/16, Required packages satisfied 18/18, Ready: True**, pip check PASS. Evidence `logs/install-audit-20261106T081441Z/installation.json`.
- Bằng chứng sửa và traceback: `logs/ctranslate2-repair-20261106T081432Z-3ca7ce/`.
- GUI smoke **PASS Qt offscreen**, process exit 0; picker/model manager/preview/list ảnh/heartbeat đạt. Screenshot vẫn hiện ô vuông thay chữ ở offscreen, chưa xác minh font và desktop/native dialog. Evidence `logs/gui-smoke-20261106T081510Z-263830/`.
- Model có và verify OK: det-ch/rec-zh/cls + translate-zh_en-1_9/translate-en_vi-1_9. Không tải lại/xóa model nào.
- Model còn thiếu: OCR det-en/rec-en/det-ml/rec-ko/rec-zt; dịch translate-zt_en-1_9/translate-ko_en-1_1. Không tải tự động.
- OCR Trung thật trên fixture tổng hợp: `你好，世界！` confidence 0.993094; `欢迎使用图像翻译。` confidence 0.982723, tọa độ hợp lệ. Evidence `output/e2e-validation/20261106T081543Z-83d0a4/ocr.json`.
- Offline en→vi độc lập PASS suy luận; cùng tiến trình Paddle trước CT FAIL WinError 127 ở torch/lib/shm.dll; CT trước Paddle rồi dịch zh→en→vi PASS suy luận. Xác nhận vấn đề thứ tự nạp, chưa chỉ rõ symbol/DLL phụ thuộc bị xung đột. Evidence `logs/engine-interop-20261106T081715Z-e403eb/`.
- Bản dịch câu thứ hai là `Không có gì.`, sai nghĩa so với nguồn. Không coi suy luận thành công là đạt chất lượng.
- Luồng E2E chuẩn hiện FAIL tại translation; mask/inpaint/render/export SKIPPED. Không build EXE.
- Thêm hai script chẩn đoán phạm vi hẹp: `repair_ctranslate2_import.py`, `probe_engine_interop.py`. Đã cập nhật INSTALL_REPORT, giữ nguyên bằng chứng các lượt trước.
- Việc tiếp theo: xử lý khởi tạo CT trước Paddle trong worker, kiểm thử lại E2E và chất lượng; xác minh font/desktop. Yêu cầu hiện tại về sửa import đã hoàn tất; chưa thay đổi mã xử lý chính để mở rộng sang lỗi runtime mới.

Các phần bên dưới lưu **lịch sử lượt triển khai/chẩn đoán trước**, bao gồm trạng thái từng thiếu thư viện/model; xem phần hiện trạng mới nhất trước khi tiếp tục.

## Lượt tiếp tục: chẩn đoán WinError 10061 và kiểm thử thật
- Đã chẩn đoán chỉ đọc: `CODEX_SANDBOX_NETWORK_DISABLED=1`, HTTP_PROXY/HTTPS_PROXY/ALL_PROXY cùng là `http://127.0.0.1:9`, PIP_NO_INDEX=1. Cổng proxy trả 10061.
- Proxy Windows HKCU tắt; WinHTTP Direct; DNS của các nguồn chính thức PASS. HTTPS theo môi trường FAIL; không bỏ proxy để vượt sandbox.
- Người dùng **đã đồng ý cấp môi trường thực thi có mạng**. Kiểm tra lại vẫn thấy hạn chế như cũ. Yêu cầu thực thi có quyền mạng bị auto-review từ chối vì `sandbox_approval=false`. Không cần hỏi lại quyền đã được đồng ý; cần host áp dụng quyền có hiệu lực.
- Không sửa proxy hệ thống/VPN/firewall/Codex config và không lặp lại pip/model downloads khi biết chắc bị chặn.
- `.venv` được tái sử dụng, pip 22.3.1; audit import từng module: 0/16 đạt, 0/18 pin được đáp ứng. Cài đặt đầy đủ SKIPPED vì mạng chưa hợp lệ.
- Thêm `scripts/diagnose_network.py`, `check_installation.py`, `validate_e2e.py`, `smoke_gui.py`, `gui_smoke_actions.py`, `qa_common.py`, `check_build_ready.py`; không viết lại core/providers/UI.
- Thêm nhánh QA tùy chọn `main.py --smoke-test --smoke-report ...`; chạy bình thường giữ nguyên entry point.
- Đã thực hiện E2E **không dùng mock**: ảnh Trung tổng hợp 1200×430 được tạo và kiểm tra trực quan; OCR FAIL vì thiếu Paddle/PaddleOCR, các bước dịch/mask/inpaint/render/export SKIPPED. Không tạo ảnh dịch giả.
- Bằng chứng E2E: `output/e2e-validation/20261106T070513Z-a4c481/report.json`; nguồn, OCR/translation JSON lỗi và traceback nằm cùng thư mục. Các lần trước được giữ lại.
- GUI smoke SKIPPED vì thiếu PySide6; chưa mở GUI/desktop thật. `logs/gui-smoke-20261106T070512Z-5fe844/report.json`.
- `build.bat` có gate mới: yêu cầu GUI/E2E PASS thật, đúng fingerprint và interpreter. Gate thực tế trả SKIPPED; không gọi PyInstaller ở lượt này, không có EXE.
- Regression hiện tại **49 PASS**, 0 fail/error, bằng unittest; 5 ca gate mới đều là unit fixtures, không phải AI PASS. Log riêng `logs/qa-followup-unit-20261106/`, không ghi đè 44 ca ban đầu.
- Đã tạo `INSTALL_REPORT.md`, `E2E_REPORT.md`, `BUILD_REPORT.md`. Xem các báo cáo này trước khi tiếp tục; báo cáo 44 ca dưới đây là lịch sử lượt đầu.

## Môi trường
Windows, Python 3.10.9 x64. CMD hoạt động; PowerShell runner báo Access denied.

## Kiến trúc
PySide6 GUI → QThread batch → OCR PaddleOCR 2.x cục bộ → provider dịch độc lập → OpenCV mask/inpaint → Pillow render → atomic save. SQLite lưu cache và checkpoint. Model manager tải theo thao tác riêng.

## Module đã tạo
- `core/paths.py`, `types.py`, `storage.py`: đường dẫn, cấu hình, logging, SQLite.
- `core/ocr.py`, `models.py`: PaddleOCR CPU, tile/dedup/grouping, danh mục model, tải riêng, xác minh hash, cài đặt an toàn.
- `providers/base.py`, `online.py`, `offline.py`: MyMemory/LibreTranslate miễn phí, Argos/CTranslate2 cục bộ, đường dịch pivot có kiểm soát.
- `core/imaging.py`, `pipeline.py`: mask glyph/inpaint, Unicode renderer, atomic export, batch, checkpoint, retry, pause/resume/cancel.
- `ui/`: PySide6, bảng tiến trình thực, preview hai ảnh, quản lý model và settings.
- `scripts/`, `tests/`, các batch script và PyInstaller spec.

## Theo giai đoạn yêu cầu
| Giai đoạn | Kết quả |
| --- | --- |
| 1: môi trường/GUI/config/log | Mã nguồn và .venv đã tạo; GUI chưa mở được do thiếu PySide6 |
| 2: OCR | Adapter/model manager đã viết; test adapter đạt, OCR thật chưa có dependencies/model |
| 3: Online | Provider/cache/retry đã viết, mock đạt; MyMemory live thất bại kết nối |
| 4: Offline | Argos tokenizer/CT2/pivot/model manager đã viết; model thật chưa tải/cài, chưa suy luận |
| 5: inpaint/render/preview | CV/export chạy thật và xem artifact; Qt preview chưa chạy |
| 6: batch/progress/điều khiển | Core workflow fixture đạt; GUI/QThread integration chờ Qt |
| 7: QA/build | Lượt đầu 44 ca đạt; lượt tiếp tục 49 ca đạt. GUI/E2E chưa PASS, build được gate chặn; chưa nghiệm thu |

## Kết quả giai đoạn kiểm thử
- 44 ca unit/CV/workflow khả dụng PASS bằng unittest; tests tương thích pytest.
- 9 method integration và 1 class GUI SKIP do thiếu model/thư viện hoặc Online opt-in.
- Lỗi alpha khi vẽ chữ đã sửa và regression test đạt.
- Cache theo hash font/mask/model/cấu hình, ảnh gốc giữ nguyên, lỗi dịch không xuất ảnh tẩy trắng đã được test.
- `compileall` đạt ở mã nguồn hiện tại.
- Đã xuất/xem artifact OpenCV/Pillow 960×520 trong `output/cv-validation`; alpha giữ nguyên. Đây là fixture CV, không phải OCR/MT thật.
- MyMemory live probe đã thực hiện và thất bại sau 3 lần kết nối; log `logs/online-probe.json`.
- PyInstaller đã được gọi thật nhưng không có module; **không có EXE**.
- README tiếng Việt, TEST_REPORT, THIRD_PARTY_NOTICES và config mẫu đã có.

## Trở ngại môi trường
- Pip có PIP_NO_INDEX và proxy không kết nối được (WinError 10061). Đã thử cài dependencies nhưng thất bại.
- Không có PySide6, PaddleOCR/PaddlePaddle, Argos/CTranslate2, SentencePiece, pytest, PyInstaller trong môi trường dự án.
- Model OCR, model dịch Anh → Việt và font Noto tải thất bại vì mạng. Không có model AI được cài.
- GUI thật, OCR thật, dịch Offline thật, EXE **chưa được xác minh**. MyMemory/LibreTranslate trong unit tests là mock.
- requirements là bộ phiên bản khóa đề xuất dựa trên metadata, chưa được kiểm chứng cài đủ.
- Danh mục model Hàn → Anh dùng bản 1.1 theo index chính thức; chưa tải hoặc kiểm thử tương thích binary.
- Font Noto chưa tải được; test CV dùng font Windows đã cài, không sao chép font Windows vào dự án.

## Giới hạn còn tồn tại
- Chưa đánh giá chất lượng OCR/dịch trên ảnh thật, chữ dọc, giản/phồn thể và truyện tranh.
- Gom dòng/thứ tự đọc là heuristic; chưa có segmentation bong bóng; chưa có chỉnh bản dịch/polygon thủ công trong preview.
- Metadata ảnh không được bảo toàn đầy đủ; ảnh động không hỗ trợ; giới hạn 65 triệu pixel.
- Marker bảo vệ thuật ngữ/số có thể bị MT biến đổi và sẽ khiến ảnh báo lỗi an toàn.
- Inpainting trên nền phức tạp cần kiểm tra thủ công; không hứa khôi phục hoàn hảo.
- Hook đóng gói Paddle/CT2/Qt cần chạy kiểm chứng thực tế.

## Công việc tiếp theo
1. Áp dụng quyền mạng ở host/profile (đã được người dùng đồng ý), mở lại phiên tại D:\TransTool; chạy script chẩn đoán trước. Khi có mạng hợp lệ hoặc wheelhouse đầy đủ: `install.bat`; chạy resolver/pip check/import audit.
2. Ưu tiên Trung giản thể theo yêu cầu mới: tải riêng det-ch/rec-zh/cls, sau đó en→vi và zh→en; xác minh đủ hai chặng. Không tải cả 12 model một lúc, không tải lại model hợp lệ.
3. Chạy pytest và integration thật; ghi kết quả rõ ràng, không đổi SKIP thành PASS.
4. Kiểm tra GUI/nút điều khiển, ảnh dài, RAM, câu dịch/tên riêng trên tập ảnh thật.
5. Chạy smoke_gui.py và validate_e2e.py bằng cùng `.venv`; chỉ khi gate đạt mới build onedir. Mở EXE thật để smoke-test, giữ model bên ngoài; cập nhật trạng thái.
Đọc TEST_REPORT và source manifest trước khi tiếp tục, không tạo lại dự án.

## Lệnh
- Người dùng cuối: `install.bat`, sau đó `run.bat`; build bằng `build.bat`.
- Kiểm tra hiện tại: `python scripts\run_tests.py` (unittest, không thay tên thành pytest).
- Sau khi cài: `.venv\Scripts\python.exe -m pytest -q`.

## Sửa ảnh Oracle P2 Chap 1a (2026-11-23)
- `core/pipeline.py`: các vùng OCR có kích thước nhỏ sát mép ảnh (tối đa 180×36 px, cách mép không quá 36 px) được giữ nguyên như artwork, không xóa/dịch và không chiếm chỗ trong layout thoại.
- Đã phục hồi từ cache OCR và bản dịch đã xác nhận trước đó, render lại bốn ảnh `0010.jpg`, `0030.jpg`, `0084.jpg`, `0130.jpg` vào `C:\Workspace\WebLocal\Manga\Oracle\Chap 16 P2`. Đã kiểm tra kích thước/đọc lại ảnh và xem contact sheet; các câu thoại được dịch, email/credit sát mép được giữ nguyên.
- Đã thay bốn ảnh fallback bằng ảnh đã render và xóa đúng bốn file `.fallback-original.jpg`; cập nhật checkpoint/journal của job sang `done`.
- Chưa chạy bộ test tự động. Thử render có cache xác nhận trước đó cho thấy layout cũ lỗi với các câu watermark; lần render cuối thành công với bộ lọc vùng mép mới.

## Khẩn cấp: sửa NameError làm 192 trang fallback — 23/11/2026
- Job mới nhất với nguồn `Manga/Oracle/第02话2 – tooncn_files` có 192/192 `fallback_original`; mọi lỗi đều ở stage OCR với `NameError: name 'Image' is not defined`. Root cause: hàm phân loại chữ nhỏ sát mép ảnh dùng `Image.open` nhưng `core/pipeline.py` chưa import `PIL.Image`.
- Đã thêm import và chạy lại OCR + Argos offline thật trên 5 ảnh đầu vào thư mục, dùng cache/output riêng `output/urgent-recovery-20261123/`; kết quả 5 translated success, 0 fallback/failed, tất cả ảnh xuất mở/verify được và đã xem contact sheet. Không gọi AGY/API hay dịch vụ tính phí.
- SHA-256 của 0001–0005 nguồn vẫn khớp resume journal. Job/output production cũ và 192 ảnh fallback không bị sửa; không tự thay thế chúng bằng bản QA Argos.
- Build packaging hoàn tất: `dist/ImageTranslatorVN-20261123T164832990796Z/ImageTranslatorVN-20261123T164832990796Z.exe` cùng `_internal`. `run.bat` và `run_updated.bat` trỏ tới bản mới. Chưa smoke-test GUI/EXE; chưa chạy test suite tự động.
- NO_COMMIT · NO_PUSH · NO_TAG · NO_DESTRUCTIVE_GIT.





