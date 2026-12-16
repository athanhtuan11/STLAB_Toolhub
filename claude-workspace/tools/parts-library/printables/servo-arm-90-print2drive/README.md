# servo-arm-90-print2drive – arm servo 9 g in 3D (mẫu Tuan mua, đã chạy)

Bộ **servo_arm_90** của Print2Drive ("Servo Arm Universal Set – MG90 SG90 PG001 PG002"), Tuan mua và đưa vào thư viện in
2026-12-16. Dùng cho servo CyberBrick **PG001 / PG002** (`cb-pg001-servo-9g`), SG90, MG90.
STL gốc: `community/purchased-servo-arm-90/` – **chỉ trên máy, không đăng lại** (mẫu mua). Cùng mẫu với `community/makerworld-servo-arm-sg90/src/servo_arm_90.3mf`.

## Khớp trục (đo từ STL 2026-12-16)
- Lỗ ôm trục **côn trơn, không vẽ răng**: miệng Ø5,00 → Ø4,68 ở đáy (trục PG001 40T Ø4,85 nằm giữa → ép, răng tự cắt vào nhựa).
- Moay-ơ Ø7,0, tổng cao 4,87; lỗ trên tay Ø1,5 (vít nhọn nhỏ tự tạo ren).
- Bộ "Customizable Servo Horn" (Futaba 25T, lỗ ~Ø6,3) **không** khớp PG001 – không dùng.

## 5 kiểu (`stl/`, chép đổi tên từ STL gốc)
| File | Kiểu | Bao (mm) |
|---|---|---|
| servo-arm-1-half-21.stl | 1 tay | 7 × 21,1 |
| servo-arm-2-line-35.stl | 2 tay thẳng | 7 × 35,2 |
| servo-arm-3-cross-35a.stl | 4 tay chữ thập | 35,2 × 35,2 |
| servo-arm-4-cross-35b.stl | 4 tay chữ thập (biến thể lỗ) | 35,2 × 35,2 |
| servo-arm-5-cross-25.stl | 4 tay ngắn | 25 × 25 |

## In
- Thông số tác giả: A1 0,4 + **Bambu PETG Basic, lớp 0,16, 3 tường, 20 %**. Bàn: `print/print.yaml` → `print/plates/print.3mf`
  (1 bàn đủ 5 kiểu, **36 ph, 4,7 g**, không support).
- Lắp: ép thẳng arm lên trục (không xoay khi ép), bắt vít giữa của servo. Trẻ nhỏ: người lớn ép.

## So với bản STLab `servo-horn-sg90`
Cùng lỗ côn; `servo-horn-sg90` vẽ lại dáng CyberBrick (half / line / cross) để lắp lẫn chi tiết CyberBrick. Cần dáng CyberBrick → dùng bản đó;
cần nhiều kiểu tay / lỗ Ø1,5 → dùng bộ này.
