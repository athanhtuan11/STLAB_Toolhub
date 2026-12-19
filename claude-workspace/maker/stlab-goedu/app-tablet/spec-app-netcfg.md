---
task: goedu-app-netcfg
cwd: maker/stlab-goedu/app-tablet
allow:
  - "src/net.js"
  - "src/uinet.js"
  - "src/ui.js"
  - "src/index.html"
  - "src/style.css"
  - "src/style2.css"
  - "build.py"
  - "README.md"
  - "review/net-*.png"
read: ["maker/stlab-goedu/protocol"]
gate: "node --test \"tests/*.test.mjs\" && python build.py"
timeout_min: 30
max_rounds: 2
executor: auto
---

# Mục tiêu
Thêm màn **Cài mạng hub** vào app máy tính bảng STLab GoEdu: giáo viên đổi Wi-Fi + tên/màu hub bằng máy tính bảng (không cần máy tính).
Giao thức: `../protocol/PROTOCOL.md` **mục 16** (đọc kỹ – nguồn duy nhất). Firmware hub làm song song (không đụng vào).

# Đầu vào
- `../protocol/PROTOCOL.md` mục 16, `../protocol/golden-net.json` (55 ca hợp lệ), `../protocol/make_golden_net.py` (bản tham chiếu Python – chép đúng logic).
- App hiện có: `src/ui.js` (menu giáo viên `#teacher-menu`, `openTeacher`, `showScreen`, `send`, `toast`, `S.link`, hàm nhận thông điệp WS gọi `reduce` ~dòng 942, hash `#teacher` ~dòng 1258),
  `src/link.js` (reduce trạng thái kết nối – KHÔNG sửa), `src/index.html`, `src/style.css`/`style2.css`, `build.py` (gộp module vào 1 file dist).
- Gate có sẵn Claude viết: `tests/net.test.mjs` – **không sửa**, đọc để biết đúng tên hàm/trường.

# Yêu cầu
1. `src/net.js` (thuần, không DOM) export: `ssidOk, passOk, nameOk, colorOk, bars` (đúng `make_golden_net.py`, độ dài theo **byte UTF-8** – dùng `TextEncoder`),
   `msgNetGet, msgNetScan, msgNetSet(ssid, pass), msgNameSet(name, color), msgNetCancel` (chuỗi JSON), `initialNet()` →
   `{info:null, aps:[], scanning:false, phase:'idle', what:null, secs:0, err:null}`, `reduceNet(state, msg)`:
   `net` → info (bỏ mọi trường `pass` nếu có); nếu phase `saved` và `sta` true và `ip` khác rỗng → phase `joined`.
   `net_scan_start` (app tự phát) → scanning true. `net_scan` → aps sắp RSSI giảm dần, scanning false. `confirm` → phase `confirm`, what, secs.
   `net_ok` → phase `saved` (what giữ). `err` với code `confirm_timeout|confirm_cancel|bad_net|bad_name|busy` **khi phase = `confirm`** → phase `failed`, err = code;
   `bad_net`/`bad_name` khi phase `idle` cũng → `failed`. Thông điệp khác → trả **đúng object state cũ**.
2. Màn `<section id="screen-net" class="screen">` (khổ ngang 1180 × 820 và 1366 × 1024, chữ to ≥ 18 px, nút ≥ 48 px – cùng phong cách menu giáo viên hiện có), mở từ nút mới
   `id="btn-tm-net"` "Cài mạng hub" trong `#teacher-menu` (chỉ hiện trong menu khóa giáo viên như các nút khác), hash `#net` (thêm `,demo` = giả `net` + danh sách 4 mạng + không gửi gì).
   Nội dung:
   - **Thẻ trạng thái** từ `net`: tên hub + chấm màu, "Đang ở điểm phát `<ap_ssid>`" nếu `ap`, "Đã vào mạng `<ssid>` – địa chỉ `<name>.local` hoặc `<ip>`" nếu `sta`, "Chưa có Wi-Fi" nếu `ssid` rỗng.
     Chưa nối hub (không có `S.link.hello`): hướng dẫn "Vào Wi-Fi `hub-<màu>` trên máy tính bảng rồi mở 192.168.4.1" và tắt các nút gửi.
     Mở màn → gửi `net_get`.
   - **Chọn mạng**: nút "Quét mạng" (gửi `net_scan`, phát `net_scan_start` vào reduceNet, hiện "Đang quét…"), danh sách mạng (tên, 1–4 vạch theo `bars`, ổ khóa nếu `lock`), chạm để điền ô Tên mạng;
     ô Tên mạng gõ tay được; ô Mật khẩu `type="password"` + nút hiện/ẩn; mạng `lock:false` → ô mật khẩu mờ, gửi `""`.
     Nút **Lưu vào hub**: kiểm `ssidOk/passOk` – sai thì báo chữ đỏ ngay dưới ô (vd "Mật khẩu 8–63 ký tự, không dấu"), không gửi; đúng → `msgNetSet`, **xóa ô mật khẩu ngay sau khi gửi**.
   - **Đổi tên hub**: 6 ô màu (xanh `#2E86DE` → `hub-xanh`, đỏ `#E0453A` → `hub-do`, lá `#27AE60` → `hub-la`, vàng `#F1C40F` → `hub-vang`, tím `#8E44AD` → `hub-tim`, cam `#E67E22` → `hub-cam`),
     chọn màu điền sẵn tên (sửa được), kiểm `nameOk/colorOk`, gửi `msgNameSet`. Ghi chú "Hub sẽ khởi động lại".
   - **Lớp phủ xác nhận** khi phase `confirm`: chữ to "Nhấn nút **Chọn** (nút trái) trên hub để xác nhận", đếm ngược `secs` giây (đếm ở app), nút "Hủy" (gửi `net_cancel`).
     `saved` + what `wifi`: "Đã lưu. Hub đang nối mạng `<ssid>`…"; `joined`: "Hub đã vào mạng `<ssid>`. Chuyển máy tính bảng sang Wi-Fi `<ssid>`, rồi bấm **Dùng địa chỉ này**"
     → nút ghi `<ip>` vào ô địa chỉ thiết bị đang có của app (cùng chỗ lưu với ô địa chỉ + Nối trong menu giáo viên). `saved` + what `name`: "Hub đang khởi động lại…".
     `failed`: thông báo tiếng Việt theo mã (`confirm_timeout` "Hết 30 giây chưa nhấn nút Chọn", `confirm_cancel` "Đã hủy", `busy` "Hub đang chạy chương trình – bấm Dừng trước", `bad_net`/`bad_name` "Hub báo dữ liệu sai") + nút "Thử lại".
3. Nối vào luồng nhận WS: mọi thông điệp hub đi qua `reduceNet` (giữ `S.net`), màn net đang mở thì vẽ lại. Không đổi hành vi `link.js` / màn khác.
4. Mã UI mới nên đặt ở `src/uinet.js` (import vào `ui.js`); `build.py` phải gộp được (xem cách nó gộp `ui2.js`, `proto4.js`). Gate `tests/dist.test.mjs` có thể kiểm cỡ gz – giữ.
5. Ảnh duyệt: `review/net-1-trang-thai.png`, `review/net-2-xac-nhan.png` (1180 × 820, hash `#net,demo`) nếu chụp được bằng trình duyệt headless có sẵn; không chụp được thì ghi TODO, không bịa.
6. README.md app: thêm mục ngắn "Cài mạng hub (v0.5)" (luồng 5 bước, an toàn: mật khẩu không lưu, phải nhấn nút Chọn trên hub).

# Không làm
- Không sửa `tests/*`, `src/link.js`, `../protocol/*`, firmware. Không thêm thư viện/CDN/npm. Không lưu mật khẩu (localStorage, log, console) ở bất kỳ đâu.
- Không đổi số liệu/miền hợp lệ – lấy đúng `make_golden_net.py`.

# Tiêu chí PASS
- Gate exit 0 (mọi test cũ + `tests/net.test.mjs`) và `python build.py` thành công.
- Claude tự kiểm thêm: grep không có `localStorage` chứa pass; hash `#net,demo` mở được; mã không rỗng/giả.
