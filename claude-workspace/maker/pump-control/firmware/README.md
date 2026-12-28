# Firmware máy bơm – ESP32-WROOM-32D + ESP RainMaker

ESP-IDF **5.5.4** (`C:\Espressif`), `esp_rainmaker` ~1.17.0, `rmaker_app_network` ~1.4.5, `rmaker_app_reset` ~1.0.0
(phiên bản chốt trong `dependencies.lock`).

## Cấu trúc
- `main/water.c/.h` – **logic thuần** (không ESP-IDF, không cloud): 2 việc (tưới vườn, tự bơm lên bồn), lọc phao, trình tự
  van/bơm, khóa 5 s, lỗi phao. `water_step(now_ms, inputs) -> outputs` – test trên máy tính.
- `main/pump.c/.h` – lớp GPIO: 3 relay (bơm, van 1, van 2) + đọc phao. Không có logic.
- `main/app_main.c` – RainMaker: thiết bị "May bom", timer 200 ms gọi `water_step`, alert, OTA, nút reset.
- `test/test_water.c` + `test/run_tests.ps1` – test logic (gọi thật `main/water.c`).
- `partitions.csv` – flash 4 MB, 2 vùng OTA (cập nhật firmware từ xa) + `fctry` (dữ liệu claim).

## Phần cứng / GPIO (spec: `../docs/spec-valves-float.md`)
| Tín hiệu | GPIO | Mức |
|---|---|---|
| Relay bơm → cuộn hút contactor | 26 | ra, HIGH = bật (jumper H) |
| Relay van 1 (lên bồn chứa, UW-25 thường đóng) | 33 | ra, HIGH = mở van |
| Relay van 2 (tưới vườn, UW-25 thường đóng) | 32 | ra, HIGH = mở van |
| Phao JY-121 | 34 | chỉ vào, kéo lên 1 kΩ NGOÀI (GPIO34 không có pull-up trong chip – thiếu điện trở kéo lên thì chân thả nổi); **LOW = bồn cạn**, HIGH = đầy / đứt dây |

## Giao diện trên app "ESP RainMaker" (iOS / Android)
| Mục | Kiểu | Ghi chú |
|---|---|---|
| Power (nút chính) | công tắc | = **Tưới vườn**; không lưu → mất điện có lại luôn TẮT; lịch cũ "Power = On" thành lịch tưới |
| Tuoi (phut) | thanh kéo 5–240, bước 5 | mặc định 30, lưu qua mất điện; hết giờ tự tắt + alert "Da tuoi xong (het X phut)" |
| Con lai (phut) | chỉ đọc | phút tưới còn lại |
| Tu bom len bon | công tắc | **lưu** qua mất điện (bồn phải tự đầy lại) |
| Bom bon toi da (phut) | thanh kéo 5–240, bước 5 | mặc định 60, lưu; quá giới hạn → lỗi phao + alert |
| Muc bon | chỉ đọc | "Can" / "Day" / "Chua ro" |
| Trang thai | chỉ đọc | Nghi / Dang tuoi / Dang bom len bon / Tuoi + bom bon / Cho van mo / Loi phao - kiem tra |
| Gio thiet bi | chỉ đọc, mỗi phút | kiểm múi giờ: phải trùng giờ Việt Nam |
| Phien ban / Ban moi / nút Cap nhat | chỉ đọc + nút | xem mục Cập nhật firmware từ xa |
| Lịch (Schedules) | có sẵn trong app | |
"Chay toi da (phut)" của bản 1.2.x không còn; giá trị cũ trong NVS bị bỏ qua (đặt lại "Tuoi (phut)").

## Hành vi phao / van / bơm
- **Tưới vườn**: bật → van 2 mở ngay → sau **2 s** bơm mới bật. Tắt/hết giờ → bơm tắt trước → sau **2 s** đóng van.
- **Tự bơm lên bồn** (chế độ bật): phao CẠN ổn định → van 1 mở → 2 s sau bơm bật; phao ĐẦY ổn định → dừng.
- Hai việc chạy cùng lúc được (2 van, 1 bơm). Việc nào xong trước thì đóng van của nó ngay (van kia vẫn mở và đã mở ≥ 2 s).
- Phao: chỉ nhận mức mới khi giữ nguyên **5 s**. Khởi động = "Chua ro" → coi như ĐẦY (không bơm) tới khi ổn định 5 s.
- Bơm bồn chạy liên tục quá "Bom bon toi da" → dừng, **lỗi phao** + alert "Bon khong bao day sau X phut - kiem tra phao".
  Có lỗi thì không tự chạy lại; xóa khi khách tắt rồi bật lại "Tu bom len bon" hoặc phao báo ĐẦY.
- Chống bật/tắt liên tục: bơm bị khóa **5 s** sau lần tắt (và sau khi có điện); van vẫn mở chờ, hết khóa bơm bật.
- Đang OTA: không bắt đầu việc mới (lệnh tưới bị trả về Tắt). Đang có việc chạy: từ chối nút Cập nhật.

## An toàn (bất biến, test kiểm ở mọi bước)
1. Bơm BẬT ⇒ có ≥ 1 van đang mở và đã mở ≥ 2 s (nguồn nước giếng khoan, không chống chạy khô → bơm không bao giờ chạy
   khi van đóng).
2. Tắt bơm trước, 2 s sau mới đóng van cuối cùng.
3. Có điện lại: **cả 3 relay TẮT** là việc đầu tiên trong `app_main` (trước NVS, Wi-Fi, RainMaker).
4. Giữ khóa 5 s. 5. Phao lọc 5 s, khởi động = đầy. 6. OTA không bắt đầu việc mới.
- Phao đứt dây / mất kéo lên → HIGH = đầy → không bơm bồn (an toàn). Phao kẹt ở "cạn" → giới hạn "Bom bon toi da" cắt bơm.

## Test logic (không cần mạch)
```powershell
powershell -ExecutionPolicy Bypass -File test\run_tests.ps1
```
Dùng `gcc` nếu có, không thì `python -m ziglang cc` (`python -m pip install ziglang`). Kết quả mong đợi dòng cuối:
`test_water: 15 ca, ~220000 buoc kiem bat bien, 0 loi -> PASS` (gồm quét ngẫu nhiên 200 000 bước, seed cố định).

## Cập nhật firmware từ xa (khách bấm nút)
Tuan sửa code ở nhà → `powershell -ExecutionPolicy Bypass -File release.ps1 -Version 1.2.0 -Notes "mô tả"`
(tự tăng phiên bản, build, đưa `.bin` + `releases/manifest.json` lên GitHub repo public). ESP32 kiểm 6 giờ/lần và 90 s
sau khởi động → app hiện "Ban moi: Co ban …" → khách (bơm đang TẮT) bấm **Cap nhat** → tải ~20–40 s → khởi động lại.
- Đang bơm: từ chối cập nhật. Đang cập nhật: không cho bật bơm.
- Bản mới không lên được cloud trong 90 s → bootloader quay về bản cũ (rollback – cần nạp USB 1 lần cho mỗi ESP32 mới).
- Đã thử thật 2026-10-25: 1.1.0 → 1.1.1 → 1.1.2 qua nút trên app, "verified successfully".
- Lỗi đã sửa: stack `Tmr Svc` 2048 tràn ở lần khởi động đầu sau OTA → `CONFIG_FREERTOS_TIMER_TASK_STACK_DEPTH=4096`.
- Không cần tài khoản RainMaker của khách. Firmware công khai trên GitHub, không chứa mật khẩu/khóa.

## Hẹn giờ tưới (vd. 6h sáng + 6h chiều)
App → tab **Schedules** → **Add Schedule** → chọn thiết bị "May bom" → hành động **Power = On** → giờ **06:00** → lặp
**mỗi ngày** → lưu. Tạo thêm 1 lịch **18:00**. Bơm tự tắt sau "Tuoi (phut)" = thời gian tưới.
Muốn sáng/chiều tưới khác thời lượng: thêm lịch **Power = Off** (vd. 06:20, 18:30); "Tuoi (phut)" để dài hơn làm chốt an toàn.
- Múi giờ: firmware mặc định **Asia/Ho_Chi_Minh (UTC+7)** (thư viện mặc định Asia/Shanghai UTC+8 → lệch 1 giờ – đã sửa).
  Đã kiểm 2026-10-25: SNTP đồng bộ, giờ thiết bị 12:08 +07 trùng giờ máy tính.
- Lịch lưu và chạy **trên ESP32**: mất Internet vẫn chạy nếu đã có giờ. Mất điện + mất mạng cùng lúc → chờ có mạng lấy giờ lại
  (mục "Giờ thiết bị" hiện "chua co gio").

Tự tắt do hết giờ → app nhận thông báo "May bom da tu tat…".

## Nối dây
Xem bảng GPIO ở trên (relay bơm GPIO26 jumper **H**, van 1 GPIO33, van 2 GPIO32, phao GPIO34); 5V/GND chung. Nút BOOT (GPIO0): giữ **3 s** = xóa Wi-Fi, **10 s** = reset nhà máy.

## Nạp nhanh
- **Bấm đúp `flash.bat`** (COM5) hoặc `flash.bat COM7`: build → nạp → mở monitor (Ctrl+] thoát).
- `powershell -ExecutionPolicy Bypass -File flash.ps1 -Erase` – xóa sạch flash trước (mất Wi-Fi + liên kết app).
- Đã nạp thật 2026-10-25 vào ESP32-D0WD-V3 (COM5, flash 4 MB Boya): relay TẮT lúc khởi động, provisioning BLE chạy.
- Log có cảnh báo `Detected boya flash chip but using generic driver` – vô hại; muốn tắt: thêm
  `CONFIG_SPI_FLASH_SUPPORT_BOYA_CHIP=y` vào `sdkconfig.defaults` (`TODO` chưa thử).

## Build / nạp (PowerShell)
```powershell
. C:\Espressif\Initialize-Idf.ps1 -IdfId esp-idf-20ee62e792ea89630ac6a777ab3ebc57
cd D:\04_Stlab\04_STLAB_Toolhub\claude-workspace\maker\pump-control\firmware
idf.py build
idf.py -p COM5 flash monitor     # COM5: đổi theo cổng thật (Device Manager)
```
**Khi cắm USB nạp code: ngắt nguồn 5 V của tủ** (chỉ 1 nguồn tại 1 lúc – Espressif DevKitC).

## Kết nối lần đầu
1. Cài app **ESP RainMaker**, đăng nhập tài khoản (tài khoản của STLab hoặc của khách – thiết bị gắn vào tài khoản đó).
2. Bật nguồn ESP32 → log Serial in **mã QR** + tên `PROV_xxxx` và mã PoP (chờ kết nối **30 phút**, quá thì bấm EN để chạy lại).
3. App → Add Device → quét QR (hoặc chọn Bluetooth) → chọn Wi-Fi 2,4 GHz nhà khách → xong.
4. Thử: Power (tưới) trên app → van 2 mở, 2 s sau bơm bật. Đổi "Tuoi (phut)" = 5 → chờ tự tắt.

## Chưa thử trên phần cứng thật (`TODO`)
- Chưa nạp/đấu thật bản 1.3.0 (2 van + phao): thử van, phao, trình tự bơm trên mạch; chưa phát hành OTA (chờ đấu xong 2 van).
- Module relay jumper H đóng/nhả dứt khoát với GPIO26/27/25.
- GPIO26 không có xung lúc cấp điện/khởi động (đo bằng LED/đồng hồ trước khi nối contactor).
- Assisted claim qua app trên tài khoản dùng thật.
