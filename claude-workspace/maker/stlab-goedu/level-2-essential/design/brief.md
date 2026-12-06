# Brief bước 0 – STLab GoEdu cấp A (6–10 tuổi, kiểu SPIKE Essential)

Claude viết 2026-12-06 cho `product-designer`. Tuan duyệt bằng **ảnh** (contact sheet) trước khi làm cơ khí.

## Bối cảnh
- STLab GoEdu = hệ gạch robot in 3D của STLab, học **cách dạy** của LEGO Education SPIKE (Essential → Prime).
  **Thiết kế riêng STLab**: không chép dáng hub SPIKE/WeDo, không logo/tên LEGO, không màu nhận diện LEGO.
- Cấp 0 (mẫu giáo) đã có: khối hộp có núm trên nóc, váy kẹp núm dưới đáy, nắp trắng, thân màu theo chức năng.
  Xem `../../level-1-preschool/design/brain-block-v0.2.png`, `../../level-1-preschool/design/light-block-v0.2.png`, `../../level-1-preschool/design/motor-block-v0.1.png`.
  Cấp A phải **nhìn ra cùng họ** với cấp 0 nhưng "lớn hơn, kỹ thuật hơn" (bé 6–10).
- Logo STLab: `studio/design/brand/` (đầu cú + chữ STLAB 5 màu).

## Ràng buộc kỹ thuật (số thật – không đổi)
- Lưới **8 mm**: núm Ø5,10 cao 1,8; tấm 3,2; gạch 9,6. Mọi kích thước ngoài = bội 8 − 0,2.
- Gắn với hệ: **núm trên nóc** + **lỗ chốt kiểu Technic ở hông** (lỗ Ø4,92, bước 8, cách đáy theo bội 8 – nguồn fit-library `ddw-kart/technic-pin-printed`, cần in thử PETG).
- Cổng khối: **jack RJ45 8P8C** cắm ngang (thân jack ~15,3 × 13,4, trên mạch ra chân 34 × 28). Pin không đi qua RJ45.
- Ở cấp 0 khối pin nằm trong bộ não (Tuan 2026-12-06) → hub cấp A cũng **pin trong**.

## Cần thiết kế (3 phương án dáng hub + 1 dáng cho mỗi khối phụ)
1. **Hub cấp A** – bên trong (khối hộp xếp được, chưa cần chi tiết):
   - ESP32-S3 DevKit 69 × 25,4; 2 cell 18650 (Ø18,4 × 65,2) nằm cạnh nhau + BMS 45 × 10 × 2; mạch sạc USB-C ~22 × 17 (số giữ chỗ).
   - **4 cổng RJ45** (A ▲ B ★ C ● D ■ – hình + màu cổng như cấp 0) – gợi ý 2 cổng mỗi bên hoặc 4 cổng 1 mặt; mỗi cổng có ký hiệu nổi + vòng màu.
   - **Ma trận đèn 5 × 5** trên mặt (hiện mặt cười, mũi tên, số) – ô vuông bước ~5 mm, tán sáng qua nắp mờ.
   - Loa nhỏ (lưới lỗ), **nút nguồn tròn kim loại có vòng LED Ø12–16**, 1–2 nút bấm lớn (chạy / chọn), cổng USB-C sạc, LED báo sạc.
   - Kích thước gợi ý: đế 10 × 12 núm (80 × 96) hoặc tương đương, cao ≤ 48. Phương án nào vượt thì ghi rõ.
2. **Khối motor có encoder** (xanh dương "chuyển động"): trục ra **lỗ chữ thập kiểu Technic STLab** (quay được góc chính xác) + mặt có lỗ chốt 4 phía; 1 jack RJ45; motor cụ thể **chưa chọn** (TODO, gợi ý N20 có encoder hoặc motor TT có đĩa encoder) → chừa khoang ~ 40 × 24 × 24.
3. **Khối cảm biến màu** (nhìn xuống sàn, có LED chiếu sáng) và **khối cảm biến khoảng cách** (đôi "mắt" – gợi ý module siêu âm 2 mắt Ø16 hoặc ToF nhỏ). Màu "sự kiện" cam.

## Phong cách
- Bo góc mềm, an toàn cho trẻ; mặt trên trắng (nắp) + thân màu chức năng (brick-system.json: brain vàng #F5C400, motion xanh #2E6FD8, event cam #F28C28, light tím #8E44AD, power xanh lá #2E7D32).
- Có nhận diện STLab (logo cú nhỏ hoặc chữ STLAB khắc nổi) – không lấn át.
- Đọc được bởi bé chưa đọc chữ: ký hiệu hình cho cổng, nút, sạc.

## Đầu ra (thư mục này)
- `concepts/hub-A.png`, `hub-B.png`, `hub-C.png` (3 dáng, mỗi dáng 2–3 góc + 1 cảnh lắp xe đơn giản 2 motor + hub nếu kịp),
  `motor-encoder.png`, `sensor-color.png`, `sensor-distance.png`.
- `contact-sheet.png` (≤ 1200 px rộng, chú thích tiếng Việt, mỗi phương án ghi kích thước + ưu/nhược 1 dòng) + `design-spec.md` (khuyến nghị 1 phương án, lý do).
- Script dựng (Blender bpy) để sửa lại được. **Không sửa** CAD/script ở `solidcraft/`.
