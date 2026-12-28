# Spec firmware 1.3.0 – 2 van + phao (Tuan duyệt logic 2026-12-28)

Phần cứng (Tuan đang hàn):

| Tín hiệu | GPIO | Mức | Ghi chú |
|---|---|---|---|
| Relay bơm → cuộn hút contactor | GPIO26 | ra, HIGH = bật | giữ như cũ (jumper H) |
| Relay van 1 (lên bồn chứa) | GPIO33 | ra, HIGH = mở van | van UW-25 **thường đóng** |
| Relay van 2 (tưới vườn) | GPIO32 | ra, HIGH = mở van | van UW-25 **thường đóng** |
| Phao JY-121 A1–A2 | GPIO25 | vào, pull-up trong chip | không linh kiện ngoài (Tuan bỏ tụ/trở 2026-12-28); **LOW = bồn cạn**, HIGH = đầy / đứt dây |

Nguồn nước: giếng khoan (không chống chạy khô). Công tắc TAY bị bỏ (chỉ TẮT / TỰ ĐỘNG).
Sơ đồ phao: `docs/draw_float_wiring.py`.
Đổi chân 2026-12-28 theo mạch Tuan hàn: van 1 27→33, van 2 25→32, phao 32→35→34→25 (pull-up trong chip, bỏ tụ/trở).

## Yêu cầu an toàn (bất biến – test phải kiểm)
1. **Bơm BẬT ⇒ có ít nhất 1 van đang mở, và van đó đã mở ≥ `VALVE_LEAD_S` = 2 s.** Không có trạng thái nào vi phạm, kể cả khi
   đổi lệnh liên tục.
2. Tắt: bơm TẮT trước, sau `VALVE_LAG_S` = 2 s mới đóng van cuối cùng. Một việc xong mà việc kia còn chạy → đóng van của việc xong
   ngay được (van kia vẫn mở).
3. Khởi động / có điện lại: **cả 3 relay TẮT trước mọi thứ** (trước NVS, Wi-Fi, RainMaker).
4. Giữ `PUMP_MIN_OFF_S` = 5 s (chống bật/tắt liên tục) của `pump.c`: bơm đang bị khóa chờ thì van vẫn mở chờ, bơm bật khi hết khóa.
5. Phao: lọc nhiễu – mức mới chỉ được nhận khi giữ nguyên `FLOAT_STABLE_S` = 5 s (lấy mẫu ≤ 200 ms). Lúc khởi động trạng thái =
   **chưa rõ → coi như ĐẦY** (không bơm) cho tới khi ổn định 5 s.
6. Đang cập nhật OTA: không bắt đầu việc mới. Đang có việc chạy: từ chối nút Cập nhật (như cũ).

## Hai việc
**Tưới vườn (van 2)**
- Bật bằng nút/lịch, tự tắt sau "Tưới (phút)" (5–240, bước 5, mặc định 30, lưu NVS). Hết giờ → alert
  "Da tuoi xong (het X phut)" – giống cách báo cũ.
- Bật/tắt không lưu: mất điện có lại → TẮT.

**Tự bơm lên bồn (van 1)**
- Công tắc "Tu bom len bon" (LƯU NVS – mất điện có lại vẫn giữ chế độ, vì bồn phải tự đầy lại).
- Khi chế độ bật và phao = CẠN (ổn định) và không có lỗi → chạy; phao = ĐẦY → dừng.
- Giới hạn "Bom bon toi da (phut)" (5–240, bước 5, mặc định 60, lưu NVS): chạy liên tục quá giới hạn → dừng, đặt **lỗi phao**,
  alert "Bon khong bao day sau X phut - kiem tra phao". Lỗi chỉ xóa khi khách tắt rồi bật lại "Tu bom len bon" hoặc phao báo ĐẦY.
- Có lỗi thì không tự chạy lại.

Hai việc chạy cùng lúc được (mở cả 2 van, 1 bơm).

## Giao diện RainMaker (thiết bị "May bom", giữ tên node/thiết bị cũ để khách không phải cài lại)
| Tham số | Kiểu | Ghi chú |
|---|---|---|
| Power (primary, toggle) | ghi | = **Tưới vườn**. Giữ đúng param Power để lịch cũ của khách ("Power = On" 06:00/18:00) thành lịch tưới |
| Tuoi (phut) | slider ghi, persist | thay "Chay toi da (phut)" |
| Con lai (phut) | đọc | phút tưới còn lại |
| Tu bom len bon | toggle ghi, persist | |
| Bom bon toi da (phut) | slider ghi, persist | |
| Muc bon | text đọc | "Can" / "Day" / "Chua ro" |
| Trang thai | text đọc | vd. "Nghi", "Dang tuoi", "Dang bom len bon", "Tuoi + bom bon", "Cho van mo", "Loi phao - kiem tra" |
| Gio thiet bi, Phien ban, Ban moi, Cap nhat | như cũ | |

Đổi tên param có sẵn: nếu NVS cũ còn "Chay toi da (phut)" thì bỏ qua, không cần chuyển.

## Cấu trúc mã
- `main/water.c/.h` (mới): **logic thuần, không gọi ESP-IDF/RainMaker** – nhận thời gian (ms) + đầu vào (yêu cầu tưới, chế độ
  bơm bồn, mức phao thô), trả ra mức 3 relay + sự kiện (xong tưới, lỗi phao…). Có hàm `water_step(now_ms, inputs) -> outputs`
  để test trên máy tính.
- `main/pump.c`: giữ làm lớp relay bơm + min-off, hoặc gộp vào water.c – tùy, miễn bất biến 1–4 giữ.
- `main/app_main.c`: GPIO, timer ≤ 200 ms gọi `water_step`, RainMaker params, alert.
- `test/test_water.c` + script chạy: biên dịch bằng compiler máy tính (`python -m pip install ziglang` → `python -m ziglang cc`
  nếu không có gcc), chạy các ca:
  bật tưới → van 2 mở, bơm bật đúng sau 2 s; tắt → bơm tắt trước, van đóng sau 2 s; tưới hết giờ; phao cạn → bơm bồn, đầy →
  dừng; phao nhiễu < 5 s không đổi; khởi động phao chưa rõ không bơm; quá "Bom bon toi da" → lỗi + không chạy lại tới khi
  bật lại chế độ; 2 việc chồng nhau rồi kết thúc lần lượt; bật/tắt dồn dập trong lockout 5 s; **kiểm bất biến 1 ở MỌI bước
  của mọi ca** (quét ngẫu nhiên ≥ 10 000 bước với seed cố định).

## Gate
1. `test_water` PASS (in số ca + số bước kiểm bất biến).
2. `idf.py build` sạch (build thật, `build/pump_control.bin` mới hơn lúc bắt đầu), không warning mới trong `main/`.
3. Không nạp, **không chạy `release.ps1`** – phát hành OTA chỉ khi Tuan đấu xong 2 van (nếu phát hành sớm, van chưa đấu → bơm
   khách không chạy).
