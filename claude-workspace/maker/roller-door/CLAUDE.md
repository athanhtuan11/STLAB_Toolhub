# roller-door – cửa cuốn điều khiển từ xa (ESP32 + RainMaker, công trình cho khách)

Đọc `README.md` trước (an toàn, đấu dây, câu hỏi chờ).

- Logic ở `firmware/main/door.c` (thuần, có test). Bất biến, không nới: tối đa 1 relay đóng; mọi lệnh MỞ/ĐÓNG đi qua DỪNG;
  DỪNG luôn được nhận; ĐÓNG chờ 3 s hủy được; có điện lại = không relay nào đóng.
- **Không bật** schedule / scene / điều khiển tự động, không bật `CONFIG_ESP_RMAKER_MQTT_PERSISTENT_SESSION` (lệnh đóng cũ có thể tới trễ).
- App chỉ nói "đã gửi lệnh", không nói cửa đang mở/đóng khi chưa có cảm biến vị trí.
- Tách hẳn `maker/pump-control` (bo, manifest OTA). `ota_pull.c` chép từ đó: sửa lỗi một bên thì xem bên kia.
- Không đưa tên khách, PoP, MAC lên git: chỉ ghi trong `customers/` (đã ignore).
