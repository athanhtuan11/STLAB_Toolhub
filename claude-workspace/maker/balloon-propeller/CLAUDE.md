# balloon-propeller – cánh quạt bóng bay in liền (Tuan 2026-12-15)

Dựng lại theo 3 ảnh Cults3D "Balloon propeller – print in place" (không có file gốc: Cults3D chặn tải tự động). Hình học tự thiết kế,
không chép file. Đồ chơi STEAM cho trẻ (phản lực, định luật 3 Newton).

## Đang làm (2026-12-17)
- Tuan: v0.2 KHÔNG KHẢ THI; 2026-12-17 chọn **vẫn bay** → **v0.3 straw-copter**: ống hút làm đường khí, giữ bằng gờ (không keo). Chờ in thử bàn `print/print-testing-straw-copter.yaml`.
  Dựng: `tools/model-study/.venv/Scripts/python.exe maker/balloon-propeller/solidcraft/build_straw_copter.py` · ảnh: `blender -b --python solidcraft/render_straw_copter.py -- solidcraft/straw-copter/asm design/straw-copter/render`
  Bảng khe v0.3: ống hút Ø5,0 (TODO đo) → lỗ côn moay-ơ Ø5,3→4,7 (ép kín, cố ý nhỏ hơn quy tắc +0,2); kẹp C Ø5,0 khe 3,8 (cố ý ôm chặt để giữ góc); ống thổi Ø13,2 ↔ lỗ Ø13,0 (số kwalus, chưa in thật ở STLab).
- v0.2 in thử KHÔNG bay (cánh phẳng, không thổi bóng được, nặng 11,8 g). Theo mẫu đã bay **kwalus Thingiverse 152804** (CC BY-NC, `community/thingiverse-kwalus-balloon-helicopter-152804/`):
  ống thổi riêng trong cổ bóng + moay-ơ ép lên ống + 3 cánh rời nghiêng 13°. Đang in thử nguyên bản (`print/print-testing-kwalus.yaml`); bản STLab chờ kết quả.

## Đã chốt v0.2 (Tuan 2026-12-16: hướng A)
- **1 khối liền** (moay-ơ + 3 cánh + ống cổ), bóng quay cùng rotor – không còn khớp quay in liền (v0.1 rò khí, không quay).
- Cổ bóng: lõi Ø20 luôn (không in thử 3 cỡ), 1 gờ ngạnh Ø24 + rãnh dây thun Ø17; không thêm răng trang trí. Vòi = chỗ hẹp nhất, chếch xuống ~23°.

## Đã chốt v0.1 (cũ – lịch sử)
- 2 thân in liền 1 lần, **úp ngược** (mặt trên khi dùng nằm trên bàn), không support: `stem` (nắp côn 45° + ống cổ + 2 gờ giữ cổ bóng) và `rotor` (moay-ơ + 3 cánh).
- Đường khí: lỗ ống cổ Ø5 → 3 lỗ ngang Ø2,5 → buồng khí trong moay-ơ → ống hộp sau mỗi cánh (trong 4,8 × 2,4) → miệng phun gần đầu cánh, hướng **ra sau + xuống** khi dùng.
- Cánh phẳng (không xoắn): lực nâng chỉ đến từ thành phần phun xuống – **TODO thử bay**.

## Lệnh
- Dựng + gate: `tools/model-study/.venv/Scripts/python.exe maker/balloon-propeller/solidcraft/build_propeller.py` (~1 s)
- Ảnh: `blender -b --python solidcraft/render_propeller.py -- solidcraft/asm design/render`; mặt cắt: `python solidcraft/section_propeller.py solidcraft/stl/propeller.stl design/section.png`
- Cắt lớp: `"C:/Program Files/FreeCAD 1.1/bin/python.exe" tools/print/scripts/slice.py maker/balloon-propeller/print/print-propeller.yaml`
- CAD: `python tools/cad-export/export_cad.py maker/balloon-propeller/solidcraft/asm balloon-propeller`

## Bảng khe
| Mối ghép | Số | Nguồn |
|---|---|---|
| (v0.2) Cổ bóng bay | lõi Ø20, gờ ngạnh Ø24 (dốc vào 18°, mặt trong 45°), rãnh dây thun Ø17 × 3; lỗ khí Ø13 | Tuan 2026-12-16 + nghiên cứu – **TODO thử bóng thật** |
| (v0.1) Nắp côn stem ↔ lỗ côn rotor (chịu lực nâng) | côn 45°, khe pháp tuyến 0,5 (ngang 0,71 tại bàn in) | tự đặt, lớn hơn ngàm xoay PETG 0,40–0,45 đã in – **TODO in thử** |
| Ống cổ Ø8 ↔ lỗ moay-ơ | khe bán kính 0,5 | như trên |
| Cổ chặn dưới ↔ đáy moay-ơ | côn 45°, khe đứng 1,0 | như trên |
| Cổ bóng bay | lõi Ø10, 2 gờ Ø12 | **TODO thử bóng thật** (cổ bóng 10–12" chưa đo) |

## Lưu ý in
- printability báo "CẦN SUPPORT" 2 vùng z 3,2 rộng ~40: đó là trần ống khí 2 cánh xiên (công cụ đo theo hộp bao X/Y). Bề rộng thật 4,8 = cầu kín → **KHÔNG tô support** (support trong ống kín không gỡ được, tắc khí). Giữ trống: ống khí, buồng khí, khe quanh trục.
