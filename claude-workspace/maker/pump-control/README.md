# pump-control

Điều khiển máy bơm 220 V 1 pha 2 HP (≈ 1,5 kW) từ xa bằng ESP32-WROOM-32D – công trình cho khách. Quy ước và an toàn: `CLAUDE.md`.

## Quyết định
| Ngày | Quyết định |
|---|---|
| 2026-10-25 | Khách chưa có gì → STLab làm trọn tủ điện + bộ điều khiển; **Tuan tự lắp điện và tự lập trình** |
| 2026-10-25 | Điều khiển qua **ESP RainMaker**, kết nối bằng **Wi-Fi của khách** |
| 2026-10-25 | License/điều khoản RainMaker: Tuan chấp nhận rủi ro, tự giải quyết (không chặn) |
| 2026-10-25 | **Chỉ điều khiển bật/tắt qua Wi-Fi**, bỏ bảo vệ motor; MCB/RCD dùng của nhà khách |
| 2026-12-28 | Thêm **2 van UW-25 thường đóng**: van 1 lên bồn chứa (phao JY-121), van 2 tưới vườn; nguồn giếng khoan (không chống chạy khô) |
| 2026-12-28 | **Khóa liên động**: bơm chỉ chạy khi có van mở ≥ 2 s; tắt bơm trước, 2 s sau đóng van. **Bỏ vị trí TAY** (chỉ TẮT / TỰ ĐỘNG) vì TAY bơm vào van đóng |
| 2026-12-28 | Phao: tiếp điểm khô 3,3 V vào **GPIO25, pull-up trong chip**, không điện trở/tụ (Tuan bỏ RC; bản RC cũ ở `docs/draw_float_wiring.py`); relay 2 kênh cũ hỏng |
| 2026-12-28 | **Không dùng dây đất PE** (Tuan quyết, đã được cảnh báo rò điện ra vỏ motor / trụ đèn) → bắt buộc RCD 30 mA, TEST phải nhảy: `TODO` chưa kiểm |
| 2026-12-29 | **Không dùng công tắc áp KP36** (Tuan quyết): relay bơm COM → thẳng A1 contactor. Van kẹt đóng khi bơm chạy thì không có gì tự ngắt theo áp, chỉ còn hẹn giờ tối đa của firmware (chạy TAY thì không có) |
| 2026-12-30 | Báo giá khách **7.000.000 đ** (chưa VAT), mức sàn 6.000.000 đ, bảo hành 3 tháng; dây điện, đường ống, đèn tính riêng ở phần điện nước sân vườn. Chưa gửi khách |
| 2027-01-01 | **Đèn tự bật theo giờ** (fw 1.6.1, Tuan yêu cầu): 3 mục mới trong thiết bị "Đèn" trên app, mặc định TẮT, 18:00–22:00; chi tiết `firmware/README.md`. `TODO` chưa thử trên bo thật |

## Giai đoạn
| GĐ | Việc | Trạng thái |
|---|---|---|
| 0 | Khảo sát: motor 220 V 2 HP, Wi-Fi có, CB/RCD nhà bỏ qua; còn vẽ trước app + bố trí tủ (`design/`) | khảo sát xong |
| 1 | Firmware RainMaker bật/tắt (`firmware/`, ESP-IDF 5.5) – build sạch; chưa nạp phần cứng | viết xong |
| 2 | BOM tối giản (`docs/bom.md`) | xong |
| 3 | Tuan lắp tủ → thử không tải → có tải, đo dòng khởi động; bàn giao + hướng dẫn khách | chưa |
| 4 | Bàn giao app cho khách | chưa |
| 5 | Firmware 1.3.0: 2 van + phao + khóa liên động (spec `docs/spec-valves-float.md`; test 15 ca PASS; GPIO bơm 26, van 1 33, van 2 32, phao 34) | phát hành OTA 2026-12-28, chưa thử trên mạch |

## Sự cố đang theo dõi
**2026-12-31 – tự bơm lên bồn thì ESP32 khởi động lại liên tục; sau đó đèn không bật/tắt được dù relay vẫn kêu.** Nguyên nhân: **chưa xác định**.
- Firmware 1.5.2 thêm "Nhật ký lỗi" trên app để biết là sụt nguồn hay lỗi code (`firmware/README.md`), và sửa lỗi nhiều task cùng cập nhật app không khóa.
- "Tự bơm lên bồn" được lưu nên sau mỗi lần khởi động lại nó tự bơm tiếp, và giới hạn "Bơm bồn tối đa" đếm lại từ 0.
- Đèn kẹt **sáng** dù relay kêu (Tuan 2026-12-31) → nghi tiếp điểm relay đèn bị dính: `TODO` cắt điện, đo COM–NO khi relay nhả; thông mạch = thay relay.
- Log chép về máy tính bằng `firmware/pull-log.bat`.

### Câu hỏi chờ Tuan
- Có cho firmware tạm ngưng tự bơm khi khởi động lại bất thường 3 lần trong 10 phút không?

## Khảo sát
- Motor: **220 V, 1 pha, 2 HP**. Wi-Fi tại chỗ đặt tủ: **có**. CB/RCD nhà khách: Tuan bỏ qua kiểm.

## Báo giá
`quote/pump-control-quote.xlsx`: sheet `Tinh gia` (nội bộ: vật tư, công, công thức) và `Bao gia khach`. Chỉ xuất PDF sheet `Bao gia khach` để gửi; PDF và bản cũ chỉ ở trên máy, không ghi tên khách vào file Excel vì repo công khai.
```
Chi phí  = vật tư × 1,1 + 3 ngày công × 700.000 + 10 h lập trình × 100.000 + đi lại 200.000 = 5.701.850 đ
Giá vốn  = chi phí × 1,05 (dự phòng bảo hành) = 5.986.943 đ
Giá báo  = giá vốn ÷ 0,85 (lợi nhuận 15 %) ≈ 7.000.000 đ
```
