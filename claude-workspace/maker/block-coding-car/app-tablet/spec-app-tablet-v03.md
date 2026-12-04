---
task: block-coding-car-app-tablet-v03
cwd: maker/block-coding-car/app-tablet
allow:
  - "src/*.js"
  - "src/*.css"
  - "src/*.html"
  - "build.py"
  - "package.json"
  - "README.md"
  - "dist/**"
gate: "python build.py --out dist && node --test \"tests/*.test.mjs\""
timeout_min: 30
max_rounds: 2
executor: auto
read: ["maker/block-coding-car/protocol"]
---

# Mục tiêu
App máy tính bảng v0.2 → **v0.3**: (a) chặn Chạy khi khung Lặp rỗng, (b) khối **"Khi chạm"** theo giao thức v3 + mô hình mẫu "Cún chạm là vẫy",
(c) **m5 thẻ giấy**: trang in A4 các khối để cả nhóm xếp trước, (d) kéo để đổi chỗ khối trong dải. Giữ nguyên mọi thứ v0.2 đang PASS.

# Đầu vào (chỉ đọc)
- `../protocol/PROTOCOL.md` **mục 10–11 (v3)** – nguồn duy nhất cho `when_touch`, `on`, mã lỗi, `event`, `armed`. `../protocol/make_golden_v3.py` = bản tham chiếu Python; `src/proto3.js` phải cho kết quả y hệt `golden-v3.json`.
- `spec-app-tablet-v02.md` (bố cục, cỡ chạm, màu nhóm, quy tắc chung vẫn áp dụng). Code hiện có trong `src/`.
- Gate: `tests/*.test.mjs` – **KHÔNG sửa** (gồm `tests/v03.test.mjs` mới: đọc kỹ, là đặc tả chính xác của các hàm).

# Yêu cầu
## Module (gate import trực tiếp)
- `src/proto3.js`: `expand3(doc)` → `{ok:true, main:[...], on:{C:[...]}}` hoặc `{ok:false, code}` – thứ tự kiểm đúng PROTOCOL mục 10
  (dùng lại hằng/hàm của `proto2.js`, không chép lệch). `mismatches3(doc, res, ports)` như `make_golden_v3.py`.
- `src/models.js` (giữ nguyên `MODELS` 4 thẻ và mọi hàm cũ): `allModels()` = `MODELS` + `{id:'dog2', name:'Cún chạm là vẫy', kind:'brain', proto:3,
  ports:{A:'servo',B:'light',C:'button'}, img:'model-dog.jpg'}`; `palette()` tìm trong `allModels()`, cổng `button` → khối `{op:'when_touch', port}`;
  `buildDoc3(strip, events)` (events = `[{port, body}]`), `checkBeforeRun(strip, events=[])`, `moveBlock(strip, from, to)` – đúng như test.
- `src/link.js`: giữ `initialState()` y hệt; `reduce` thêm: `event` → `lastEvent:{port, run, at:Date.now()}`; `done` có `armed` → `armed:true`;
  `stopped`/`close` → `armed:false`; `msgRun(doc)` thêm khóa `on` chỉ khi `doc.v === 3`.
- `src/cards.js`: `CARDS_PER_PAGE = 20`; `cardPages(id, level, copies=2)` → mảng chuỗi SVG A4 (`width="210mm" height="297mm" viewBox="0 0 210 297"`),
  lưới 4 cột × 5 hàng thẻ 45 × 45 mm (lề trái/phải 15, trên 10, khoảng cách 0 – đường cắt chung), mỗi thẻ `<g class="card" data-op="…">` có
  `<rect class="card-edge" … width="45" height="45">` nét đứt xám + nền màu nhóm nhạt + icon giống ô khối trong app (vẽ lại bằng SVG, không ảnh ngoài)
  + hình cổng ▲★●■ ở góc nếu khối có cổng + số lần (chấm) nếu có `n`. Thẻ `data-op="start"` (cờ xanh Bắt đầu) + mọi khối của `palette(id, level)`, mỗi loại `copies` bản.
  Khối Lặp: thẻ khung chữ U 45 × 45 có chỗ trống ở giữa (trẻ đặt thẻ khác vào trong).

## Giao diện
- **Lặp rỗng**: bấm Chạy mà `checkBeforeRun` không ok → KHÔNG chạy, khối Lặp rỗng (hoặc khối Khi chạm rỗng) rung + viền đỏ nhấp nháy 1,5 s,
  đọc "Khung lặp còn trống" (`speechSynthesis` vi-VN nếu có), bíp nhẹ. Ô trống trong khung Lặp hiện hình bóng mờ "đặt khối vào đây".
- **Khi chạm** (thẻ m1 thứ 5 "Cún chạm là vẫy", ảnh cún + huy hiệu nút cam): màn m3 có **2 dải**: dải chính (cờ xanh) + dải sự kiện bắt đầu bằng
  khối cam "Khi chạm ●" (cổng C). Chạm khối trong kho thêm vào dải đang chọn (chạm dải để chọn, viền sáng). Màu nhóm sự kiện: cam `#F28C28`.
  Mô phỏng: sau khi Chạy chuỗi chính, hiện "đang chờ chạm" (đồng hồ cát nhỏ); chạm vào khối Khi chạm hoặc hình nút trên ảnh mô hình → chạy dải sự kiện;
  chạm khi đang chạy thì bỏ qua (như PROTOCOL 11). Thiết bị thật: chỉ hiện thẻ dog2 "sẵn sàng" khi `hello.proto` có 3 và cổng C là `button`; nhận `event` → nháy khối Khi chạm.
- **m5 thẻ giấy**: menu giáo viên (nhấn giữ 1 s) thêm nút "In thẻ giấy" → `#screen-cards` hiện các trang `cardPages(model, level)` + nút In (`window.print()`)
  + nút Quay lại; CSS `@media print` chỉ in các trang SVG (mỗi trang 1 tờ A4, `@page { size: A4; margin: 0 }`), ẩn mọi thứ khác.
- **Kéo đổi chỗ**: nhấn giữ 300 ms một khối trong dải rồi kéo ngang (pointer events, hợp chạm) → thả vào vị trí mới (`moveBlock`); kéo ra ngoài dải = xóa (như nút xóa cũ).
  Chạm nhanh vẫn = chọn như v0.2.
- `package.json` version `0.3.0`; README: thêm mục v0.3 (Lặp rỗng, Khi chạm, in thẻ giấy, kéo đổi chỗ).
- `dist/` build lại bằng `python build.py --out dist` (gz phải còn ≤ giới hạn của `tests/dist.test.mjs`).

# Không làm
- Không sửa `tests/`, `assets/`, `../protocol/`, `../app/`, firmware. Không đổi ngữ nghĩa/số thời gian (lấy từ PROTOCOL). Không thêm thư viện/CDN/font ngoài/gọi mạng ngoài.
- Không thêm nhân vật dẫn chuyện, không chấm điểm/lưu kết quả trẻ (sao chỉ báo hoàn thành như v0.2).

# Tiêu chí PASS
- Lệnh gate exit 0 (mọi test cũ + `v03.test.mjs`).
- Claude tự kiểm ảnh: m1 có 5 thẻ, m3 dog2 có 2 dải, Lặp rỗng bị chặn, trang thẻ giấy.
