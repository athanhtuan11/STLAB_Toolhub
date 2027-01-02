# roller-door – mở / đóng cửa cuốn từ xa bằng ESP32 + ESP RainMaker (công trình cho khách)

ESP32 làm **bộ nút bấm thứ hai** của motor cửa cuốn 4 dây G R W Y, theo sơ đồ "Double button switch" trên tem motor
(`roller-door-motor-4wire` trong `tools/parts-library`). Nút tường và cần nhả tay vẫn dùng như cũ.

## An toàn – đọc trước
- **Cửa đóng có thể kẹp người, trẻ em, xe.** Chưa có cảm biến vật cản; chưa biết motor có tự dừng khi chạm vật cản không.
  Chỉ bấm ĐÓNG khi **nhìn thấy cửa** (tận mắt hoặc qua camera).
- 4 dây G R W Y **có thể là 220 V**: cắt CB motor, thử không điện bằng đồng hồ rồi mới chạm. Relay phải chịu 250 V AC.
- Không nối dây nào của motor vào chân ESP32. Cắm USB thì ngắt nguồn 5 V ngoài (chỉ 1 nguồn một lúc).
- Ai có tài khoản app thì mở được cửa nhà: dùng tài khoản của chủ nhà, mật khẩu riêng.

## Đấu dây
![Sơ đồ đấu dây](docs/img/wiring.png)

Hình chỉ có trên máy; vẽ lại: `python docs/draw_wiring.py` (tự kiểm mạch trước khi vẽ).

Ở nút tường chỉ **tháo 1 dây: Y**. Cực vừa tháo gọi là **X**; W, R, G giữ nguyên và chỉ nối thêm nhánh.

| Relay 5 V (kích mức CAO, jumper H) | GPIO | COM | Chân dùng | Để trống |
|---|---|---|---|---|
| LÊN | 26 | W | **NO** → Y (từ motor) | NC |
| DỪNG | 33 | Y (từ motor) | **NC** → X (nút tường) | NO |
| XUỐNG | 32 | X (nút tường) | **NO** → G | NC |

ESP32 mất điện hoặc hỏng: LÊN và XUỐNG hở, DỪNG vẫn thông → nút tường chạy bình thường.
Sơ đồ theo "Double button switch" trên tem, **chưa đo trên motor thật**. Lắp motor bên kia thì W và G đổi nhau (LÊN thành XUỐNG).

## App ESP RainMaker
| Mục | Ý nghĩa |
|---|---|
| Mở cửa | nhấn DỪNG 0,8 s → nghỉ 1 s → nhấn LÊN 0,8 s |
| Dừng | nhấn DỪNG ngay, hủy lệnh đang chờ |
| Đóng cửa | nhấn DỪNG 0,8 s → **chờ 3 s (bấm Dừng để hủy)** → nhấn XUỐNG 0,8 s |
| Trạng thái | **lệnh đã gửi**, không phải vị trí cửa (chưa có cảm biến) |
| Kiểm tra bản mới, Cập nhật | cập nhật firmware từ xa |

Mỗi lệnh MỞ / ĐÓNG gửi 1 thông báo về điện thoại. Không có lịch hẹn giờ: cửa không tự đóng.

## Thử tại chỗ (theo thứ tự)
1. Chưa nối motor: bấm từng nút trên app, nghe relay, đo thông mạch đúng bảng trên.
2. Cắt điện motor, đo và nhận dạng 4 dây; ghi điện áp giữa các dây khi có điện.
3. Nối motor, cửa ở **giữa** hành trình, một người đứng cạnh nút tường: thử MỞ → DỪNG → ĐÓNG → DỪNG.
4. Thử đảo chiều khi cửa đang chạy; rút điện ESP32, thử lại nút tường.

## Câu hỏi chờ Tuan
- [ ] Nhấn rồi thả nút tường: cửa chạy tiếp hay dừng ngay? Dừng ngay (kiểu nhấn giữ) thì firmware phải sửa.
- [ ] Điện áp giữa các dây G R W Y?
- [ ] Motor có tự dừng khi chạm vật cản không?
- [ ] Có đủ 3 kênh relay 5 V kích mức cao chưa?

## Trạng thái
Xem `firmware/` (ESP-IDF 5.5.4). Test logic: `firmware/test/run_tests.ps1`. Nạp USB: `firmware/flash.ps1 -Port COM6`.
Phát hành từ xa: `firmware/release.ps1 -Version x.y.z -Notes "..."` (kênh riêng, không chung máy bơm).
Hồ sơ từng khách (PoP, MAC) ở `customers/`, chỉ trên máy.
