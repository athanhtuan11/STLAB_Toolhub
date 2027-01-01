# Firmware máy bơm – ESP32-WROOM-32D + ESP RainMaker

ESP-IDF **5.5.4** (`C:\Espressif`), `esp_rainmaker` ~1.17.0, `rmaker_app_network` ~1.4.5, `rmaker_app_reset` ~1.0.0
(phiên bản chốt trong `dependencies.lock`).

## Cấu trúc
- `main/water.c/.h` – **logic thuần** (không ESP-IDF, không cloud): 2 việc (tưới vườn, tự bơm lên bồn), lọc phao, trình tự
  van/bơm, khóa 5 s, lỗi phao. `water_step(now_ms, inputs) -> outputs` – test trên máy tính.
- `main/pump.c/.h` – lớp GPIO: 3 relay (bơm, van 1, van 2) + đọc phao. Không có logic.
- `main/app_main.c` – RainMaker: thiết bị "Máy bơm", timer 200 ms gọi `water_step`, alert, OTA, nút reset.
- `main/diag_log.c/.h` – nhật ký vòng tròn thuần (test trên máy tính); `main/diag.c/.h` – lý do khởi động lại, bắt panic, sức khỏe.
- `test/test_water.c`, `test/test_diag.c` + `test/run_tests.ps1` – test logic (gọi thật mã trong `main/`).
- `decode.ps1` – giải mã backtrace khách gửi về thành file:dòng (ELF từng bản ở `elf/`, chỉ trên máy).
- `partitions.csv` – flash 4 MB, 2 vùng OTA (cập nhật firmware từ xa) + `fctry` (dữ liệu claim).

## Phần cứng / GPIO (spec: `../docs/spec-valves-float.md`)
| Tín hiệu | GPIO | Mức |
|---|---|---|
| Relay bơm → cuộn hút contactor | 26 | ra, HIGH = bật (jumper H) |
| Relay van 1 (lên bồn chứa, UW-25 thường đóng) | 33 | ra, HIGH = mở van |
| Relay van 2 (tưới vườn, UW-25 thường đóng) | 32 | ra, HIGH = mở van |
| Phao JY-121 | 25 | vào, **kéo lên TRONG CHIP** (~45 kΩ), 2 dây A1→GPIO25, A2→GND, không điện trở/tụ ngoài (Tuan 2026-12-28); **LOW = bồn cạn**, HIGH = đầy / đứt dây |

## Giao diện trên app "ESP RainMaker" (iOS / Android) – bản 1.4.0, tiếng Việt có dấu
Thiết bị "Máy bơm" (node "STLab Máy bơm").
| Mục | Kiểu | Ghi chú |
|---|---|---|
| **Tưới cây** (nút chính, `esp.param.power`) | công tắc | mở van 2 + bơm; không lưu (mất điện có lại TẮT); đặt được trong **Lịch (Schedules)**; tự tắt khi hết "Thời gian tưới" |
| **Bơm nước lên bồn** | công tắc | mở van 1 + bơm; không lưu; tự tắt khi phao **Đầy** (ổn định 5 s) hoặc hết "Bơm bồn tối đa" (lỗi phao); phao Đầy lúc bấm → từ chối + alert "Bồn đã đầy" |
| Thời gian tưới (phút) | thanh kéo 1–30, bước 1 | mặc định **15**, lưu NVS (Tuan 2026-12-28) |
| Còn lại (phút) | chỉ đọc | phút tưới còn lại |
| Tự bơm lên bồn | công tắc | lưu NVS; **chỉ bơm bồn, không bao giờ tự bật Tưới cây**; ưu tiên thấp (nhường Tưới cây rồi tự bơm tiếp) |
| Bơm bồn tối đa (phút) | thanh kéo 1–30, bước 1 | mặc định **3**, lưu NVS (Tuan 2026-12-28); quá giới hạn → lỗi phao + alert |
| Mức bồn | chỉ đọc | Cạn / Đầy / Chưa rõ |
| Trạng thái | chỉ đọc | Nghỉ / Đang tưới cây / Đang bơm lên bồn / Đang chuyển van / Đang mở van / Lỗi phao – kiểm tra / Bồn đầy |
| Giờ thiết bị | chỉ đọc, mỗi phút | phải trùng giờ Việt Nam |
| Phiên bản, Bản mới | chỉ đọc | "Bản mới" hiện tiến trình cập nhật |
| Kiểm tra bản mới, Cập nhật | nút | xem mục Cập nhật firmware từ xa |
| Khởi động lại | nút | khởi động lại ESP32 sau 2 s (relay TẮT); từ chối khi đang tưới/bơm hoặc đang tải bản mới (Tuan 2026-12-28) |
| **Thiết bị "Đèn"** (riêng) – Bật/Tắt | công tắc, đặt lịch được | relay **GPIO27** chung đèn trụ + đèn hắt; mất điện có lại = TẮT (Tuan 2026-12-28), trừ khi "Tự bật theo giờ" đang BẬT và đang trong giờ sáng |
| Đèn – **Tự bật theo giờ** (1.6.1) | công tắc | mặc định TẮT, lưu NVS `lt_auto`; chạy trên ESP32 theo "Giờ thiết bị", mất mạng vẫn chạy khi đã có giờ. Chỉ ra lệnh đúng mốc bật/tắt: bấm tay giữa chừng thì giữ tới mốc kế tiếp |
| Đèn – Giờ bật, Giờ tắt (1.6.1) | ô chữ `18:30` / `18h30` | mặc định **18:00** / **22:00**, lưu NVS `lt_on`, `lt_off`; giờ tắt nhỏ hơn giờ bật = qua nửa đêm; hai giờ bằng nhau = không tự bật; nhập sai → trả giờ cũ + alert |
- **Hai nút Tưới cây / Bơm nước lên bồn loại trừ nhau**: bật nút này → nút kia tự TẮT. Không bao giờ chạy 2 việc cùng lúc.
  Đang tưới mà bấm bơm bồn khi bồn Đầy → báo Bồn đã đầy, vẫn tưới tiếp (1.5.1).
  Tắt nút Bơm nước lên bồn khi nó đang BẬT → dừng thật và tắt luôn chế độ Tự bơm lên bồn (1.5.1).
  Chuyển việc khi bơm đang chạy = "mở trước, đóng sau": mở van mới, 2 s sau mới đóng van cũ, bơm không tắt.
- Cài đặt (Thời gian tưới, Tự bơm, Bơm bồn tối đa) lưu bằng NVS namespace `stlab`, khóa `irr_min`, `tank_on`, `tank_max`
  (không dùng PROP_FLAG_PERSIST: khóa NVS ≤ 15 byte, tên có dấu không lưu được).
- **Lưu ý nâng cấp 1.3.0 → 1.4.0**: tên param đổi hết → **lịch (Schedules) cũ trong app phải tạo lại** (chọn "Tưới cây" = On);
  cài đặt về mặc định (15 / tắt / 3) **1 lần**.
- Đồng bộ: mỗi lần MQTT kết nối/nối lại, firmware báo lại toàn bộ param; các param đổi cùng 1 tick báo gộp 1 lần.
## Hành vi phao / van / bơm
- **Tưới vườn**: bật → van 2 mở ngay → sau **2 s** bơm mới bật. Tắt/hết giờ → bơm tắt trước → sau **2 s** đóng van.
- **Tự bơm lên bồn** (chế độ bật): phao CẠN ổn định → van 1 mở → 2 s sau bơm bật; phao ĐẦY ổn định → dừng.
- Hai việc KHÔNG chạy cùng lúc (loại trừ). Đang tự bơm bồn mà khách bật Tưới cây → chuyển sang tưới (van chồng 2 s); tưới xong, phao còn Cạn → tự bơm tiếp.
- Phao: chỉ nhận mức mới khi giữ nguyên **5 s**. Khởi động = "Chua ro" → coi như ĐẦY (không bơm) tới khi ổn định 5 s.
- Bơm bồn chạy liên tục quá "Bom bon toi da" → dừng, **lỗi phao** + alert "Bon khong bao day sau X phut - kiem tra phao".
  Có lỗi thì không tự chạy lại; xóa khi khách tắt rồi bật lại "Tu bom len bon" hoặc phao báo ĐẦY.
- Chống bật/tắt liên tục: bơm bị khóa **5 s** sau lần tắt (và sau khi có điện); van vẫn mở chờ, hết khóa bơm bật.
- Bấm "Bơm nước lên bồn" khi phao Đầy → từ chối; phao "Chưa rõ" (mới khởi động) → chờ. Đang chạy gặp Đầy → dừng, nút về TẮT.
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
(chạy cả `test_diag`: nhật ký chẩn đoán.) Dùng `gcc` nếu có, không thì `python -m ziglang cc` (`python -m pip install ziglang`). Kết quả mong đợi dòng cuối:
`test_water: 21 ca, ~408000 buoc kiem bat bien, 0 loi -> PASS` (gồm quét ngẫu nhiên 200 000 bước, seed cố định).

## Nhật ký lỗi trên app (từ 1.5.2) – gỡ lỗi từ xa
Thiết bị **"Nhật ký lỗi"** trong app RainMaker, chỉ đọc, không điều khiển gì:
| Mục | Nội dung |
|---|---|
| Lần khởi động | lý do lần khởi động gần nhất + số lần khởi động / số lần mất nguồn |
| Lỗi gần nhất | panic: lần khởi động, phiên bản, task, lý do, backtrace. Chép cả dòng → `decode.ps1 "<dòng đó>"` |
| **Đo phản hồi** (nút, 1.7.0) → **Kết quả phản hồi** | ~10 s: sóng Wi-Fi, ping router 10 gói, gửi 5 gói lên máy chủ RainMaker chờ xác nhận (trung vị), số lần rớt mạng từ lúc khởi động → TỐT / CHẬM / XẤU + lý do. Ngưỡng tự chọn trong `main/net_text.c` (sóng ≤ −70 yếu, ≤ −80 xấu; router > 100 ms; máy chủ > 800 ms). Không đo được đoạn điện thoại → máy chủ |
| **Dòng 01 (mới nhất) … Dòng 12** (1.6.2) | mỗi sự kiện 1 dòng, mới nhất ở trên: `01/01/2027 11:43:05 – Bơm CHẠY, mở van tưới`; ghi lúc chưa có giờ thì suy ra giờ khi có Internet, không suy được thì hiện `lần 3, sau 6 giây` |
| Nhật ký thô (trước 1.6.2: "Nhật ký") | cho kỹ thuật, 1 dòng dài, dạng `lần-khởi-động\|ngày giờ nội dung`: relay, phao, đèn, lệnh từ app/lịch, Wi-Fi, MQTT, `TICK TRE` |
| Sức khỏe | mỗi 5 phút: thời gian chạy, sóng Wi-Fi, RAM, stack còn trống |

**Chép về máy tính:** bấm đúp `pull-log.bat` → `logs/pump-<ngày>.txt`, đọc mỗi 20 s, tự giải mã backtrace, chỉ đọc. Lần đầu tự cài
`esp-rainmaker-cli` 1.17.0 (chính hãng) và mở trang đăng nhập; dùng tài khoản đang điều khiển máy bơm. Phiên đăng nhập ở
`%USERPROFILE%\.espressif\rainmaker`, ngoài repo. Test: `python test/test_pull_log.py`. `TODO` chưa thử với tài khoản thật.

**Phản hồi nhanh (1.7.0):** tắt ngủ Wi-Fi (`WIFI_PS_NONE`, khi Bluetooth đã tắt), keep-alive MQTT 120 → 60 s, gói nhật ký chờ 3 s yên mới gửi.
`TODO` chưa đo trước / sau trên bo thật. Bật **Tưới cây** thì bơm vẫn chờ van mở 2 s – đúng thiết kế, không phải chậm mạng.

Đọc kết quả "Lần khởi động":
- `SUT AP NGUON` hoặc `MAT NGUON` → phần cứng: nguồn 5 V / dây / nhiễu lúc contactor đóng.
- `LOI PHAN MEM` → lỗi code, xem "Lỗi gần nhất". `TREO …` → watchdog, xem dòng nhật ký cuối.
- Dòng cuối trước `BOOT` là `BOM=1 …` → sập ngay lúc đóng relay bơm (dòng này ghi TRƯỚC khi đóng relay).

Nhật ký nằm trong RTC RAM: còn sau reset / panic / watchdog, **mất khi mất nguồn hẳn**. Gửi lên app cách nhau ≥ 15 s và mỗi lần nối lại mạng.
Đã thử trên QEMU (con trỏ hỏng, abort, tràn stack: đúng task + backtrace, nhật ký còn); `TODO` chưa thử trên bo thật.

## Cập nhật firmware từ xa (khách bấm nút)
Tuan sửa code ở nhà → `powershell -ExecutionPolicy Bypass -File release.ps1 -Version x.y.z -Notes "mô tả"`
(tự tăng phiên bản, build, đưa `.bin` + `releases/manifest.json` lên GitHub repo public). ESP32 kiểm bản mới **30 s sau khi MQTT
kết nối** và **mỗi 1 giờ**; nút **Kiểm tra bản mới** kiểm ngay. "Bản mới" hiện: "Đang kiểm tra…", "Đã là bản mới nhất (x.y.z)",
"Có bản x.y.z: … – bấm Cập nhật", "Đang tải 40 %…" (mỗi 10 %, ≥ 3 s), "Đã tải xong … – đang khởi động lại",
"Lỗi cập nhật (…) – vẫn chạy …", "Không kiểm được (mạng?) – đang chạy …"; sau khởi động vào bản mới: "Đã cập nhật lên x.y.z".
- Nút **Cập nhật**: chưa biết có bản mới → kiểm trước, có thì cài luôn. Đang tưới/bơm → từ chối ("tắt rồi bấm lại"). Đang tải → bỏ qua.
  Đang tải: không bắt đầu việc mới (lệnh tưới/bơm bồn bị trả về TẮT); kiểm manifest (không tải) không chặn việc.
- Bản mới không lên được cloud trong 90 s → bootloader quay về bản cũ (rollback); lần khởi động sau "Bản mới" báo "không chạy được – đã quay về".
- Đã thử thật 2026-10-25: 1.1.0 → 1.1.1 → 1.1.2 qua nút trên app, "verified successfully".
- Không cần tài khoản RainMaker của khách. Firmware công khai trên GitHub, không chứa mật khẩu/khóa.

## Hẹn giờ tưới (vd. 6h sáng + 6h chiều)
App → tab **Schedules** → **Add Schedule** → chọn thiết bị "Máy bơm" → hành động **Tưới cây = On** → giờ **06:00** → lặp
**mỗi ngày** → lưu. Tạo thêm 1 lịch **18:00**. Bơm tự tắt sau "Thời gian tưới (phút)".
Muốn sáng/chiều tưới khác thời lượng: thêm lịch **Tưới cây = Off** (vd. 06:20, 18:30); "Thời gian tưới" để dài hơn làm chốt an toàn.
- Múi giờ: firmware mặc định **Asia/Ho_Chi_Minh (UTC+7)** (thư viện mặc định Asia/Shanghai UTC+8 → lệch 1 giờ – đã sửa).
  Đã kiểm 2026-10-25: SNTP đồng bộ, giờ thiết bị 12:08 +07 trùng giờ máy tính.
- Lịch lưu và chạy **trên ESP32**: mất Internet vẫn chạy nếu đã có giờ. Mất điện + mất mạng cùng lúc → chờ có mạng lấy giờ lại
  (mục "Giờ thiết bị" hiện "chua co gio").

Tự tắt do hết giờ → app nhận thông báo "Đã tưới xong (hết X phút)".

## Nối dây
Xem bảng GPIO ở trên (relay bơm GPIO26 jumper **H**, van 1 GPIO33, van 2 GPIO32, phao GPIO25); 5V/GND chung. Nút BOOT (GPIO0): giữ **3 s** = xóa Wi-Fi, **10 s** = reset nhà máy.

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
4. Thử: "Tưới cây" trên app → van 2 mở, 2 s sau bơm bật. Đổi "Thời gian tưới (phút)" = 5 → chờ tự tắt.

## Chưa thử trên phần cứng thật (`TODO`)
- Chưa nạp/đấu thật bản 1.3.0 (2 van + phao): thử van, phao, trình tự bơm trên mạch; chưa phát hành OTA (chờ đấu xong 2 van).
- Module relay jumper H đóng/nhả dứt khoát với GPIO26/27/25.
- GPIO26 không có xung lúc cấp điện/khởi động (đo bằng LED/đồng hồ trước khi nối contactor).
- Assisted claim qua app trên tài khoản dùng thật.
