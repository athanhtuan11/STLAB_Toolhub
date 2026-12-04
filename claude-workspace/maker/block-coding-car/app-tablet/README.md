# app-tablet – STLab Robot v0.2 (máy tính bảng, bản mẫu giáo)

Web app kéo thả cho bé 5–6 tuổi, khổ ngang, **cài như app** trên iPad (Safari) và Android (Chrome). Một app chung cho:
- **Xe lập trình** (giao thức v1, có lưới 6 × 6 + xe ảo),
- **Mô hình có bộ não** (giao thức v2, khối cắm cổng A–D ▲★●■): Xe lắp ghép, Cún vẫy đuôi, Quạt và đèn.

HTML/CSS/JS thuần, không framework/CDN/npm. Giao thức: `../protocol/PROTOCOL.md` (mục 1–4 xe, mục 6–9 bộ não).

## 4 màn (mockup ở `../design/preschool/mockups/m1..m4`)
| Màn | Nội dung |
|---|---|
| m1 `#screen-home` | "Chọn bạn robot": 4 thẻ + đèn trạng thái (xanh sẵn sàng · xám tắt · cam kiểm tra cổng) |
| m2 `#screen-car` | lưới 6 × 6 + xe ảo, dải lệnh, kho khối |
| m3 `#screen-model` | ảnh mô hình + chú giải cổng + hoạt ảnh (servo lắc, đèn quầng màu, quạt quay, đồng hồ cát) |
| m4 `#screen-challenge` | làm theo hình: ✓ ở ô đúng, bóng mờ ô chưa đúng, xong → 3 sao + nút qua thử thách kế |

Cách dùng: chạm khối trong kho = thêm vào cuối dải; chạm khối trong dải = chọn (có nút xóa); chọn khối lặp rồi chạm kho = thêm vào trong lặp.
Khối đèn/mắt: chạm để chọn màu. Cấp 3: nhấn giữ khối có chấm để đổi n (1–3 / 1–4).
**Menu giáo viên (≡): nhấn giữ 1 giây** – chọn cấp 1/2/3, ô địa chỉ + Nối, Thử thách, trạng thái kết nối.
Mở thẳng một màn (xem thử/chụp ảnh): thêm hash vào URL – `#home`, `#car`, `#model-dog`, `#model-car2`, `#model-fan`,
`#challenge`, `#challenge-fan`, `#teacher`; thêm `,demo` để có sẵn khối + thiết bị giả (vd `#model-dog,demo`).

## Chạy thử
```
node --test "tests/*.test.mjs"      # gate (logic + giao diện thật + bản build)
python build.py                     # -> dist/ (hoặc: python build.py --out <thư_mục>)
```
Mở `dist/index.html` trực tiếp (`file:`) = chỉ mô phỏng, không nối thiết bị. Khi trang được thiết bị (xe/bộ não) phục vụ qua `http:`
thì app tự nối `ws://<host>/ws` và gửi `hello`; mất kết nối tự thử lại mỗi 3 s. Thiết bị khác: nhập địa chỉ (vd `nao-xanh.local`,
`192.168.4.1`) ở menu giáo viên rồi bấm Nối. Ngoài thiết bị chỉ lưu `localStorage` (cấp, địa chỉ).

## Cài lên máy tính bảng
Thiết bị phục vụ `dist/` qua Wi-Fi (`index.html` hoặc `index.html.gz`, `manifest.webmanifest`, 3 biểu tượng), rồi:
- **iPad (Safari):** mở địa chỉ thiết bị → nút Chia sẻ → **Thêm vào MH chính** → mở từ biểu tượng STLab (toàn màn hình).
- **Android (Chrome):** mở địa chỉ → menu ⋮ → **Cài đặt ứng dụng** (hoặc Thêm vào màn hình chính).
Service worker chỉ đăng ký khi `isSecureContext` (https/localhost) và có file `sw.js`; trên `http://` của thiết bị app vẫn chạy bình thường (không offline-cache).

## Cấu trúc
```
src/proto2.js   expand2 / duration / mismatches (v2, khớp golden-v2.json)
src/models.js   MODELS, palette, buildDoc2, canAdd2, modelStatus, CHALLENGES, checkChallenge
src/link.js     reduce (trạng thái kết nối) + msgHello/msgRun/msgStop
src/ui.js       giao diện thật (4 màn, WebSocket, TTS vi-VN, WebAudio, hoạt ảnh); dùng simulate/expand/buildDoc v1 từ ../app/src
src/index.html  khung + biểu tượng SVG;  src/style.css  CSS (cỡ tính theo khổ 1180 × 820, co giãn)
build.py        gộp module (bỏ import/export), nhúng CSS/JS/4 ảnh base64 -> index.html + .gz + manifest + biểu tượng
assets/         4 ảnh mô hình + 3 biểu tượng;  tests/  gate (không sửa);  review/  ảnh chụp 4 màn
```
Kích thước chạm ở khổ 1180 × 820: ô kho 150 px, ô dải 120 px, nút Chạy/Dừng 160 px (có sàn px tối thiểu khi màn nhỏ).

## Chưa làm / cần thử trên thiết bị thật
- Kéo thả để đổi chỗ khối (tùy chọn trong đặc tả) – hiện chỉ chạm thêm/xóa.
- Chưa thử trên iPad/Android thật và với bộ não thật (phần cứng chưa chốt); giọng đọc vi-VN phụ thuộc máy (không có giọng thì im lặng).
- Thời gian bước v2 là số đề xuất (`TODO` chỉnh khi có phần cứng).
- m5 (thẻ giấy) để bản sau.
