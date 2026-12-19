# app-tablet – STLab Robot v0.4 (máy tính bảng, cấp 1 mẫu giáo + cấp 2 hub v4)

Web app kéo thả cho bé 5–6 tuổi, khổ ngang, **cài như app** trên iPad (Safari) và Android (Chrome). Một app chung cho:
- **Xe lập trình** (giao thức v1, có lưới 6 × 6 + xe ảo),
- **Mô hình có bộ não** (giao thức v2, khối cắm cổng A–D ▲★●■): Xe lắp ghép, Cún vẫy đuôi, Quạt và đèn,
- **Cún chạm là vẫy** (giao thức v3, thêm khối sự kiện Khi chạm ở cổng C).

HTML/CSS/JS thuần, không framework/CDN/npm. Giao thức: `../protocol/PROTOCOL.md` (mục 1–4 xe, mục 6–9 bộ não, mục 10–11 v3).

## 5 màn (mockup ở `../level-1-preschool/design/mockups/m1..m4`)
| Màn | Nội dung |
|---|---|
| m1 `#screen-home` | "Chọn bạn robot": 5 thẻ + đèn trạng thái (xanh sẵn sàng · xám tắt · cam kiểm tra cổng); thẻ Cún chạm có huy hiệu nút cam |
| m2 `#screen-car` | lưới 6 × 6 + xe ảo, dải lệnh, kho khối |
| m3 `#screen-model` | ảnh mô hình + chú giải cổng + hoạt ảnh (servo lắc, đèn quầng màu, quạt quay, đồng hồ cát); mô hình v3 có 2 dải: chính + sự kiện Khi chạm |
| m4 `#screen-challenge` | làm theo hình: ✓ ở ô đúng, bóng mờ ô chưa đúng, xong → 3 sao + nút qua thử thách kế |
| m5 `#screen-cards` | thẻ giấy A4: 20 thẻ 45 × 45 mm/trang, in cả bộ cho nhóm xếp trước |

## v0.3
- **Chặn Lặp rỗng:** bấm Chạy mà khung Lặp (hoặc Khi chạm) còn trống → không chạy, khối rung + viền đỏ nhấp nháy 1,5 s, đọc "Khung lặp còn trống", bíp nhẹ; ô trống hiện bóng mờ "đặt khối vào đây".
- **Khi chạm (v3):** m3 có dải chính + dải sự kiện bắt đầu bằng khối cam "Khi chạm ●"; chạm dải để chọn dải nhận khối. Sau khi chạy chuỗi chính, app chờ chạm (đồng hồ cát); chạm khối Khi chạm / nút trên ảnh → chạy chuỗi sự kiện; chạm khi đang chạy thì bỏ qua (PROTOCOL 11). Thiết bị thật chỉ báo dog2 "sẵn sàng" khi `hello.proto` có 3 và cổng C là `button`; nhận `event` thì nháy khối Khi chạm.
- **In thẻ giấy (m5):** menu giáo viên (nhấn giữ 1 s) → "In thẻ giấy" → các trang SVG A4 + nút In (`window.print()`); `@media print` chỉ in trang thẻ, mỗi trang một tờ A4.
- **Kéo đổi chỗ:** nhấn giữ 300 ms một khối trong dải rồi kéo ngang để thả vào vị trí mới; kéo ra ngoài dải = xóa; chạm nhanh vẫn chọn như cũ.

Cách dùng: chạm khối trong kho = thêm vào cuối dải; chạm khối trong dải = chọn (có nút xóa); chọn khối lặp rồi chạm kho = thêm vào trong lặp.
Khối đèn/mắt: chạm để chọn màu. Cấp 3: nhấn giữ khối có chấm để đổi n (1–3 / 1–4).
**Menu giáo viên (≡): nhấn giữ 1 giây** – chọn cấp 1/2/3, ô địa chỉ + Nối, Thử thách, trạng thái kết nối.
Mở thẳng một màn (xem thử/chụp ảnh): thêm hash vào URL – `#home`, `#car`, `#model-dog`, `#model-dog2`, `#model-car2`, `#model-fan`,
`#challenge`, `#challenge-fan`, `#cards-dog2`, `#teacher`; thêm `,demo` để có sẵn khối + thiết bị giả (vd `#model-dog2,demo`).

## Cấp 2 – hub chung, giao thức v4 (v0.4, 2026-12-14)
Một bản build, mở app ra là màn **Chọn cấp**: Cấp 1 Mẫu giáo (→ màn nhà cũ, y nguyên) · Cấp 2 (→ màn Soạn) · Cấp 3 (thẻ xám "sắp có").
Lựa chọn lưu `localStorage` (`stlab.cap`); giáo viên đổi cấp bằng **Đổi cấp học** trong menu khóa (nhấn giữ nút khóa 1 giây).
Bố cục B "Hub ở giữa" theo `../level-2-essential/design/app-design-spec.md` (ảnh mockup `app-B-*.png`).
- **Soạn (Hình / Chữ)**: dải hub (ma trận 5×5 sống + 4 cổng ▲★●■) · nền chương trình (chuỗi chính + tối đa 3 chuỗi sự kiện, Lặp lồng 2 mức) ·
  kho khối 4 nhóm màu ở đáy · Chạy xanh / Dừng đỏ bên phải. Chạm kho = thêm (đang chọn Lặp / Khi… thì thêm vào trong); chạm khối = ô chỉnh
  (−/+ theo miền giao thức, cổng, chiều, màu, nốt); kéo đổi chỗ; kéo ra ngoài khung = xóa. Chế độ Chữ = cùng chương trình viết thành câu tiếng Việt.
- **Ma trận**: lưới 5×5 + 6 hình có sẵn + 5 màu → **Xong** ghi vào khối ma trận. **Thiết bị**: 4 thẻ cổng (chọn loại khối khi mô phỏng, nút thử motor/servo/đèn/chạm) + thẻ hub (pin, thử ma trận/loa).
- **Bài học**: 9 bài từ `../level-2-essential/lessons/lessons.json` (nhúng lúc build), sao = `lessonDone` (đủ `required_ops`; chỉ báo xong, **không điểm, không lưu, không so sánh**;
  chương trình từng bài chỉ giữ trong phiên). Mở 1 bài: mục tiêu, cần lấy, Lắp → Cắm cổng → Lập trình → Kiểm tra → Thử thách, an toàn;
  **Tôi đã cắm xong** so cổng với `lesson.ports` (báo cổng sai bằng chữ + màu). **Mở chương trình mẫu** chỉ khi mở khóa giáo viên. Ảnh lắp: ô giữ chỗ "Ảnh lắp – TODO".
- **Chưa nối hub** = mô phỏng `sim4` (hub vẽ sáng, icon cổng động, WebAudio phát nốt, chạm icon khối chạm / nút Chọn = sự kiện). **Đã nối hub** (`hello.kind=="hub"` và `proto` có 4) = gửi `run` v4 qua WebSocket, tô khối theo `step`.
  Khớp cổng sai → khối đỏ, không gửi.
- Hash mở thẳng: `#levels` `#l2` `#l2-text` `#l2-device` `#l2-lessons` `#l2-lesson-<id>` (vd `#l2-lesson-l2-04-railway-gate`) `#l2-matrix`; thêm `,demo` (chương trình bài 4 + cổng giả), `,run` (tự chạy mô phỏng).
- Mã: `src/proto4.js` (validate4/expand4/defaults4/mismatches4, khớp `../protocol/golden-v4.json`), `src/sim4.js` (mô phỏng thuần, `tick(ms)`), `src/lessons.js`, `src/edit4.js`
  (thêm/xóa/đổi chỗ/sửa luôn kiểm lại bằng validate4), `src/ui2.js` + `src/style2.css`. Ảnh duyệt: `review/l2-*.png` (1180 × 820; `l2-2…-1366.png` ở 1366 × 1024).
- TODO: ảnh lắp từng bài; pin % theo `batt_mv` là công thức đề xuất 6,0–8,4 V (2S) chờ số thật; sim: vòng lặp mãi mãi tối thiểu 10 ms/vòng, armed 5 phút; chưa thử cảm ứng kéo thả trên iPad/Android thật.

## Cài mạng hub (v0.5)
Giáo viên đổi Wi-Fi + tên/màu hub ngay trên máy tính bảng (giao thức: `../protocol/PROTOCOL.md` mục 16). Menu giáo viên (nhấn giữ 1 giây) → **Cài mạng hub**; xem thử không cần hub: `#net,demo` (thêm `,confirm` / `,joined` / `,failed` để xem lớp phủ).
1. Vào Wi-Fi `hub-<màu>` của hub trên máy tính bảng, mở `192.168.4.1`.
2. Mở **Cài mạng hub**, bấm **Quét mạng**, chạm tên mạng trường, nhập mật khẩu (mạng không khóa thì để trống).
3. Bấm **Lưu vào hub** – app báo xác nhận và đếm ngược 30 giây.
4. **Nhấn nút Chọn (nút trái) trên hub** để xác nhận; hub nối mạng và báo địa chỉ mới.
5. Chuyển máy tính bảng sang Wi-Fi trường, bấm **Dùng địa chỉ này**.
Đổi tên/màu: chọn 1 trong 6 màu, sửa tên nếu cần, **Lưu tên** (cũng phải nhấn nút Chọn; hub khởi động lại).
An toàn: mật khẩu chỉ nằm trong ô nhập, xóa ngay sau khi gửi, không lưu máy, không ghi log; không có nút Chọn trên hub thì không ai đổi được mạng. Mã: `src/net.js` (logic), `src/uinet.js` (giao diện).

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
src/proto3.js   expand3 / mismatches3 (v3 Khi chạm, khớp golden-v3.json)
src/models.js   MODELS, allModels (thêm dog2), palette, buildDoc2, buildDoc3, checkBeforeRun, moveBlock, canAdd2, modelStatus, CHALLENGES, checkChallenge
src/link.js     reduce (trạng thái kết nối, event/armed) + msgHello/msgRun/msgStop
src/cards.js    cardPages / CARDS_PER_PAGE (thẻ giấy A4 m5)
src/ui.js       giao diện thật (5 màn, WebSocket, TTS vi-VN, WebAudio, hoạt ảnh); dùng simulate/expand/buildDoc v1 từ ../app/src
src/index.html  khung + biểu tượng SVG;  src/style.css  CSS (cỡ tính theo khổ 1180 × 820, co giãn)
build.py        gộp module (bỏ import/export), nhúng CSS/JS/4 ảnh base64 -> index.html + .gz + manifest + biểu tượng
assets/         4 ảnh mô hình + 3 biểu tượng;  tests/  gate (không sửa);  review/  ảnh chụp 4 màn
```
Kích thước chạm ở khổ 1180 × 820: ô kho 150 px, ô dải 120 px, nút Chạy/Dừng 160 px (có sàn px tối thiểu khi màn nhỏ).

## Chưa làm / cần thử trên thiết bị thật
- Chưa thử trên iPad/Android thật và với bộ não thật (phần cứng chưa chốt); giọng đọc vi-VN phụ thuộc máy (không có giọng thì im lặng).
- Thời gian bước v2/v3 là số đề xuất (`TODO` chỉnh khi có phần cứng).
- `armed` 5 phút không chạm (`stopped why:"idle"`) do firmware lo; app chỉ hiển thị trạng thái chờ.
