## Vùng chữ nhỏ không xếp được bản dịch — 29/11/2026

Nếu một vùng chữ nhỏ hoặc ngắn (≤ 4 ký tự, hoặc rất nhỏ so với ảnh) không đủ chỗ
cho bản dịch, ảnh vẫn được xuất: vùng đó giữ nguyên chữ gốc và trang có cảnh báo
"Giữ nguyên chữ gốc ở N vùng nhỏ/ngắn". Câu thoại dài không vừa vẫn khiến trang
dùng ảnh gốc (fallback) như trước. Khung chữ được nới tối đa 1,5× nhưng không lấn
sang bóng thoại bên cạnh hoặc vùng số được giữ nguyên. Khi câu dài chỉ vừa bóng
nếu thu chữ dưới 12 px, ứng dụng ưu tiên nới khung để giữ chữ từ 12 px trở lên.

## Bố trí chữ trong bóng thoại — 29/11/2026

Với panel sáng, phẳng, renderer làm sạch thêm một dải nhỏ quanh box OCR nhưng
giữ nguyên viền panel. Nếu nhiều vùng OCR thuộc cùng bóng thoại, các câu được
chia làn theo thứ tự dọc; vùng chữ gốc là độ rộng ưu tiên để tránh tràn qua
đường cong của bóng. Khi cần, làn được nới có giới hạn tối đa 1,5 lần box OCR
và vẫn bị chặn bởi panel cùng các làn kế bên. Bóng suy nghĩ có thể có mảnh OCR
ngắn ở phần viền/tail; mảnh chỉ được ghép vào panel khi nằm chủ yếu trong vùng
sáng đã phát hiện. Nếu nội dung không thể đặt an toàn, tool giữ fallback và
ghi lỗi layout thay vì phủ lên artwork hoặc bỏ bớt chữ.

## Tên file ảnh dịch — 24/11/2026

Ảnh dịch thành công giữ tên ảnh nguồn, không gắn `.vi-<job-id>`. Nếu kết quả cùng tên đã được tool ghi nhận từ một lần chạy khác, lần dịch mới lưu ở `runs/<job-id>/` để bảo toàn bản trước. File có sẵn không có receipt hợp lệ hoặc đã bị chỉnh sửa không bị ghi đè.

Ảnh fallback vẫn đánh dấu cuối tên, ví dụ `page.fallback-original.jpg`. Bản fallback trong kết quả chương vẫn nằm trong thư mục `original` và cũng có hậu tố này.
## AGY INVALID_RESPONSE và build mới — 24/11/2026

Nếu gặp `INVALID_RESPONSE` với `JSON_PARSE / Extra data`, cập nhật build mới. Bản sửa chỉ nhận dạng protocol kết thúc `ERROR` rồi `DONE` khi structured output cuối xác nhận đúng schema và nội dung; phản hồi thiếu bằng chứng vẫn báo lỗi. Không tự gửi lại request cũ. Binary mới nằm tại `dist/ImageTranslatorVN/ImageTranslatorVN.exe`; build sau dùng lại và ghi đè thư mục này. Đóng ứng dụng trước khi build để Windows nhả file. GUI smoke PASS; OCR/MT E2E trong EXE chưa được xác nhận bởi smoke này.
# Hướng dẫn sử dụng Image Translator VN

## Mask không có nét OCR — 24/11/2026

Nếu mask xóa chữ riêng của một vùng OCR không chứa pixel nào trong hộp của
vùng, ứng dụng bỏ text đó khỏi dịch và render, giữ nguyên artwork tại đó. Khi
mask có pixel, vùng tiếp tục xử lý. Bản EXE đã build lại tại
`dist/ImageTranslatorVN/ImageTranslatorVN.exe` (24/11/2026 07:31). Watermark
prefix `买家` nhỏ sát mép cũng được giữ như artwork để không nhập vào layout
thoại. Chưa chạy GUI smoke với bản build này.

## Bản mới nhất — lăn chuột không đổi chế độ — 24/11/2026

Đã build lại EXE tại `dist/ImageTranslatorVN/ImageTranslatorVN.exe`. Các hộp
chọn không còn đổi mục khi lăn chuột lúc danh sách đóng; click mở danh sách,
wheel trong danh sách đang mở và thao tác bàn phím vẫn hoạt động. Build chỉ xác
nhận đóng gói PyInstaller, chưa chạy GUI smoke.

## Lăn trang không đổi chế độ — 24/11/2026

Các hộp chọn chế độ dịch, ngôn ngữ và provider không đổi lựa chọn khi lăn chuột
trên giao diện. Muốn chọn mục khác, click mở danh sách hoặc dùng bàn phím; khi
danh sách đang mở, vẫn có thể lăn để di chuyển trong danh sách.

## Bản mới nhất — sửa Oracle Chap 17 ảnh 0161 — 24/11/2026

Mở EXE `dist/ImageTranslatorVN/ImageTranslatorVN.exe` bằng `run.bat` hoặc
`run_updated.bat`; giữ nguyên `_internal`, `models` và thư mục `overrides` ở
project root. Rule OCR có bằng chứng theo hash/polygon sửa false positive của
ảnh 0161. Ảnh đã được OCR Paddle thật, xóa chữ, dịch và render vào
`Manga/Oracle/Chap 17`; fallback 0161 đã được dọn. 31 regression liên quan và
GUI smoke EXE PASS; GUI smoke không thay thế OCR/translation E2E frozen.
Xem [báo cáo sửa ảnh](ORACLE_P2_CHAP17_0161_REPAIR_20261124.md).

## Bản sửa nhãn sát thoại và chữ trắng nền sáng — 18/11/2026

Renderer giữ nhãn nhỏ và thoại dài thành các cụm riêng khi chúng chỉ giao vài pixel; có thể ghép hai hàng nhãn quá thấp thành khung chung để tránh chặn lẫn nhau. Vẫn ưu tiên giữ cấu trúc và đủ nội dung, không giảm thấp hơn font_min hoặc vẽ chồng vùng chữ khác. Mask bổ sung nét trắng trên nền trung độ không có viền đen; vùng phục hồi nền vẫn có thể nhòe.

Ba ảnh Oracle13 đã sửa bằng bản dịch thủ công, không dùng AGY; rule bỏ OCR giả chỉ khớp đúng hash/polygon đã xác minh. Giữ thư mục `overrides` ở project root khi dùng bản EXE mới. Source mở bằng `run_source.bat`; đường dẫn EXE và bằng chứng xem [báo cáo](ORACLE13_REPAIR_20261118.md).

## Ưu tiên giữ cấu trúc nguồn — 17/11/2026

Quy tắc này thay ưu tiên mở thành hai dòng ở bản trước: nguồn một dòng ưu tiên giữ một dòng và nới ngang; nguồn nhiều dòng ưu tiên số dòng tương ứng và nới chiều ngang/chiều cao cần thiết. Khi không đủ chỗ mới dùng wrap/layout dự phòng. Không cắt nội dung, không vượt ảnh/alpha hoặc đè vùng OCR khác/chữ được bảo vệ. Vẫn có đệm 10px theo chiều cao font cho khung được nới.

Số dòng lấy từ dấu xuống dòng OCR và các hàng box; cache cũ đã gộp dòng bằng dấu cách thì phải ước lượng từ hình dạng hộp và lượng chữ. Đây là ưu tiên hình học, không đảm bảo khôi phục chính xác mọi dòng gốc. Chữ/đoạn dịch quá ngắn có thể cần ít dòng hơn nguồn. Không thay thuật toán OCR hoặc bản dịch trong cache.

EXE mới `dist/ImageTranslatorVN-20261117T154114722381Z/ImageTranslatorVN-20261117T154114722381Z.exe`. Giữ `_internal`, đóng EXE cũ trước khi dùng; `run_source.bat` cũng dùng source mới. `run.bat` vẫn có thể mở EXE baseline. 146 test liên quan PASS, 1 SKIP; EXE replay 5 fixture cấu trúc PASS, GUI offscreen và OCR+Argos E2E thật trên ảnh tổng hợp PASS. [Báo cáo](SOURCE_STRUCTURE_LAYOUT_20261117.md).

## Xóa watermark xám và khung hai dòng — 17/11/2026

Renderer tự thử nới chiều cao để giữ cỡ chữ lớn hơn trước khi thu nhỏ. Khung hai dòng dùng ascent + descent của font, cộng viền chữ mỗi dòng, khoảng cách dòng và 10 px đệm; không lấy đơn giản 2 × font size. Với Noto Sans size 10, stroke 1, line spacing hiệu dụng 2, chiều cao dự phòng là 44 px. Phải đủ chiều ngang để xuống đúng hai dòng; giới hạn mép ảnh, alpha và các vùng OCR/chữ cần giữ vẫn áp dụng. Nếu không đủ chỗ, thử bố trí cũ rồi báo lỗi an toàn, không bỏ từ.

Bộ xóa chữ bổ sung nhận diện nét xám viền tối theo tương phản cục bộ. Chữ không được OCR phát hiện vẫn có thể còn trên ảnh; xóa chữ không đồng nghĩa phục dựng nền hoàn hảo. Source dùng `run_source.bat`, EXE dùng bản mới ghi trong [báo cáo](ERASE_TWO_LINES_20261117.md); EXE đã mở không tự cập nhật.

## ToonCN qua Chrome cá nhân

ToonCN đã nối adapter/GUI và tải mẫu thật: truyện 为民服务App có32chương đang
hiển thị, chương1 có316URL ảnh, đã tải3JPEG720×800 hợp lệ. Đây là nghiệm thu
mẫu, chưa tải đủ chương hoặc chạy dịch ToonCN thật trong QA.

Reload ToonCN Bridge để nạp mã cuối (không thêm quyền), mở lại source bằng
`run_source.bat`, vào Link truyện online → bật **ToonCN: BẬT**. Dán URL truyện
→ Phân tích link → chọn chương → Phân tích chương đã chọn → Tải và dịch.
URL chương có thể dán trực tiếp. Không phải bấm Gửi trang từng lần; không cần
profile QA, CDP hoặc copy DOM/cookie. Chọn provider dịch như trước, không tự đổi.
Tắt ToonCN để dừng kết nối, mặc định TẮT sau mở lại ứng dụng.

Chrome phải còn phiên truy cập hợp lệ; nếu xuất hiện challenge, bạn tự xác minh.
Kết nối chỉ đọc/tải trang ToonCN ứng dụng yêu cầu, không tự tải toàn bộ truyện.
Xem [quyền, giới hạn, cách cài/gỡ](../extensions/tooncn_bridge/README.md).

## Chương5 đã có đủ ảnh Batch và Whole, 09/11/2026

Batch đã hoàn tất109ảnh tại
`output/stage3g-chapter5-20261109T105339Z-corrected-batch/rendered/`.
Whole đủ109ảnh tại
`output/stage3g-chapter5-20261109T105339Z-corrected-whole/rendered/`.
Mỗi chế độ có93vùng dịch trên51trang;58trang không có vùng OCR cần dịch,
không phải fallback lỗi. Mở các thư mục này để đọc, không cần chạy dịch lại.

Batch AGY hiện có ngân sách CLI300giây; wrapper thêm15giây để nhận kết quả
kết thúc/cleanup. Có thể chỉnh10–300giây trong Cài đặt. Whole vẫn600giây.
Không tự retry sau timeout; init/input DONE không có nghĩa dịch xong. Giữ
model, chọn chế độ Batch hoặc Toàn chương trên cửa sổ chính như trước; Whole
vẫn yêu cầu xác nhận riêng. Mở ứng dụng bằng `run_source.bat`.
Đợt QA đã dùng hết6/6lượt; Codex không gửi thêm yêu cầu.

## AGY sau sửa guard, 09/11/2026

Phần dưới là lịch sử lượt nghiệm thu trước khi sửa timeout.

Chọn AGY Batch hoặc AGY Toàn chương từ dropdown chính như trước; Offline
vẫn là mặc định. Đã tắt hook hiện có bằng enabled=false sau backup bảo vệ;
không cần xóa/đổi tên hooks.json hoặc thay tài khoản. Nếu bật lại hook hoặc
thêm plugin/MCP, ứng dụng vẫn có thể chặn vì chính sách an toàn.

Live QA chương5 mới chỉ hoàn tất59/109ảnh Batch,44vùng dịch;35ảnh trong số
đó không có vùng cần dịch. Có thể đọc phần này tại
`output/stage3g-chapter5-20261109T105339Z-corrected-batch/rendered/`.
Không coi phần Batch này là chương đầy đủ. Whole đã được người dùng cho phép
riêng và hoàn tất109ảnh tại
`output/stage3g-chapter5-20261109T105339Z-corrected-whole/rendered/`.
Batch tiếp TIMEOUT; không bấm chạy lại liên tiếp khi chưa có quyết định xử lý.
Xem [báo cáo chương5](AGY_CHAPTER5_ACCEPTANCE_REPORT.md) trước nghiệm thu tiếp.

## Stage3J — chủ động dịch lại từ đầu (chưa kiểm thử)

1. Mở source bằng `run_source.bat` (Codex không chạy). Chọn AGY Batch hoặc
   AGY Toàn chương, chọn đúng một chương theo luồng nguồn hiện có.
2. Trong **Thêm → Dịch lại toàn bộ chương (AGY)…**, đọc xác nhận: lượt mới,
   không tiếp job cũ, không dùng bản dịch AGY cũ, giữ kết quả cũ và có thể tốn
   quota. Hủy thì không chuẩn bị/dịch. Không tự chuyển provider.
3. Batch sau xác nhận kiểm tra/dùng ảnh cache hợp lệ, chuẩn bị cache/staging/
   output mới. Khi thiếu ảnh vẫn phải qua download/access gate; không vượt hạn
   chế nguồn. Guard AGY không an toàn thì pause một lần, không tạo Origin hàng
   loạt. Không tự retry. OCR hợp lệ có thể reuse theo hash; MT cũ không reuse.
4. Whole mở cửa sổ với nguồn đã chọn, tạo workspace mới rồi OCR. Sau thống kê,
   **Xác nhận dịch bằng AGY…** là consent gửi riêng bắt buộc. Một invocation,
   không chia batch/retry/fallback. Trong cửa sổ Whole, nút **Dịch lại toàn bộ
   chương (lượt mới)…** cũng tạo lượt riêng sau xác nhận; không cần nút trùng.
5. Xem lỗi/mã/attempt trong banner hoặc trạng thái Whole. Dữ liệu pending giữ
   lại; nút đóng banner không resume. **Mở kết quả** trỏ kết quả lượt mới.
   Batch mới resume qua journal/cache riêng của nó bằng luồng Tiếp tục hiện có;
   không chọn lại journal timeout59done hoặc109Origin. Chỉ xử lý khi tự bấm.

Không cần khôi phục hai job lịch sử của276880 để dùng thao tác này. Các file
và receipt cũ giữ nguyên. Lượt Batch mới ở output/stage3j-batch-…/published;
Whole vẫn ở output/stage3g-…/rendered. Không gọi lượt cache-only là dịch mới:
Batch có ID/context mới và Whole có DB/receipt riêng, nên không dùng MT AGY cũ.

Log lỗi được lưu tự động, không checkbox, không dashboard. Raw stdout/stderr
nếu nhận được chỉ lưu **mã hóa Windows DPAPI**, không plaintext hoặc tự mở.
Chỉ lỗi mới có bundle trong logs/diagnostics/agy_errors/<attempt_id>/; success
không tạo thêm bundle. metadata.json/outcome.json không chứa OCR/prompt hoặc
key; artifact *.raw.dpapi có thể chứa nội dung nhạy cảm khi giải mã. Không
commit/upload/gửi file đó. Khi cần điều tra, chủ động yêu cầu Codex đọc metadata
trước; việc đọc/giải mã raw cần yêu cầu riêng. Không gọi lại AGY chỉ để lấy log.

Stage3J chỉ được kiểm tra tĩnh, **chưa chạy test/GUI/AGY hoặc DPAPI/DACL thật**.
Hooks/MCP chưa an toàn vẫn bị chặn; Stage này không tự sửa cấu hình đó.

## Stage3I — đọc lỗi AGY và ảnh Origin

`AGY_AUTOMATIC_EXTENSIONS` là chặn cấu hình hooks/MCP cục bộ, không phải bằng
chứng quota/model/numeric lỗi. Không tắt guard để tiếp tục. Kiểm tra file cấu
hình cấp người dùng theo [Troubleshooting](TROUBLESHOOTING.md), không gửi file
thô/command/credential ra ngoài. Nếu chưa xác minh được an toàn, giữ blocked.

Whole có thể đã chốt ngân sách một lần dù guard chặn trước CLI. Không sửa
`agy_attempt_used`; mở lại/tiếp tục không cho phép gọi lại workspace đó. Chỉ
sau xử lý cấu hình hợp lệ, người dùng mới cân nhắc lượt mới với xác nhận mới.

109/109 output,0dịch hoàn chỉnh,109Origin là đủ ảnh gốc dự phòng, **không phải
dịch thành công**. Với chapter276880, đây là lượt mới độc lập;59output cũ và
44cache receipts còn nguyên nhưng manifest hiện đang chỉ sang lượt mới.
Đừng resume để nhập nhầm hai lượt hoặc sửa journal bằng tay. Xem
[báo cáo Stage3I](STAGE3I_AGY_BLOCK_AND_ORIGIN_FORENSIC.md) trước khi yêu cầu
phục hồi riêng. Codex không chạy lại chương, sửa config hoặc kiểm thử ở lượt này.

## Stage3H — Toàn chương từ nguồn đang chọn (chưa kiểm thử)

1. Chạy `run_source.bat` để mở source mới; EXE cũ không có thay đổi này.
2. Trong ô **Dịch**, chọn **AI Gemini AGY — Toàn chương (1 lần)**. Offline
   vẫn là mặc định của ứng dụng; chọn Whole không chạy dịch.
3. Link truyện: phân tích link, chọn đúng **một chương** trong bảng, phân tích
   chương nếu cần xác minh điều kiện tải, rồi bấm **Chuẩn bị toàn chương**.
   Ảnh đơn/thư mục: dùng nguồn đã chọn rồi bấm cùng nút đó. Không phải chọn
   lại provider hoặc duyệt lại thư mục trong cửa sổ mới.
4. Ứng dụng kiểm tra ảnh cache và đọc chữ trong worker. Nếu chưa có cache,
   thao tác chuẩn bị có thể tải ảnh khi adapter/access/download gate cho phép.
   Cache đang dở hoặc hash sai thì dừng để xem lại, không tự tải bù vào cache cũ.
5. Khi hiện đủ số trang, vùng và ký tự, bấm **Xác nhận dịch bằng AGY…**.
   Đọc hộp xác nhận; **Hủy** không gửi AGY, **Xác nhận dịch bằng AGY** mới
   cho phép một invocation. Không chia batch, retry hoặc tự fallback.
6. **Hủy** khi đang xử lý yêu cầu dừng tại checkpoint an toàn. **Tiếp tục**
   chỉ kiểm tra/đọc chữ/render dữ liệu đã lưu; nếu chưa có bản dịch thì cần
   nút xác nhận riêng. Lượt đã chốt ngân sách AGY không tự gửi lại.
7. **Mở thư mục kết quả** trong cửa sổ Whole, hoặc **Mở kết quả** ở nguồn
   ban đầu sau khi đóng cửa sổ. Kết quả ở `output/stage3g-…/rendered`, tách
   khỏi thư mục output và tổng kết Batch cũ. Không đổi journal Batch thành Whole.
8. Sau khi mở lại ứng dụng, chọn lại đúng nguồn và Whole, bấm Chuẩn bị. Nếu
   tìm được lượt Whole đã lưu, cửa sổ chỉ nạp thông tin; bấm Tiếp tục để xử lý.
   Nếu muốn một lượt độc lập khác, dùng **Chuẩn bị lượt mới / Đọc chữ** rồi
   xác nhận riêng; lượt đó có thể tiêu thụ quota mới.

Mỗi lượt chỉ gắn một chương, không gộp nhiều chương đang chọn. Chuyển sang
Whole khi Batch đang pending sẽ chuẩn bị **toàn bộ chương trong output riêng**,
không chỉ dịch tiếp phần pending. Giữ Batch nếu muốn tiếp phần pending theo
receipt Batch. Menu nâng cao: **Công cụ → Whole Chapter Translation (nâng cao)…**
vẫn có Argos/AGY và nguồn thủ công. Chưa có nghiệm thu GUI/runtime cho Stage3H.

## Stage3G — người dùng tự nghiệm thu AGY

Chức năng mới **chưa chạy test**. Mở `run_source.bat` → menu Whole Chapter
Translation → chọn Argos Offline hoặc AGY CLI. AGY: chọn ảnh local, bấm
OCR/tạo manifest mới, xem số trang/vùng/ký tự, rồi bấm Xác nhận dịch bằng AGY…
và xác nhận trong hộp thoại. Có thể tiêu thụ quota. Hủy hộp thoại không gửi.
Chỉ một invocation dịch toàn chương; không chia theo24/60/3.000 và không
chờ5–10giây. Không tự gọi CLI khi OCR xong, mở journal hoặc bấm Tiếp tục.

Nếu đã có response/accepted hợp lệ, Tiếp tục chỉ validation/render phần còn
thiếu. Nếu ngân sách AGY đã chốt nhưng thiếu response, workspace bị chặn,
không gửi lại; giữ journal để xem lỗi trước khi chủ động tạo QA mới. Timeout
không chứng minh chưa tiêu thụ quota. Không sửa cờ/hash để ép retry.

Batch AGY ở ba tab chính độc lập: tối đa24trang có chữ/60vùng/3.000ký tự nguồn,
flush ở ngưỡng đầu tiên; không phải lúc nào cũng24trang. Countdown5–10giây chỉ
trước lần dịch AGY thật kế tiếp. Hủy trong lúc chờ không gửi tiếp; cache-only
không chờ. Gemini API giữ16trang và không pacing; Argos không pacing.

Whole workspace mới ở output/stage3g-…; không chuyển journal Argos Stage3F sang
AGY bằng cách thay translator. Provider cửa sổ chính/default Offline không đổi.
Chi tiết giới hạn stdin/argv/output, cách tự kiểm tra GUI và các điểm chưa xác
minh: [báo cáo Stage3G](STAGE3G_AGY_WHOLE_CHAPTER_IMPLEMENTATION.md).
Các mục Stage3F/3D bên dưới mô tả lịch sử trước bổ sung này.

## Whole Chapter Translation — thử nghiệm Stage3F

1. Khi không có job đang chạy, mở **Whole Chapter Translation (thử nghiệm)…**
   trên thanh menu. Chế độ này tách khỏi batch và lựa chọn provider của cửa sổ chính.
2. Chọn thư mục ảnh chương đã có trên đĩa. Không nhập URL ở cửa sổ này; không
   tải lại ảnh/model. Có thể đọc nguồn có sẵn, nhưng nên bắt đầu bằng ảnh QA.
3. Muốn dịch, tích **Cho phép dịch Argos phần còn thiếu trong lượt bấm này** rồi
   bấm **Chạy QA mới**. Nếu không tích, ứng dụng chỉ OCR/lưu manifest và chờ.
4. Theo dõi OCR → TRANSLATION → RENDER. Một worker xử lý lần lượt từng trang;
   Argos dịch từng vùng nội bộ, không phải một request dịch AI toàn chương.
5. Kết quả riêng ở `output/stage3f-<timestamp>-<id>/rendered`. Cùng thư mục QA có
   `chapter-journal.json`, `chapter-ocr-manifest.json`, bản dịch đã xác nhận,
   SQLite QA và receipt render. Manifest chứa văn bản OCR cục bộ; không chia sẻ
   thư mục QA nếu chưa rà quyền riêng tư. Không commit artifacts này vào Git.
6. **Hủy** dừng tại checkpoint an toàn. Giữ nguyên cả thư mục QA, không xóa
   journal/cache/receipt để ép chạy lại. Đóng khi worker đã dừng.
7. Sau khi mở lại ứng dụng, vào cửa sổ thử nghiệm → **Mở journal QA…** → chọn
   `chapter-journal.json`. Thao tác này chỉ nạp cấu hình. Nếu còn thiếu bản dịch,
   kiểm tra lại rồi tích cho phép; bấm **Tiếp tục QA**. Không tích thì không dịch
   thêm; bản dịch đã xác nhận vẫn có thể được dùng để render phần còn thiếu.
8. Ảnh đã xuất có hash/receipt hợp lệ được bỏ qua. Nguồn, manifest, bản dịch hoặc
   receipt thay đổi sẽ bị chặn; không ghi đè ảnh thành công để che lỗi.

Giới hạn thử nghiệm: tối đa500trang/10.000vùng/1.000.000ký tự; JSON16MB. Không
có whole-chapter AGY/Gemini/MyMemory thật, không tự chuyển provider hoặc retry.
Muốn thử AGY sau này cần adapter/giao thức được nghiệm thu riêng; không đổi
`mode` hoặc chạy CLI thủ công với dữ liệu production để ép chế độ QA gọi mạng.

QA tổng hợp có thể chạy bằng Python dự án:

```powershell
.venv\Scripts\python.exe -m qa.validate_whole_chapter --case mock120
.venv\Scripts\python.exe -m qa.validate_whole_chapter --case offline
```

Lệnh thứ hai dùng PaddleOCR/Argos đã cài trên3ảnh tổng hợp. Không có model sẽ
báo blocked, không tự tải. Cả hai lệnh chặn network và tạo thư mục QA mới.

## Stage3D.2 — luồng chọn và phân tích chương

1. Tab Link truyện: nhập URL, bấm **Phân tích link** hoặc chủ động nhấn Enter.
   Chỉ nhập URL không tự gọi website; Enter cũng không bắt đầu tải/dịch.
2. Danh sách chương ở ngay dưới metadata. Chọn chương, hoặc Chọn tất cả/Bỏ chọn
   tất cả. Quyền truy cập/số ảnh/điều kiện tải vẫn có trong tooltip và nâng cao.
3. Bấm **Phân tích chương đã chọn** ngay trên bảng. Không cần mở Tùy chọn
   nguồn/cache. Mỗi lượt tối đa10chương như giới hạn worker cũ; nếu chọn hơn,
   nút giải thích lý do disabled. Việc phân tích giữ selection/thứ tự, không
   tải file ảnh, không dịch và vẫn qua access gate của adapter.
4. Sau khi điều kiện tải hợp lệ, chủ động **Tải và dịch** dưới bảng. Tạm dừng/
   Tiếp tục từ cache/Hủy/Mở kết quả giữ hành vi cũ. Resume chỉ bật khi có mô tả
   checkpoint của chương hiện tại; worker vẫn xác minh đầy đủ trước xử lý.
5. Thư mục xuất/cache/chi tiết kỹ thuật nằm dưới phần chính, có thể mở rộng.
   Menu Thêm chứa khôi phục job đã lưu và retry. Cửa sổ nhỏ/high DPI có vùng cuộn.

Thông báo lỗi mặc định chỉ có tiêu đề/mã/hướng xử lý ngắn. Bấm **Chi tiết** để
xem nguyên nhân, bằng chứng request, provider/model/trang và nhật ký đã lọc.
× chỉ ẩn thông báo; không resume hay đổi provider. Lỗi đã lưu được ghi rõ là
lịch sử, không được coi là request mới trong phiên hiện tại.

Với Gemini API: đủ Free tier/key presence chỉ tạo `READY_UNVERIFIED` cục bộ.
`ACCESS_DENIED` không tự chứng minh key sai hoặc phải bật billing. Chỉ banner có
metadata RESPONSE_RECEIVED + status403 mới nói HTTP403. NOT_ATTEMPTED là chưa
gọi HTTP trong attempt đó; ATTEMPT_STARTED chưa chứng minh đến Google; UNKNOWN
là chưa đủ bằng chứng. Không tạo key mới, đổi model hoặc bật billing chỉ vì
thông báo chung. Lỗi **Nguồn truyện từ chối truy cập** là từ website nguồn,
không phải Gemini. Giữ nguyên các hướng dẫn thiết lập bên dưới.

## Stage3D.1 — giao diện gọn và preflight

Nếu app đang mở từ trước cập nhật, đóng an toàn và mở lại `run_source.bat` để
nạp GUI mới; EXE cũ chưa chứa hotfix. Công việc đã lưu có thể khôi phục qua Thêm,
không tự tiếp tục khi mở ứng dụng.

- Thanh trên dùng chung ba tab: OCR → phương thức dịch → model/provider → Cài đặt.
  Provider Online/Offline phụ và ô đồng ý Auto Fallback nằm trong Cài đặt; chỉ
  đổi layout không đổi phương thức hoặc tự bật gửi Online.
- Tab Link truyện: nhập URL và Phân tích link chỉ discovery, không tự tải/dịch.
  Bấm **Thư mục xuất** để xem/đổi đường dẫn. **Tùy chọn nguồn/cache** chứa giữ
  cache, thử lại phân tích, phân tích ảnh và cột nâng cao.
- Bảng chương còn Chọn/Thứ tự/Tên chương/Trạng thái. Hover tên chương hoặc mở
  tùy chọn để đọc truy cập/số URL ảnh/điều kiện tải; không mất dữ liệu hoặc đổi
  thứ tự xử lý. Metadata vẫn hiển thị số URL ảnh, thông tin đầy đủ ở tooltip.
- Các nút chính: Tải và dịch, Tạm dừng, Tiếp tục từ cache, Hủy, Mở kết quả.
  **Thêm** chứa khôi phục công việc đã lưu, retry lỗi và trang cần xem lại/log.
  Ở tab thư mục, menu Thêm cũng có Mô hình cục bộ. Nội dung dài dùng vùng cuộn,
  không cần maximize; ở scaling150% có thể cần cuộn dọc.

Nếu thấy **Cần hoàn tất thiết lập Gemini API / FREE_TIER_UNCONFIRMED**:

1. Bấm **Mở Cài đặt Gemini API** trong thông báo hoặc Cài đặt trên thanh chung.
2. Dùng liên kết Google AI Studio để **tự kiểm tra** project của key đang dùng
   là Free tier và không gắn billing. Ứng dụng không xác minh billing hoặc key.
3. Chỉ khi đã kiểm tra đúng, tự tích **Đã kiểm tra project Free tier, không gắn
   billing** và bấm OK. Ứng dụng không tự tích ô này hoặc mở billing.
4. Chủ động **Tiếp tục từ cache** nếu đang có job pending, hoặc Bắt đầu/Tải và
   dịch nếu chưa bắt đầu. Nếu vừa mở lại ứng dụng, dùng **Thêm → Khôi phục công
   việc đã lưu**, sau khi đã chọn phương thức/cài đặt mong muốn. Receipt output
   thành công được xác minh và giữ nguyên. Không tự sửa journal hoặc xóa cache.

`API_KEY_MISSING` là chưa có GEMINI_API_KEY; thiết lập biến môi trường Windows
rồi mở lại ứng dụng. `READY_UNVERIFIED` chỉ xác nhận đủ cấu hình cục bộ, không
chứng minh key hợp lệ hoặc model2.5Flash được cấp. Chưa có request API thật trong
nghiệm thu Stage3D.1. Không tự chuyển model/provider nếu bước API sau này bị từ chối.

Thông báo phân biệt thiếu thiết lập, người dùng Pause và lỗi provider. Chỉ khi
có bằng chứng tại luồng chặn mới ghi request chưa gửi, với phạm vi thao tác/batch
hiện tại; không suy rộng cho lịch sử. **Chi tiết / Nhật ký** mở lịch sử đã lọc
(mã/provider/giờ/trang nếu có), không hiển thị key, raw response hoặc OCR.
× chỉ ẩn thông báo; không resume. Sửa thiết lập sẽ ẩn cảnh báo cấu hình cũ nhưng
giữ lịch sử/pending, không tự chạy. AGY Unexpected tool use là guard từ chối,
không phải bằng chứng quota hay tool invocation thực sự.

## Stage3D — chọn Gemini API chính thức

1. Dùng bản source qua `run_source.bat`. Bốn EXE cũ chưa chứa Stage3D.
2. Cung cấp `GEMINI_API_KEY` qua biến môi trường Windows rồi mở lại ứng dụng.
   Không nhập key vào URL, glossary, config, log hoặc Git. Ứng dụng chỉ hiển thị
   đã có/chưa có key; trạng thái này chưa xác minh key trên mạng.
3. Tại AI Studio, kiểm tra project của key là **Free tier, không gắn billing**.
   Mở Cài đặt, tích xác nhận Free tier chỉ khi điều đó đúng. Kiểm tra lại khi đổi
   key/project hoặc billing. Ứng dụng không thể xác minh billing bằng key; xác
   nhận này không biến key Paid thành Free. Không dùng key Paid cho chế độ này.
4. Chọn **AI Gemini API** ở phương thức dịch chung cho cả ba tab. Offline vẫn là
   mặc định của cấu hình mới; ứng dụng không tự đổi lựa chọn đã lưu của bạn.
5. Bấm Bắt đầu/Tải và dịch hoặc Tiếp tục theo nguồn hiện tại. Dán URL/phân tích
   link/mở ứng dụng không tự gửi OCR tới Gemini. Chỉ text OCR/context được gửi,
   không ảnh, DB hoặc đường dẫn. Dữ liệu Free tier có thể được Google dùng cải
   thiện sản phẩm; không dùng với nội dung nhạy cảm.

Model Stage3D là `gemini-2.5-flash`; Google hạn chế quyền truy cập 2.5 theo lịch sử
dự án. Nếu model không khả dụng, ứng dụng báo MODEL_UNAVAILABLE; không tự đổi
sang model khác. Chưa chạy QA API thật; không bảo đảm key/project hiện tại dùng
được model chỉ từ kết quả mock.

Batch dùng cấu hình chung **AGY / API** trong Cài đặt: mặc định3.000ký tự,
60vùng; từ Stage3G AGY tối đa24trang có chữ, API giữ16. AGY có trần cứng3.000
ký tự nguồn dù mục tiêu cấu hình cao hơn; context tối đa8vùng/1.600ký tự JSON đã qua guard,
có thể tắt. Numeric/glossary guard giữ nguyên. Qua guard không chứng minh đúng
nghĩa; cách viết ngày đổi thứ tự số vẫn có thể bị từ chối như trước.

UI hiển thị model, key presence và token input/output/total khi response cung cấp;
`?` là không có dữ liệu. Giới hạn64request/phiên là budget cục bộ, không phải
quota Google. Quota/RPM/TPM/RPD thực tế xem AI Studio; không bịa số lượt còn lại.

Quota/rate/auth/timeout/JSON lỗi làm tạm dừng, có thông báo × và diagnostic của
job. Đóng × chỉ ẩn thông báo. Không tự retry hoặc đổi provider. Bạn có thể chọn
Offline/MyMemory/AGY rồi Tiếp tục phần pending; receipt output thành công được
giữ, OCR cache tái sử dụng nếu recipe/source không đổi, cache dịch tách provider.
Không sửa journal bằng tay. Không chạy lại trang111/chương production để thử API.

## Stage3C.1 — đọc diagnostic AGY an toàn

Khi AGY bị từ chối, mở thư mục diagnostic của job, xem record mới trong
`errors.jsonl`, nhóm `agy_protocol`: classification, parser_error_code/reason,
guard_decision, event_type, path/type nghi vấn, batch/page/region/character count.
Classification chỉ là quan sát; guard_decision là verdict giao thức cũ, chưa
thay numeric/glossary validation. VALID_TRANSLATION_RESPONSE không bảo đảm đúng nghĩa.

Tool metadata chưa rõ sẽ UNKNOWN; khai báo kiểu có cấu trúc có thể được gắn
TOOL_METADATA_ONLY nhưng **vẫn bị từ chối như trước**. Không tự nới guard/đổi
provider/retry. Không coi ACTUAL_TOOL_REQUEST là bằng chứng công cụ đã thực thi.
Thông báo UI chung vẫn như Stage3C; dùng diagnostic để biết lý do cụ thể.

Các record mới có agy_protocol không lưu OCR/target/path/raw exception hoặc
raw stdout/stderr, kể cả bật diagnostic văn bản. Argos/MyMemory giữ chính sách
diagnostic cũ. Log lịch sử không bị xóa/scrub: khi chia sẻ chỉ trích nhóm metadata
đã lọc của record mới và mã lỗi, không gửi toàn bộ log hoặc credential.

## Khi Kuaikan dừng ở IMAGE_LIST_READY (08/11/2026)

`Phân tích ảnh chương` chỉ tìm URL ảnh, không tải bitmap. Sau khi phân tích,
giữ chương được chọn và bấm **Tải và dịch** nếu nút đã bật. Khi đó worker mới
tải/cache ảnh và đưa vào pipeline dịch. Tiến độ 0% trước bước này là bình thường.

Xem cột **Điều kiện tải**: `ALLOWED_BY_USER_POLICY` cho phép theo cấu hình chủ
ứng dụng dù **quyền nội dung** còn UNKNOWN; đây không phải giấy phép chính thức.
`DOWNLOAD_UNKNOWN` là quyết định khác: chưa đủ điều kiện tải, nút bị tắt và lý
do nằm dưới bảng/tooltip. Không bỏ qua UNKNOWN về truy cập, VIP hoặc hạn chế.
Nếu nút đang bật nhưng bấm không chạy, cần lưu trạng thái sau khi bấm và lỗi
cụ thể; không chỉ chụp dòng IMAGE_LIST_READY trước khi bấm.

## AI Gemini AGY — trạng thái Stage3B

Lượt đầu lỗi giao thức INVALID_RESPONSE; lượt bổ sung được duyệt đã OCR→AGY→ảnh
PASS trên fixture tổng hợp3vùng, chưa nghiệmthu wholechapter/truyện phức tạp.
Không cần restart hoặc đăng nhập lại vì thiếu PATH trong phiên Codex cũ: app tìm
AGY.exe trong PATH/LocalAppData; Cài đặt cho phép nhập executable đã cài nếu cần.

Khu vực dịch chung3tab có **AI Gemini AGY**. Settings hiện có thêm model slug
Gemini,timeout vàmaxrequests/job. AGY dùng phiên account sẵn có, không nhập API
key. Khi bấm Bắt đầu mới gửi OCR theo batchID; không gửi ảnh/DB trong prompt,
không cấp file/shell/web/MCP, không dùng thêmcredits hoặc tự đổi phương thức.
CLI tự quản lý auth/conversation/metadata riêng theo thiết lập Google của bạn.

Quota/rate/auth/protocol/timeout sẽ dừng dispatch. × chỉ ẩn thông báo; sau khi
khắc phục có thể chọn phương thức rồi Tiếp tục pending trong cùng phiên; output
đã hoàn tất giữ receipt. Không dùng việc đổi provider rồi chạy cảfolder để giả
resume sau restart; giới hạn Stage3A/3C vẫn còn. Không retry111 từ thao tác QA.

Nếu AGY có hooks/MCP tự động không rỗng, ứng dụng từ chối trước khi gửi prompt,
không tự sửa cấu hình AGY. Không bật skip-permissions để vượt qua. Xem
STAGE3B_AGY_TRANSLATION_REPORT.md; hai lượtQA đã được dùng, chạy QA thật thêm
phải được duyệt riêng. Không tự retry111 hoặc đổi numeric guard khi AGY trả ngày
theo cách viết khác; xem diagnostic và chọn phương thức tiếp tục nếu cần.

## Online Free — Stage3A (bản source)

1. Chạy run_source.bat; chọn nguồn ảnh, output và OCR như trước.
2. Chọn **Online Free**, provider **MyMemory** ở khu vực OCR/dịch chung3tab.
   Đây là thao tác cho phép gửi text OCR của job tới MyMemory; ảnh ở trên máy.
   Dịch vụ có thể lưu/chia sẻ text với đối tácMT. Không dùng cho text bí mật.
3. Bấm Bắt đầu/Tải và dịch sau khi chọn đúng ảnh/chương. Dán URL hay phân tích
   chương không tự gửi OCR. Chỉ chương được chọn mới xử lý; không tự tải model.
4. MyMemory ẩn danh miễn phí5.000ký tự/ngày; app chia nhỏ theo giới hạn byte,
   giãn request. Không hiện số lượt còn lại vì không có số liệu đáng tin.
5. Khi QUOTA_EXCEEDED/RATE_LIMITED/AUTH_REQUIRED: công việc dừng an toàn, giữ
   ảnh/output/checkpoint. × chỉ đóng notice, không resume hoặc đổi phương thức.
6. Trong cùng phiên, có thể chọn Offline hoặc giữ Online Free rồi bấm Tiếp tục.
   Chỉ phần chưa hoàn tất chạy; đổi phương thức tạo recipe mới, kết quả trước đó
   giữ receipt riêng. URL nhiều chương: resume chương đang dở từ cache; những
   chương chưa bắt đầu phải chọn/bắt đầu sau, không tự tải tiếp.

Sau khi đóng app, pending UI cho thao tác đổi provider chưa được khôi phục tự
động. Cùng recipe có thể khôi phục/bỏ qua thành công theo checkpoint/hash;
**không đổi provider rồi chạy cảfolder nếu chỉ muốn retry pending**. Giữ cache và
manifest để bổ sung cross-restart resume ở Stage3C. Không sửa checkpoint bằng tay.

Numeric guard giữ nguyên: bản dịch ngày hợp nghĩa có thể đổi thứ tự token số
và bị reject. Đọc diagnostic/Trang cần xem lại; fallback không được gọi là dịch
thành công. Stage3A không tự retry trang111 hoặc dùng handler ngày QA.

LibreTranslate custom cũ chỉ dùng khi bạn có endpoint tựhost/miễn phí được phép;
không coi libretranslate.com hoặc mọi mirror là miễn phí. Không có Gemini ở Stage3A.
Chi tiết: STAGE3A_ONLINE_FREE_TRANSLATION_REPORT.md. Chưa build EXE mới.

## Stage3 — kết quả nghiên cứu, chưa đổi cách dịch

Benchmark150 mẫu có0 bản dịch tham chiếu được người rà soát độc lập. Những
thử nghiệm ở `qa/` **chưa có trong GUI**, không đổi Argos/default/numeric guard
và không tự cài/tải model. App/source/EXE chạy như Stage2; chương274872 vẫn có
120 output,119 hoàn tất pipeline và1 ảnh gốc dự phòng111 cần xem lại.

Không đổi length_penalty sang1.0 theo hai ví dụ Name đẹp hơn: thử nghiệm có
thêm số ngoài nguồn ở holdout. Handler ngày QA tạo được `Từ ngày20/5 đến ngày30/5`
nhưng chưa đủ điều kiện dùng production. Không sửa cache/checkpoint hoặc bấm
Retry lặp lại để ép ảnh111 thành công; model/input hiện tại vẫn có thể sai như cũ.

Muốn hỗ trợ đánh giá ngữ nghĩa, mở
`logs/stage3-translation-quality-20261107T204426Z/human-reference-template.csv`:
xem source và ảnh, điền bản dịch/biến thể chấp nhận,người/ngày xác minh trước
khi xem `outputs-for-review.csv`. Bản dịch tham chiếu đang trống; output Argos
hoặc ứng viên không tự trở thành đáp án chuẩn. Chưa có form review online hay
quy trình tải dữ liệu lên dịch vụ bên ngoài.

OPUS-MT zh-vi,M2M100,NLLB chỉ được tra cứu nguồn/metadata; chưa tải trọng số,
chưa đo chất lượng trên máy. Việc thử model mới cần chấp thuận riêng. Báo cáo:
[STAGE3_TRANSLATION_QUALITY_REPORT.md](STAGE3_TRANSLATION_QUALITY_REPORT.md).

## Cập nhật Stage 2 — 08/11/2026

Chương274872 đã phục hồi đúng hai trang từ cache: **120/120 file**,119 ảnh hoàn
tất pipeline bình thường,1 ảnh gốc dự phòng,1 trang cần xem lại. Trang74 giữ
nguyên byte ảnh sau khi bỏ vùng OCR giả theo bằng chứng; **không có văn bản
cần dịch**, không gọi provider, không phải fallback. Trang111 vẫn sai bản dịch
ngày tháng, dùng `original/0111.jpg`, nằm trong needs_retry. Lần Retry tiếp theo
chỉ chọn trang111; không tự tải CDN. Bản dịch đúng cho trang111 chưa có.

Override OCR nằm ở `overrides/ocr_regions.json` cạnh source/data root, không ở
cache OCR. Mỗi mục có id/version, hash ảnh, text/polygon chính xác, action,
reason/evidence và `enabled`. Profile chỉ chứa vùng hoa văn/false positive đã
xác minh theo từng ảnh; ví dụ hoa văn tường OCR nhầm `福` trong Oracle Chap 17
ảnh 0161.
Tắt/thu hồi bằng `enabled=false`; đổi phiên bản khi sửa bằng chứng. Không dùng
profile để bỏ chữ khó dịch. Không có editor vùng OCR trong GUI ở Stage2.

Ngoài override theo hash/polygon, pipeline bỏ text của mọi vùng OCR có mask
riêng rỗng trước khi dịch/render. Artwork được giữ nguyên tại vùng đó; khi mask
có nét, vùng được xử lý bình thường. Quy tắc chung này thay cho danh sách hẹp
`福` và `3子`.

Hash/polygon không khớp gây diagnostic/fallback, không chọn vùng gần giống.
Locator tương đối chỉ định đúng ảnh để phát hiện hash bị đổi; không hardcode
tên0074 trong engine. Cùng hash vẫn phải khớp text/polygon. Cache OCR gốc không
sửa. Override được ghi receipt trong metadata, thay fingerprint riêng ảnh đó,
không đổi job ID hoặc fingerprint118 ảnh cũ. Thu hồi có hiệu lực ở lần xử lý
ảnh đó tiếp theo; không tự xóa output đã xuất hoặc tự đưa ảnh thành công vào
needs_retry. Nếu cần đánh giá lại ảnh đã xong sau khi sửa profile, dùng công cụ
phục hồi có phạm vi rõ hoặc job/thư mục mới; không ghi đè output cũ.

Khi không còn vùng cần dịch và giữ định dạng gốc, pipeline sao chép nguyên byte
nguồn vào **output hoàn tất bình thường**. Metadata `no_text_to_translate=true`
và cảnh báo nói rõ; khác với sao chép do lỗi `FALLBACK_ORIGINAL`. Tổng số hoàn
tất pipeline có thể gồm ảnh không có chữ, không phải số ảnh đã dịch văn bản.

Numeric guard hiện `literal-numbers-v2-signed`: giữ chặt dấu số, không tự chuẩn
hóa ngày hoặc thập phân. Dữ liệu signed legacy không được tin mù quáng; cache
có dấu dùng namespace v4. Không xóa cache v3 unsigned và không xử lý lại118
output cũ. Lỗi trang111 mới đã xác nhận pivot dịch sai, không phải lý do để tắt
validator. Xem [báo cáo Stage2](STAGE2_NUMERIC_OCR_RECOVERY_REPORT.md).

Stage2 chỉ có ở source hiện tại, dùng **run_source.bat**. EXE cũ và hướng dẫn
Stage1 dưới đây giữ nguyên; chưa có bản build mới, portable management hoặc
benchmark chất lượng Stage3.

## Chạy ứng dụng

Chạy **run_source.bat** để dùng source mới nhất trong môi trường đã cài.
Các launcher và bốn EXE cũ được giữ nguyên. EXE cũ chưa có diagnostic/fallback
Stage 1; chưa build EXE mới cho thay đổi này. Hướng dẫn setup máy phát triển
trong README và các báo cáo cài đặt vẫn áp dụng.

## Chọn nguồn

Batch thư mục ảnh có thể xuất ra thư mục riêng ngoài project, ví dụ
`D:\MangaTranslated` hoặc `E:\TruyenDaDich`. Chọn thư mục đích có quyền ghi;
không chọn chính nguồn/cha của nguồn, thư mục ứng dụng/cha của ứng dụng hoặc
khu vực mã/model/cache. Ảnh đơn và chương truyện cũng có thể xuất ngoài.
Workspace Whole Chapter thử nghiệm vẫn nội bộ trong `output/stage3g-*`.
Xem [hướng dẫn build EXE](EXPORT_AND_BUILD.md).

- **Ảnh đơn**: chọn ảnh, đọc danh sách, chọn thư mục kết quả rồi dịch ảnh đã có.
- **Thư mục ảnh**: chọn nguồn và đích riêng biệt, cấu hình quét thư mục con,
  OCR và Offline, rồi Bắt đầu dịch.
- **Link truyện online**: nhập URL topic/chương Kuaikan, Phân tích link, chọn
  chương cần xử lý rồi Tải và dịch. Dán/phân tích URL không tự tải ảnh.
  Chính sách hiện tại `default_allow_public` là lựa chọn của chủ ứng dụng,
  không phải website cấp phép. Nội dung khóa/hạn chế và chặn kỹ thuật vẫn dừng.

Pipeline truyện và ảnh đơn sử dụng Offline. Chế độ Online của tab thư mục
chỉ dùng khi bạn chủ động chọn; không tự bật Online để xử lý lỗi số.

## Model

Dùng **Quản lý mô hình AI** để xem model đã cài, kiểm tra hoặc chủ động tải
model được ứng dụng liệt kê. Không có model M2M100 cục bộ thì không coi engine
đó đã sẵn sàng. Không tải lại model đang hợp lệ. Job Offline không tự tải model.
Thiếu model hoặc runtime có thông báo rõ; Stage 4 về first-run/portable dependency
management **chưa thực hiện trong lượt Stage 1**.

## Tiến độ và trạng thái ảnh

Progress lấy từ tác vụ thật. Tạm dừng có hiệu lực tại checkpoint; hủy chờ tác vụ
đang chạy về checkpoint và giữ file đã hoàn thành.

| Trạng thái | Ý nghĩa |
|---|---|
| `TRANSLATED_SUCCESS` | Hoàn tất pipeline với các vùng chữ cần dịch đã qua kiểm tra; ảnh không có chữ cần dịch cũng có thể hoàn tất |
| `PARTIAL_TRANSLATION` | Dự phòng cho bản dịch một phần; Stage 1 chưa tự xuất dạng này |
| `FALLBACK_ORIGINAL` | Bản sao nguyên byte của ảnh nguồn hợp lệ, chưa phải bản dịch hoàn chỉnh |
| `FAILED_NO_OUTPUT` | Chưa có output hợp lệ, ví dụ ảnh hỏng/mất hoặc không ghi được file |

Stage 1 chọn cách bảo toàn toàn ảnh: nếu một vùng lỗi, không inpaint/chèn bản
dịch chưa hợp lệ vào ảnh xuất. Nếu render sau đó lỗi, bản dự phòng vẫn lấy từ
**nguồn**, không lấy ảnh đã xóa chữ dở. Không có thao tác sửa số tự động.

Với box OCR nằm trong panel thoại sáng, phẳng, trung tính, bước xóa bổ sung
làm sạch toàn box bên trong biên panel để giảm nét chữ cũ còn sót. Khi chữ dịch
cần rộng/cao hơn box OCR, layout có thể dùng thêm chỗ bên trong panel; các vùng
thoại khác trong cùng panel được giữ làn riêng. Cơ chế này không sửa texture
nền có hoa văn, nền màu hoặc chữ dính vào artwork. Hãy kiểm tra ảnh xem trước;
nếu không thể đặt trọn câu trong panel thì xử lý sẽ báo `LAYOUT_UNFIT`, không
cố vẽ chữ tràn sang cảnh.

Nếu câu dịch quá dài để vừa panel, layout có thể mở rộng khung tối đa 1,5 lần
chiều rộng và chiều cao panel, giới hạn trong ảnh và chia làn giữa các vùng chữ
kề nhau. Khung panel gốc vẫn được ưu tiên khi chứa đủ nội dung.

Chương đủ file nhưng còn ảnh dự phòng có trạng thái **COMPLETED_WITH_WARNINGS**,
không phải dịch thành công toàn chương. Tổng kết tách dịch hoàn chỉnh, dịch một
phần (hiện bằng 0), ảnh gốc, không output, bỏ qua checkpoint và cần xem lại.

Trong tab thư mục, file dự phòng có `.fallback-original` trong tên và giữ định
dạng nguồn. Trong output truyện, chúng ở `run_<job>/original/0001.jpg`…; ảnh dịch
ở `run_<job>/0001.jpg`… Thứ tự trang vẫn theo số trong manifest. Chưa có chế độ
gộp hai thư mục thành một trình đọc truyện. Sau retry, bản dự phòng cũ vẫn giữ
lại; manifest trỏ tới bản mới nếu dịch thành công. Không đếm số file trong cả
cây thư mục để suy ra số trang hiện hành: dùng manifest/tổng kết ứng dụng.

Ảnh thành công có checkpoint/hash hợp lệ luôn được giữ nguyên, kể cả config
cũ có `skip_success=false`. Ô bỏ qua thành công được khóa bật để biểu thị việc
bảo toàn này. Muốn tạo phiên bản khác, đổi thư mục xuất hoặc cấu hình ảnh/model;
không sửa/xóa file kết quả cũ để ép retry.

## Xem lỗi và diagnostic

Bấm **Trang cần xem lại / log** sau khi job xong. Danh sách có số trang, file,
giai đoạn, provider nếu biết, mã lỗi, loại output và đường dẫn diagnostic.
Chọn một dòng rồi **Mở thư mục log của dòng chọn**. Nút Mở kết quả mở thư mục
đích. Tab thư mục vẫn có xem trước bằng nhấp đúp hàng.

Diagnostic nằm ở `logs/diagnostics/<job_id>/errors.jsonl`. Lỗi download trước
khi có pipeline job dùng transfer job ID riêng; trường chưa xác định để trống,
không tự tạo tên ảnh hay raw target. Mã lỗi tham khảo
[TROUBLESHOOTING.md](TROUBLESHOOTING.md).

Mỗi job giới hạn 1.000 record/4 MB, văn bản tối đa 2.048 ký tự/trường, tối đa
100 numeric tokens. `truncated_fields` cho biết trường bị cắt. Nếu không ghi
được log, ảnh dự phòng vẫn được thử xuất, giao diện báo vấn đề diagnostic.
Record được flush/fsync; nếu mất điện để lại dòng cuối dở, file cũ giữ nguyên,
record mới sang file `errors-<id>.jsonl`. Không sửa dữ liệu lỗi cũ.

Trong **Cài đặt**, bỏ chọn “Lưu văn bản OCR/bản dịch bị lỗi…” để không ghi mới
source/target/numeric tokens vào diagnostic. Việc này không xóa log đã có,
không đổi job identity và không gửi log ra Internet. Hãy kiểm tra nội dung riêng
tư trước khi chia sẻ diagnostic. Lượt lỗi cũ không có raw target thì không thể
khôi phục lịch sử bằng cách giả định bản dịch của lượt mới là bản dịch cũ.

## Retry ảnh cần xem lại

- Tab thư mục: **Thử lại ảnh lỗi / chưa xong** chỉ gửi danh sách ảnh cần retry.
- Tab ảnh đơn/URL: **Thử lại…** dùng manifest và ảnh cache đã xác minh, chỉ gửi
  trang thiếu output/lỗi/fallback vào ProcessingManager. Không gọi HTTP hoặc
  tải CDN trong nhánh retry này. Trang thành công giữ nguyên.
- Cache thiếu/hỏng hoặc output bị sửa thì retry dừng rõ ràng, không tải lại,
  không ghi đè. Chương chưa từng tải/cache chưa thể dùng retry này; bắt đầu
  job nguồn tương ứng để lấy nguồn hợp lệ trước.
- Chỉ retry khi đã có cách khắc phục. Dịch lại cùng input/model có thể lặp lại
  lỗi cũ. Chưa có trình sửa OCR/bản dịch theo vùng trong Stage 1.

Hai trang thực tế `0074.jpg` và `0111.jpg` của chương 274872 **chưa chạy phục
hồi** trong Stage 1. Cơ chế override OCR và phân tích raw target thuộc Stage 2.

## EXE trên máy khác, sao lưu và giới hạn

Onedir phải được sao chép **cả thư mục**, không chỉ file EXE. Bản cũ có thể cần
model/tài nguyên và thư mục dữ liệu đi kèm đúng bố cục hiện tại; chưa nghiệm thu
Windows sạch hoặc đường dẫn dữ liệu `%LOCALAPPDATA%` mới. Không có
`PORTABLE_EXE_PASS`, không tự pip install hoặc tải DLL vào EXE.

Khi sao lưu, đóng job an toàn rồi giữ source, model, config, toàn bộ cache/SQLite
(cả WAL/SHM nếu có), manifest, output và log. Không chỉ chép hai ảnh lỗi: để
resume cần receipt và database đúng job. Không xóa ảnh nguồn hoặc cache của
chương còn fallback. Bản dịch Argos pivot vẫn có hạn chế ngữ nghĩa; kiểm tra
preview, đặc biệt tên riêng/ngày tháng. Công việc chất lượng dịch và portable
EXE là các stage sau, chưa thay model/provider mặc định ở Stage 1.

## Stage 3C — batch nhiều trang, đóng/mở và tiếp tục

1. Chọn phương thức ở cửa sổ chính. Offline/Argos vẫn mặc định, MyMemory dùng
   API từng request như trước. Chỉ AGY gom nhiều trang trong cùng chương/lượt.
2. Cài đặt → AGY ký tự mục tiêu/batch (mặc định3.000), vùng tối đa (60),
   timeout, số lượt tối đa/job và checkbox context. App có thể OCR trước vài
   trang, sau đó mới xuất; trạng thái batch ghi số trang/vùng/ký tự thực tế.
3. Batch cuối được gửi khi hết chương. Trang không có chữ giữ nguyên nội dung;
   hoàn tất pipeline không đồng nghĩa mọi trang đều có chữ được dịch.
4. Quota/rate/auth/protocol/timeout dừng gửi và giữ OCR/cache/output. × chỉ ẩn
   thông báo. Chọn phương thức khác nếu muốn rồi chủ động Tiếp tục; không tự đổi.
5. Sau khi mở lại: tab thư mục có nút Khôi phục công việc còn dở. Nút này chỉ
   nạp cấu hình/pending, chưa chạy provider. Chọn phương thức rồi Tiếp tục.
   Tab ảnh/URL có Tiếp tục công việc đã lưu (ưu tiên cache); chọn phương thức
   chung trước khi bấm. Chương đã cache được xác minh hash, không truy cập CDN.
   Chương còn chưa tải giữ nguyên lựa chọn cũ và cần kiểm tra access/policy mới
   trước khi tải. Không tự tải khi vừa mở app hoặc chỉ phân tích URL.
6. Output thành công được xác minh bitmap/hash/receipt, giữ recipe/provider cũ.
   Chỉ phần pending dùng phương thức vừa chọn. Không đổi OCR/font/glossary/
   cấu hình render trong cùng resume; nếu cần, tạo lượt mới ở output khác.
7. Lỗi số vẫn có thể xuất ảnh gốc fallback và cần retry. Không gọi đó là dịch
   thành công; không phục hồi trang111 production trong Stage3C.

Ngữ cảnh chỉ gồm tối đa8vùng dịch trước đã qua validation, không phải ground
truth hoặc quan hệ nhân vật đã xác nhận. Giới hạn1.600ký tự JSON, không gửi lại
toàn chương. Có thể tắt trong Cài đặt; thay context/threshold tạo identity cache
AGY khác. Một trang chưa đủ mọi vùng hợp lệ sẽ không được inpaint/render dở.

Giữ cả database và thư mục journal bên cạnh khi sao lưu. Không xóa journal hoặc
cache để chữa lỗi resume. Job lịch sử chưa có journal không tự được chuyển đổi.
Bốn EXE cũ không chứa Stage3C; dùng source, chưa có build mới.


