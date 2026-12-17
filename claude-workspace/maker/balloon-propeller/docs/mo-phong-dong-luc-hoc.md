# Mô phỏng động lực học straw-copter v0.3 (2026-12-17)

Tuan hỏi: tìm cơ chế mô phỏng để thử trước khi in. Chọn **mô hình gộp** (`sim/balloon_copter_sim.py`, ~10 s), không dùng CFD.
Lý do: CFD (OpenFOAM) cho rotor quay + phản lực quá nặng với máy và với một đồ chơi 5 g. MuJoCo/PyBullet không có khí động cánh.
BEMT (phần tử cánh + lý thuyết động lượng) là cách tính chuẩn cho cánh quạt nhỏ.

## Mô hình gồm những gì
| Khối | Cách tính |
|---|---|
| Bóng | áp ΔP gần như không đổi, sụt khi bóng còn < 20 % thể tích; thể tích giảm theo lưu lượng xả |
| Ống hút → vòi | Bernoulli + tổn thất (vào ống 0,5 + khớp uốn 0,6 + ma sát f≈0,03) + **bơm ly tâm** ½ρ(ωR)² |
| Mô-men quay | ṁ·R·(v_phun − ωR)·cos(góc chúc vòi) |
| Lực nâng cánh | BEMT 20 phần tử, tấm phẳng Cl = 2πα (stall 8°), Cd tấm phẳng Re thấp (~2000), dòng cảm ứng đều |
| Cản quay | cánh + 3 ống hút (trụ tròn Cd 1,2) |
| Bay đứng | lực nâng + thành phần vòi chúc xuống − trọng lượng − cản bóng; **quán tính có cả khí trong bóng + khối lượng kèm theo** (khí trong bóng không nâng nhưng vẫn phải kéo đi) |

## Kết quả (với giả định TODO bên dưới)
- Bản gốc (ΔP 2,5 kPa, vòi Ø2,5, góc 13°, tổng 8,6 g): quay ~1340 vòng/phút, lực nâng max **8,75 gf ≈ trọng lượng 8,6 gf** → chỉ nhấc ~0,2 m. **Sát nút.**
- Bóp vòi còn **Ø3,0** (thay vì 2,5): lên ~1,0 m. Ø4,0: 0,7 m. Ø ≤ 2,0: không bay (xả chậm, mô-men yếu).
- **Khối lượng là đòn bẩy lớn nhất:** ở 2,5 kPa, tổng ≤ 8 g bay được, 9 g trở lên không bay. Mỗi gram bớt ≈ thêm ~1 m.
- **Áp bóng:** 3 kPa nâng được 10 g; 1,5 kPa không bay. Bóng nhỏ (thổi căng) có áp cao hơn bóng to, khớp với ghi chú Printables 276366 "bóng < 7 inch bay tốt hơn".
- **Cánh dài hơn:** cánh 75 mm (thay 65) cho ~2,1 m. Rộng 16 → 20–24 mm gần như không thêm gì.
- **Góc cánh:** chỉ 11–13° bay được, 14° trở lên rơi hẳn. Bước nhảy gắt này một phần do mô hình stall 8° thô. Thực tế có thể rộng hơn, nhưng khớp với kwalus thử thật (13° tốt nhất).

Ảnh: `sim/out/base.png` (vòng quay, lực nâng, độ cao theo thời gian), `sim/out/sweep.png` (quét góc × Ø vòi, khối lượng × áp).

## Độ tin cậy – CHƯA hiệu chỉnh
- Mô hình **chưa so với đo thật**. Hệ số stall/Cd tấm phẳng ở Re ~2000 không chắc. So mẫu kwalus (~14 g kèm bóng, tác giả nói "bay được, kém đồ thương mại"): mô hình báo 12 g không bay ở cả 3,5 kPa → **mô hình có thể bi quan**, nên dùng để so sánh *tương đối* giữa các phương án hơn là tin độ cao tuyệt đối.
- Số giả định TODO (đổi trong `BASE` của script): áp bóng 2,5 kPa, bóng 4 L, vỏ bóng 2,5 g, 3 ống hút 1,2 g, vòi bóp dẹt tương đương Ø2,5, lòng ống hút Ø4,4.

## Hiệu chỉnh bằng 3 phép đo rẻ (khi in thử)
1. **Áp bóng:** ống nhựa trong chữ U đổ nước, nối cổ bóng. Chênh mực nước mm × 9,8 = Pa (250 mm ≈ 2,5 kPa).
2. **Khối lượng:** cân bếp: bóng xẹp, 3 ống hút, bộ in.
3. **Vòng quay:** quay video slow-motion điện thoại khi giữ moay-ơ cho quay tại chỗ, đếm vòng.
Có 3 số này → chỉnh `BASE`, chạy lại, rồi mới quyết sửa model.

## Gợi ý sửa từ mô phỏng (chưa làm – chờ Tuan)
1. Đầu vòi bóp còn ~Ø3 (không sửa CAD, chỉ là hướng dẫn lắp).
2. Dùng bóng nhỏ 5–7", thổi căng.
3. Cánh 75 mm: dời `blade_r0` 20 → 12 hoặc đẩy cánh ra sát khớp uốn.
4. Bớt khối lượng: ống thổi 30 → 22 mm, vách hub 0,8 → 0,6.
