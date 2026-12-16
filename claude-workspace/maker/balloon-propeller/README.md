# Cánh quạt bóng bay in liền (balloon-propeller)

Đồ chơi STEAM: gắn vào cổ bóng bay đã thổi, thả tay → khí phun ra 3 miệng ở đầu cánh làm cánh quay và đẩy bóng bay lên.
Dựng lại theo ảnh mẫu Cults3D (tự thiết kế hình học). Quy ước + bảng khe: `CLAUDE.md`.

## Trạng thái
- 2026-12-15 **v0.1**: gate hình học PASS (2 thân rời, khe in liền ≥ 0,5, đường khí thông cả 3 cánh), Ø cánh 180, cao 30.
  Cắt lớp: **1 bàn, 44 ph, 10,3 g** PETG Basic, không support (WARN của printability là đo sai cánh xiên – xem CLAUDE.md).
  File in: `print/plates/print-propeller.3mf`. CAD: `solidcraft/balloon-propeller.sc` (+ `.step`, `.blend`). Ảnh: `design/contact-sheet.png`, `design/section.png`.

## An toàn
- Bóng bay cao su: trẻ < 8 tuổi có thể hóc mảnh bóng vỡ → người lớn thổi bóng và giám sát. Không dùng cho trẻ dị ứng latex.
- Cánh quay: mép cánh bo R4, nhưng không thả gần mặt/mắt. Chơi trong phòng rộng.

## Cách dùng
1. Gỡ tay xoay cánh vài vòng ngay sau khi in để tách khớp in liền (nếu dính: xoay mạnh dần, không bẻ cánh).
2. Thổi bóng, bóp chặt cổ, lồng cổ bóng qua 2 gờ ống cổ (lên tới chặn dưới moay-ơ).
3. Giữ ống cổ hướng xuống, thả tay.

## Câu hỏi chờ Tuan
- **2026-12-16 (in thử báo KHÔNG QUAY)** – nghiên cứu `docs/research-dong-luc-hoc-va-khop-bong.md`: khí rò qua khe ổ in liền (~39 mm²) + miệng phun hướng xuống nhiều hơn ra sau. Chọn hướng v0.2: **A** bỏ khớp quay, bóng quay cùng rotor (như đồ thương mại, khuyến nghị) hay **B** giữ trục cố định + làm kín khe? Thử nhanh trước: băng keo/mỡ bịt 2 khe ổ + bịt lỗ mặt dưới miệng phun.
- Khớp bóng to gấp 2 (lõi Ø20): đổi 2 gờ → 1 gờ ngạnh + rãnh dây thun; cổ bóng 9–12" chưa đo → in thử 3 cỡ Ø14/Ø17/Ø20 trước được không?
- In thử báo: (1) cánh có tách khỏi ống cổ và quay trơn không (khe 0,5); (2) cổ bóng có giữ chặt trên gờ Ø12 không; (3) có bay lên không hay chỉ quay.
  Không bay → v0.2: cánh nghiêng góc (cần in thêm cánh rời) hoặc cánh ngắn/nhẹ hơn.
- Muốn thêm răng trang trí dọc mép cánh như ảnh mẫu không (thêm ~1 g)?

## Lịch sử sửa
- 2026-12-16: nghiên cứu vì sao không quay + khớp gắn bóng (chưa sửa model, chờ Tuan chọn hướng).
- 2026-12-15 v0.1: dựng mới; ống khí trong cánh thu 6,2 → 4,8 cho cầu được (bản đầu slicer đòi support trong ống).
