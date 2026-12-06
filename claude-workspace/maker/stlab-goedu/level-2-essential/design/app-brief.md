# Brief bước 0 – app cấp 2 (STLab SPIKE Essential, 6–10 tuổi)

Claude viết 2026-12-06 cho `product-designer`. Tuan duyệt bằng **ảnh** (contact sheet) trước khi viết code app.

## Bối cảnh
- App cấp 1 (mẫu giáo) đã có: `../../app-tablet/` – web app cài như app trên iPad/Android, khổ ngang, khối hình to, ít chữ,
  4 màn (chọn bạn robot · xe trên lưới · mô hình có cổng ▲★●■ · làm theo hình), menu giáo viên nhấn giữ 1 s.
  Ảnh mockup cấp 1: `../../level-1-preschool/design/mockups/` (nếu thiếu ảnh thì đọc `../../app-tablet/README.md`).
- Cấp 2 dùng **cùng app** (1 web app, chọn cấp khi mở) nhưng trưởng thành hơn: bé 6–10 bắt đầu đọc chữ.
- Hub cấp 2 (đang chờ Tuan chọn dáng – xem `contact-sheet.png`): 4 cổng ▲ ★ ● ■, ma trận đèn 5×5, loa, gyro, 2 nút (Chạy / Chọn – chưa chốt).
  Khối: motor có encoder (quay góc/vòng/giây), cảm biến màu, cảm biến khoảng cách, nút chạm, đèn.
- Học cách dạy của SPIKE Essential (khối hình ngang → khối chữ dọc), **không chép** giao diện/icon/màu/nhân vật LEGO hay Scratch.

## Cần thiết kế (3 phương án bố cục, mỗi phương án 3–4 màn)
1. **Màn soạn chương trình** – điểm chính: 
   - Chế độ **khối hình** (ngang, icon to, số bằng nút +/−) và chế độ **khối chữ** (dọc, có chữ tiếng Việt + ô số) – nút chuyển giữa 2 chế độ, cùng 1 chương trình.
   - Nhóm khối theo màu chức năng (brick-system.json: motion xanh #2E6FD8, event cam #F28C28, light tím #8E44AD, brain vàng #F5C400) + điều khiển (lặp, chờ, nếu).
   - Khối mẫu: motor ▲ quay 90° / 2 vòng / 3 giây (chiều kim đồng hồ / ngược), 2 motor chạy như xe (tiến/rẽ), chờ đến khi cảm biến màu thấy đỏ,
     nếu khoảng cách < 10 cm, ma trận đèn hiện hình (lưới 5×5 chạm để vẽ), phát âm thanh, khi nhấn nút hub.
   - Thanh trạng thái thiết bị: hub đã nối chưa, pin %, 4 cổng đang cắm khối gì (hình cổng + icon khối, tự nhận qua điện trở ID).
2. **Màn thiết bị / cổng trực tiếp** – xem số đo cảm biến sống (màu, cm, góc motor), bấm thử motor.
3. **Màn bài học** – thẻ bài kiểu "thử thách" (hình mô hình + mục tiêu), không chấm điểm/so sánh (sao chỉ báo hoàn thành – Tuan 2026-12-04).
4. (nếu kịp) **Màn vẽ ma trận 5×5**.

## Phong cách
- Cùng họ với app cấp 1 (bo tròn, khối to dễ chạm trên máy tính bảng, nút Dừng luôn đỏ), nhưng gọn hơn, nhiều khối hơn trên màn.
- Khổ ngang 1366 × 1024 (iPad) – mockup ảnh tĩnh, chữ tiếng Việt có dấu đúng.
- Có ký hiệu cổng ▲ ★ ● ■ như hub; nhận diện STLab nhỏ.

## Đầu ra (thư mục này)
- `ui-mockups/app-A-*.png`, `app-B-*.png`, `app-C-*.png` + `app-contact-sheet.png` (≤ 1200 px rộng, chú thích tiếng Việt, ưu/nhược 1 dòng) + `app-design-spec.md` (khuyến nghị 1 phương án).
- Script dựng ảnh để sửa lại được (HTML/CSS chụp bằng trình duyệt headless hoặc Pillow). **Không sửa** `../../app-tablet/` hay CAD.
