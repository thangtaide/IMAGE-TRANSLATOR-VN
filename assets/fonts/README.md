# Font

Font mục tiêu: **Noto Sans Regular**, SIL OFL 1.1, hỗ trợ tiếng Việt.

Script `scripts/download_assets.py` tải font và giấy phép trực tiếp từ kho Noto trong một thao tác cài đặt riêng. Ngày 17/11/2026 đã tải thành công NotoSans-Regular.ttf và OFL.txt; Pillow nạp font được, giấy phép có SIL OPEN FONT LICENSE.

Runtime hiện dùng Arial/Segoe UI của Windows nếu chưa có Noto, hoặc font TTF/OTF người dùng chọn trong Cài đặt. Không sao chép font Windows vào dự án hay EXE. Kiểm thử Unicode CV hiện dùng font có sẵn trong Windows.
