# Cấp 2 – STLab SPIKE Essential (6–10 tuổi) – STLab GoEdu

Tham khảo cách dạy của SPIKE Essential: hub có pin sạc bên trong, 4 cổng RJ45, ma trận đèn 5×5, loa, gyro; motor có encoder,
cảm biến màu / khoảng cách / chạm; thêm chi tiết Technic in 3D (thanh, chốt, trục). Lập trình khối hình + khối chữ.
Thiết kế STLab riêng – không chép dáng/tên/logo LEGO. Tổng quan + câu hỏi chờ Tuan: `../README.md`.

## Thư mục
- `design/` – bước 0: `brief.md`, `concepts/`, `contact-sheet.png`, `design-spec.md`, script `make_levela.py` (Blender) + `compose.py`.
- Chưa có `solidcraft/`, `print/`, `lessons/` (làm sau khi Tuan duyệt ảnh). Hệ gạch dùng chung: `../level-1-preschool/solidcraft/brick_lib.py` + `brick-system.json`.

## Trạng thái
- 2026-12-06: **bước 0 xong – chờ Tuan chọn dáng hub** (A Phiên ngang 12×8 / B Khối vuông 10×10 / **C Bậc thang 12×8 – khuyến nghị**),
  cùng khối motor encoder (xanh dương, 8×4 núm), cảm biến màu (cam, 6×4) và cảm biến khoảng cách (cam, 8×4). 4 câu cần quyết: `../README.md` mục "Câu hỏi chờ Tuan".
- TODO (từ `design-spec.md`): in thử lỗ chốt Technic Ø4,92 PETG; chọn module màu / khoảng cách / loa / nút nguồn; khoang motor 40×24×24 có thể cần khối 4 tầng;
  jack 4 cổng bước 24 mm có đủ chỗ cho mạch 34×28 không; mặt dốc 45° (dáng C) kiểm printability.
- 2026-12-06: **bước 0 app cấp 2 xong** (`design/app-brief.md` → `ui-mockups/` 3 bố cục × 5 màn, `app-contact-sheet.png`, `app-design-spec.md`; khuyến nghị B "Hub ở giữa").
  Chưa vẽ: màn chọn cấp/hub, trạng thái lỗi (cổng trống, mất kết nối, pin yếu, motor kẹt). Giao thức hub cấp 2 chưa có → làm sau khi Tuan chọn.
