# Spec firmware 1.4.0 – giao diện tiếng Việt + cập nhật/đồng bộ tốt hơn (Tuan 2026-12-28)

Tuan: "nút phiên bản mới và cập nhật giao diện và đồng bộ kém"; "chỉnh lại giao diện là tiếng Việt hết".
**Không đổi logic điều khiển** (`main/water.c`, khóa liên động, GPIO 26/33/32/34, thời gian 2 s / 5 s). Test `test/run_tests.ps1` phải
vẫn PASS nguyên.

## A. Tên tiếng Việt có dấu (UTF-8) trên app
| Hiện tại | Mới | Kiểu |
|---|---|---|
| node "STLab May bom" | "STLab Máy bơm" | |
| thiết bị "May bom" (+ param Name) | "Máy bơm" | |
| Power (primary) | **"Tưới vườn"** (giữ type `esp.param.power`, UI toggle, primary) | ghi |
| Tuoi (phut) | "Thời gian tưới (phút)" | slider 5–240 bước 5 |
| Con lai (phut) | "Còn lại (phút)" | đọc |
| Tu bom len bon | "Tự bơm lên bồn" | toggle |
| Bom bon toi da (phut) | "Bơm bồn tối đa (phút)" | slider 5–240 bước 5 |
| Muc bon: Can / Day / Chua ro | "Mức bồn": "Cạn" / "Đầy" / "Chưa rõ" | đọc |
| Trang thai | "Trạng thái": "Nghỉ", "Đang tưới", "Đang bơm lên bồn", "Tưới + bơm bồn", "Đang mở van", "Lỗi phao – kiểm tra" (giữ đủ các trạng thái hiện có, chỉ dịch) | đọc |
| Gio thiet bi ("chua co gio (cho Internet)") | "Giờ thiết bị" ("chưa có giờ (chờ Internet)") | đọc |
| Phien ban | "Phiên bản" | đọc |
| Ban moi | "Bản mới" | đọc |
| (mới) | **"Kiểm tra bản mới"** | trigger |
| Cap nhat | "Cập nhật" | trigger |

Mọi alert / chuỗi trạng thái OTA cũng tiếng Việt có dấu (vd "Đã tưới xong (hết 30 phút)", "Bồn không báo đầy sau 60 phút – kiểm tra phao").
File nguồn lưu UTF-8. Ghi chú trong mã vẫn không dấu như cũ.

## B. Lưu cài đặt (sửa lỗi)
RainMaker `PROP_FLAG_PERSIST` dùng **tên param làm khóa NVS (tối đa 15 byte)** → tên dài ("Bom bon toi da (phut)" 21 byte, tên có dấu)
không lưu được. Sửa: **bỏ PROP_FLAG_PERSIST**, tự lưu bằng NVS namespace `"stlab"`, khóa ngắn: `irr_min`, `tank_on`, `tank_max`.
- Khởi động: đọc NVS (thiếu → mặc định 30 / tắt / 60), đưa vào `water` **và** làm giá trị ban đầu của param trước `esp_rmaker_start`.
- `write_cb` hợp lệ → ghi NVS (+ commit) rồi `update_and_report` giá trị đã nhận (sau kẹp 5–240).
- Không đọc khóa cũ của bản 1.3.0 (mất 1 lần, về mặc định – chấp nhận).

## C. Bản mới / Cập nhật
- Kiểm bản mới: **30 s sau khi MQTT kết nối** (sự kiện RainMaker, không phải hẹn cứng 90 s từ lúc boot) và **mỗi 1 giờ** (thay 6 giờ).
- Nút "Kiểm tra bản mới": kiểm ngay.
- Nút "Cập nhật": nếu chưa biết có bản mới → kiểm trước, có thì cài luôn; không có → "Đã là bản mới nhất (x.y.z)".
  Đang có việc (tưới / bơm bồn / bơm chạy) → từ chối: "Đang tưới/bơm – tắt rồi bấm Cập nhật lại". Đang tải → bỏ qua lần bấm.
- "Bản mới" hiển thị rõ: "Đang kiểm tra…", "Đã là bản mới nhất (1.4.0)", "Có bản 1.4.1: <notes> – bấm Cập nhật",
  **"Đang tải 40 %…"** (báo mỗi 10 %, không báo dày hơn 1 lần / 3 s), "Đã tải xong 1.4.1 – đang khởi động lại",
  "Lỗi cập nhật (<lỗi>) – vẫn chạy 1.4.0", "Không kiểm được (mạng?) – đang chạy 1.4.0".
- Sau khi khởi động vào bản mới (OTA vừa xong, xem `esp_ota_get_state_partition` / cờ NVS) → "Đã cập nhật lên 1.4.1".
- Giữ nguyên: rollback 90 s, sha256, manifest URL, không chứa bí mật.

## D. Đồng bộ app
- Khi MQTT **kết nối / kết nối lại**: báo lại toàn bộ param chỉ đọc + trạng thái hiện tại (Trạng thái, Mức bồn, Còn lại, Giờ thiết bị,
  Bản mới, Tưới vườn, Tự bơm lên bồn) để app hiện đúng ngay, không chờ lần đổi sau.
- Trạng thái / Mức bồn / Tưới vườn: báo ngay khi đổi (như hiện tại). "Còn lại": mỗi 30 s khi đang tưới + ngay khi bắt đầu/kết thúc.
- Lệnh từ app bị từ chối (OTA, khóa…) → trả param về đúng giá trị thật bằng `update_and_report`.
- Tránh báo dồn: gộp các param đổi trong cùng 1 tick thành 1 lần báo nếu API cho phép (`esp_rmaker_param_update` cho từng cái rồi
  `esp_rmaker_report_updated_params` / tương đương), không vượt giới hạn báo của RainMaker.

## Gate
1. `test/run_tests.ps1` PASS (logic không đổi).
2. `idf.py build` sạch, `.bin` mới, không warning mới trong `main/`.
3. Kiểm tĩnh: không còn `PROP_FLAG_PERSIST` trong `main/`; mọi khóa NVS tự đặt ≤ 15 byte; không còn chuỗi hiển thị không dấu
   kiểu "Tuoi", "Cap nhat", "Ban moi" trong chuỗi gửi lên app (grep).
4. Không chạy `release.ps1`, không nạp, không sửa PROJECT_VER, không commit (phiên chính làm).

## E. (Tuan 2026-12-28, ƯU TIÊN – sửa logic) 2 nút chọn van, loại trừ nhau
Tuan: "thêm 1 nút Bơm nước lên bồn (ON/OFF), 1 nút Tưới cây (ON/OFF). Bơm lên bồn → van lên bồn mở, van tưới đóng; ngược lại."
Mục này **được phép sửa `main/water.c`** + thêm test; mọi bất biến an toàn cũ vẫn giữ.

| Nút (toggle) | Thay cho | Bật | Tự tắt khi |
|---|---|---|---|
| **"Tưới cây"** (primary, type `esp.param.power`) | "Tưới vườn" | mở van 2 (GPIO32), van 1 đóng, bơm chạy | hết "Thời gian tưới (phút)" (như cũ) |
| **"Bơm nước lên bồn"** (mới) | – | mở van 1 (GPIO33), van 2 đóng, bơm chạy | phao **Đầy** (ổn định 5 s) hoặc hết "Bơm bồn tối đa (phút)" → lỗi phao như cũ |

- **Loại trừ nhau:** bật nút này → nút kia tự TẮT (báo lên app ngay). Không bao giờ chạy cả 2 việc cùng lúc nữa.
- **Chuyển việc khi bơm đang chạy = "mở trước, đóng sau":** mở van mới, chờ `VALVE_LEAD_S` = 2 s, rồi mới đóng van cũ; bơm chạy liên
  tục. Bất biến "bơm bật ⇒ có van mở ≥ 2 s" giữ ở mọi bước (kể cả bấm qua lại dồn dập).
- "Bơm nước lên bồn" khi phao đang **Đầy** → từ chối, nút về TẮT, alert "Bồn đã đầy". Phao **Chưa rõ** (vừa khởi động) → chờ, chưa bơm.
- **"Tự bơm lên bồn"** (chế độ tự động) giữ lại, ưu tiên THẤP: chỉ tự bật "Bơm nước lên bồn" khi phao Cạn **và** "Tưới cây" đang TẮT.
  Đang tự bơm mà khách bật "Tưới cây" → chuyển sang tưới (nút bơm bồn TẮT); tưới xong, phao còn Cạn → tự bơm tiếp.
- Mất điện có lại: cả 2 nút TẮT (không lưu). Lỗi phao: như cũ.
- Trạng thái: "Nghỉ", "Đang tưới cây", "Đang bơm lên bồn", "Đang chuyển van", "Đang mở van", "Lỗi phao – kiểm tra", "Bồn đầy".
- Test thêm: bật tưới → bật bơm bồn (chuyển, bơm không tắt, 2 van chồng ≥ 2 s rồi van 2 đóng); ngược lại; bấm qua lại liên tục < 2 s;
  bơm bồn khi Đầy bị từ chối; tự bơm nhường tưới rồi chạy lại; quét ngẫu nhiên giữ bất biến + **không bao giờ 2 nút cùng BẬT**.
- **Tuan chốt 2026-12-28:** (1) bơm bồn bằng tay vẫn dừng khi phao Đầy – đồng ý; (2) chế độ "Tự bơm lên bồn" **CHỈ bơm lên bồn, KHÔNG
  BAO GIỜ tự bật "Tưới cây"**; tưới cây chỉ khi bấm nút hoặc theo **lịch (Schedules) khách tạo** trên app → "Tưới cây" phải đặt
  được trong lịch (param power, ghi được); (3) mất điện có lại cả 2 nút TẮT – đồng ý.
  Test thêm: chạy chế độ tự bơm dài (phao Cạn/Đầy luân phiên) → "Tưới cây" không bao giờ tự BẬT.
