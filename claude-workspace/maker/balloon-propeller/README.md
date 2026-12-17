# Cánh quạt bóng bay in liền (balloon-propeller)

Đồ chơi STEAM: gắn vào cổ bóng bay đã thổi, thả tay → khí phun ra 3 miệng ở đầu cánh làm cánh quay và đẩy bóng bay lên.
Dựng lại theo ảnh mẫu Cults3D (tự thiết kế hình học). Quy ước + bảng khe: `CLAUDE.md`.

## Trạng thái
- 2026-12-17 **Mô phỏng động lực học** `sim/balloon_copter_sim.py` → `docs/mo-phong-dong-luc-hoc.md`: với số giả định, v0.3 lực nâng ≈ trọng lượng (sát nút, ~0,2 m); vòi Ø3 → ~1 m, cánh 75 mm → ~2 m, ≤ 8 g @ 2,5 kPa. Chưa hiệu chỉnh – cần đo áp bóng (ống U nước), cân, vòng quay.
- 2026-12-17 **v0.3 STRAW-COPTER (Tuan: vẫn muốn bay; ống hút làm đường khí, gờ giữ thay keo)** – `solidcraft/build_straw_copter.py` + `straw-copter-params.json`.
  Đường khí = **ống hút uốn Ø5 (mua, TODO đo)**, không in ống → nhẹ + kín. Giữ ống **không keo**: moay-ơ 3 **lỗ côn Ø5,3 → Ø4,7** (ép kín);
  cánh 65 × 16 × 0,4 có **3 kẹp chữ C** (Ø5,0, khe bấm 3,8) – xoay cánh quanh ống hút để chỉnh góc (bắt đầu 13° như kwalus).
  Ống thổi Ø13,2 ép lỗ Ø13,0 (số kwalus), vành chặn → **thổi bóng qua ống thổi** rồi mới ép vào moay-ơ. Thước thử Ø ống hút 4,6…5,6 (1…6 vạch).
  Phần bay **≈ 4,9 g** in (kwalus 11,6 g). Gate PASS. **Bàn thử** `print/print-testing-straw-copter.yaml` → `print/plates-testing-straw-copter/print-testing-straw-copter.3mf`: **1 bàn 39 ph, 5,9 g, PASS, không support**. Ảnh: `design/straw-copter/contact-sheet.png`.
  **CHỜ IN THỬ.**
- 2026-12-17 **Tuan: cánh quạt bóng bay KHÔNG KHẢ THI** → tìm bản in khác: `docs/research-ban-in-thay-the.md` (hovercraft / xe phản lực bóng bay / heli ống hút Printables 276366). Chờ Tuan chọn, chưa dựng gì.
- 2026-12-16 **In thử v0.2 – Tuan báo: gắn bóng OK nhưng (1) không có cách thổi bóng khi đã gắn, (2) cánh không quay khi thả, (3) quá nặng để bay.**
  Nguyên nhân gốc (Wikipedia "Balloon helicopter" + mẫu cộng đồng): cánh PHẲNG không có lực nâng (đồ thật cánh nghiêng), bóng phải thổi qua
  ỐNG THỔI riêng rồi mới cắm quạt, quạt phải rất nhẹ. **Học mẫu đã bay: kwalus, Thingiverse 152804 (CC BY-NC)** – `community/thingiverse-kwalus-balloon-helicopter-152804/`:
  ống thổi Ø13,2 vách 0,6 dài 39,4 (vành chặn Ø14) ép vào lỗ moay-ơ Ø13,0; moay-ơ 3 lỗ cắm cánh nghiêng **13°** (bản 20/27/34° để thử);
  cánh dài 150 = ống khí nửa tròn ~12 × 4,6 dọc mép trước, đầu bẻ góc làm vòi + màng 0,1 mm (bàn in phải phẳng). Tác giả: bay được nhưng kém đồ thương mại.
  **Bàn thử nguyên bản** `print/print-testing-kwalus.yaml` → `print/plates-testing-kwalus/print-testing-kwalus.3mf`: p1 3 cánh 33 ph 8,5 g (lớp đầu 0,1, không brim),
  p2 moay-ơ + ống thổi 34 ph 2,9 g; **không tô support** (WARN = trần ống khí kín / miệng lỗ cắm cánh). 2 bàn vì bật support 1 bàn bị "Conflicts of gcode paths".
  Kế hoạch: bay được → bản STLab nhẹ hơn dựa trên đúng số kwalus (ống Ø13,2/lỗ Ø13,0, cánh 13°), v0.2 → backup.
- 2026-12-16 **v0.2 – hướng A (Tuan chọn): 1 khối liền, bóng quay cùng rotor** (bỏ khớp quay in liền → hết rò khí ~39 mm²).
  Ống cổ **lõi Ø20 + 1 gờ ngạnh Ø24** (dốc đầu vào 18°, mặt trong 45° để in không support) **+ rãnh dây thun Ø17 rộng 3** phía sau gờ; lỗ khí Ø13.
  Vòi gần đầu cánh = chỗ hẹp nhất: khe thành sau 1,6 × 2,4 (tiếp tuyến) + khe mặt dưới 1,6 × 1,0 → chếch xuống ~23°; tiết diện lỗ cổ 132,7 > 3 ống cánh 34,6 > 3 vòi 16,3 mm².
  Gate PASS (1 khối, đường khí liền, 3 ống + 3 vòi thông). Cắt lớp **1 bàn 43 ph, 11,8 g**, không support. Ảnh: `design/contact-sheet.png`, `design/section.png`. Bản v0.1 (STL stem, bàn in, ảnh) → `backup/20261216-balloon-v01/`.
  **CHỜ IN THỬ**: (1) lồng cổ bóng qua gờ Ø24 được không, có rách không; siết dây thun vào rãnh có kín không; (2) thả tay: cánh + bóng có quay không, có bay lên không.
- 2026-12-15 **v0.1**: gate hình học PASS (2 thân rời, khe in liền ≥ 0,5, đường khí thông cả 3 cánh), Ø cánh 180, cao 30.
  Cắt lớp: **1 bàn, 44 ph, 10,3 g** PETG Basic, không support (WARN của printability là đo sai cánh xiên – xem CLAUDE.md).
  File in: `print/plates/print-propeller.3mf`. CAD: `solidcraft/balloon-propeller.sc` (+ `.step`, `.blend`). Ảnh: `design/contact-sheet.png`, `design/section.png`.

## An toàn
- Bóng bay cao su: trẻ < 8 tuổi có thể hóc mảnh bóng vỡ → người lớn thổi bóng và giám sát. Không dùng cho trẻ dị ứng latex.
- Cánh quay: mép cánh bo R4, nhưng không thả gần mặt/mắt. Chơi trong phòng rộng.

## Cách dùng (v0.3 straw-copter)
1. Cắt 3 ống hút uốn: đoạn dài ~85 mm tính từ khớp uốn, đoạn ngắn sau khớp ~15 mm. Ép đầu dài vào 3 lỗ côn moay-ơ.
2. Bấm 3 kẹp mỗi cánh vào ống hút (cánh nằm sau ống theo chiều quay); bẻ khớp uốn về phía sau cánh = vòi phun. Xoay cánh: mép ống cao hơn mép sau ~13°.
3. Lồng cổ bóng vào ống thổi (qua gờ đáy), thổi bóng QUA ống thổi, bóp cổ, ép ống thổi vào moay-ơ tới vành chặn. Thả tay.

## Cách dùng (v0.2 – cũ)
1. Thổi bóng, bóp chặt cổ, lồng cổ bóng qua gờ ngạnh Ø24 tới rãnh sau gờ (v0.2).
2. Quấn 2–3 vòng dây thun vào rãnh cho kín.
3. Giữ cánh nằm ngang, ống cổ hướng xuống, thả tay: cả bóng + cánh quay.

## Câu hỏi chờ Tuan
- **2026-12-17 in thử v0.3:** (1) ống hút lọt lỗ thước số mấy (vừa khít); (2) kẹp chữ C bấm vào ống được không, xoay cánh có giữ góc không; (3) ống hút ép vào moay-ơ có kín không (bóp bóng nghe xì); (4) ống thổi ép moay-ơ chặt quá/lỏng; (5) thả: có quay, có lên không; ống hút loại nào, nặng mấy g?
- **2026-12-17:** chọn hướng thay thế nào: (a) hovercraft bóng bay (khuyến nghị), (b) xe phản lực bóng bay, (c) heli ống hút Printables 276366, hay dừng dự án?
- **2026-12-16 in thử bàn kwalus:** màng 0,1 in liền không, ống thổi ép vào moay-ơ chặt quá không, thả có quay + bay lên không; bóng cỡ mấy inch?
- **Tuan trả lời 2026-12-16: (1) hướng A – bỏ khớp quay, bóng quay cùng rotor; (2) khớp bóng lõi Ø20 luôn (1 gờ ngạnh + rãnh dây thun); (3) không thêm răng trang trí.** → làm v0.2 (chưa làm).
- ~~**2026-12-16 (in thử báo KHÔNG QUAY)** – nghiên cứu `docs/research-dong-luc-hoc-va-khop-bong.md`: khí rò qua khe ổ in liền (~39 mm²) + miệng phun hướng xuống nhiều hơn ra sau. Chọn hướng v0.2: **A** bỏ khớp quay, bóng quay cùng rotor (như đồ thương mại, khuyến nghị) hay **B** giữ trục cố định + làm kín khe? Thử nhanh trước: băng keo/mỡ bịt 2 khe ổ + bịt lỗ mặt dưới miệng phun.~~
- Khớp bóng to gấp 2 (lõi Ø20): đổi 2 gờ → 1 gờ ngạnh + rãnh dây thun; cổ bóng 9–12" chưa đo → in thử 3 cỡ Ø14/Ø17/Ø20 trước được không?
- In thử báo: (1) cánh có tách khỏi ống cổ và quay trơn không (khe 0,5); (2) cổ bóng có giữ chặt trên gờ Ø12 không; (3) có bay lên không hay chỉ quay.
  Không bay → v0.2: cánh nghiêng góc (cần in thêm cánh rời) hoặc cánh ngắn/nhẹ hơn.
- Muốn thêm răng trang trí dọc mép cánh như ảnh mẫu không (thêm ~1 g)?

## Lịch sử sửa
- 2026-12-17: thêm mô phỏng BEMT + phản lực (chưa sửa model).
- 2026-12-17: v0.3 straw-copter (ống hút + gờ giữ, không keo), bàn thử 39 ph 5,9 g.
- 2026-12-17: Tuan báo không khả thi → báo cáo bản in thay thế (chưa sửa model).
- 2026-12-16: in thử v0.2 không bay → học mẫu kwalus (Thingiverse 152804), bàn thử nguyên bản 2 bàn 67 ph 11,4 g.
- 2026-12-16: nghiên cứu vì sao không quay + khớp gắn bóng (chưa sửa model, chờ Tuan chọn hướng).
- 2026-12-15 v0.1: dựng mới; ống khí trong cánh thu 6,2 → 4,8 cho cầu được (bản đầu slicer đòi support trong ống).
