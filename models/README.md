# Model AI bên ngoài chương trình

`ocr/` và `translation/` là thư mục cục bộ được quản lý bởi `core/models.py`.

Máy hiện tại ngày 17/11/2026 đã cài **12/12 model** trong danh mục; xác minh cấu trúc và receipt SHA-256 PASS. OCR/dịch suy luận thật đã chạy, chất lượng còn hạn chế, đặc biệt OCR Hàn. Xem [báo cáo cài model](../docs/SETUP_MODELS_20261117.md). Kết quả cục bộ không áp dụng cho máy clone mới.

Tải riêng qua GUI khi môi trường có kết nối hợp lệ; không tải model trong job Offline. Mỗi model cần receipt `integrity.json` do bộ cài tạo sau khi kiểm tra archive. Danh mục và đường dịch cần thiết được mô tả trong README gốc. Model manager chỉ hỗ trợ gói chính thức có định dạng được xác minh; không tự tìm/tải mô hình khác hoặc API trả phí.
