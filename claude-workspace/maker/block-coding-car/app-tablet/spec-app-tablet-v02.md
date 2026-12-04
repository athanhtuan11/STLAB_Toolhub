---
task: block-coding-car-app-tablet-v02
cwd: maker/block-coding-car/app-tablet
allow:
  - "src/*.js"
  - "src/index.html"
  - "src/style.css"
  - "build.py"
  - "package.json"
  - "README.md"
gate: "node --test \"tests/*.test.mjs\""
timeout_min: 40
max_rounds: 2
executor: auto
read: ["maker/block-coding-car/protocol", "maker/block-coding-car/app/src", "maker/block-coding-car/design/preschool/mockups", "maker/block-coding-car/design/ui-mockups"]
---

# Mục tiêu
Web app kéo thả cho bé **mẫu giáo 5–6 tuổi** trên **máy tính bảng của trường (iPad Safari + Android Chrome)**, **cài như app**
("Thêm vào màn hình chính" → biểu tượng, toàn màn hình, khổ ngang). Một app chung cho **xe lập trình** (giao thức v1, có lưới
mô phỏng) và **mô hình lắp ghép có bộ não** (giao thức v2: khối cắm cổng A–D). HTML/CSS/JS thuần, không framework, không CDN,
không npm. Thiết bị (xe/bộ não) tự phục vụ app qua Wi-Fi, nên bản build là 1 file HTML + manifest + biểu tượng.

# Đầu vào (chỉ đọc)
- `../protocol/PROTOCOL.md` mục 1–4 (v1 xe) và **mục 6–9 (v2 bộ não) – nguồn duy nhất** cho chương trình, lỗi, bung bước, thời gian bước, WebSocket.
- `../protocol/golden-v2.json` (+ `make_golden_v2.py` = bản tham chiếu Python của v2; `src/proto2.js` phải cho kết quả y hệt).
- `../app/src/sim.js` (`expand`, `simulate` – v1, ĐÃ KIỂM, dùng lại nguyên bằng `import '../../app/src/sim.js'`; KHÔNG chép sửa)
  và `../app/src/program.js` (`buildDoc` v1). `../app/src/ui.js` để tham khảo cách làm lưới/xe ảo/TTS/WebAudio.
- Mockup đã duyệt (ảnh): `../design/preschool/mockups/m1-chon-thiet-bi.png`, `m2-lap-trinh-xe.png`, `m3-lap-trinh-cun.png`,
  `m4-lam-theo-hinh.png`. Màu và icon SVG `<symbol>`: lấy từ `../design/ui-mockups/u1-stage-top.html` (như app v0.1).
- Ảnh có sẵn trong `assets/`: `model-car.jpg`, `model-car2.jpg`, `model-dog.jpg`, `model-fan.jpg` (360 × 270),
  `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` (logo STLab). Không tạo ảnh mới.
- Gate `tests/*.test.mjs` – **KHÔNG sửa**.

# Yêu cầu
## Module (ES module trong `src/`, gate import trực tiếp)
- `src/proto2.js`: `export const SHAPES = {A:'tri',B:'star',C:'circle',D:'square'}`; `export function expand2(doc)` →
  `{ok:true, steps}` | `{ok:false, code}` đúng PROTOCOL mục 7–8 (thứ tự kiểm như mục 7; không sửa `doc`; doc không phải object → `bad_json`);
  `export function duration(step)` (ms, mục 8); `export function mismatches(steps, ports)` (`ports` = `{A:'servo',…}` → mảng id bước
  dùng cổng sai loại, không trùng, theo thứ tự gặp; `wave`↔servo, `spin`↔motor, `light`↔light).
- `src/models.js`:
  - `export const LEVEL_MAX = {1:8, 2:8, 3:12}`.
  - `export const MODELS` theo thứ tự m1: `car` "Xe lập trình" (kind `car`, ports `null`, img `model-car.jpg`),
    `car2` "Xe lắp ghép" (kind `brain`, ports `{A:'motor',B:'motor'}`), `dog` "Cún vẫy đuôi" (`{A:'servo',B:'light'}`),
    `fan` "Quạt và đèn" (`{A:'motor',B:'light'}`); img `model-<id>.jpg`.
  - `export function palette(modelId, level)` → mảng khối mẫu `{op, port?}`:
    car cấp 1 = fwd/back/left/right; cấp 2–3 thêm repeat/sound/eye (như app v0.1).
    Bộ não: mỗi cổng trong `ports` sinh 1 khối (servo→`wave`, light→`light`, motor→`spin`), **riêng `car2`** thay 2 motor bằng
    fwd/back/left/right (không port); cộng `wait`. Cấp 2–3 thêm `repeat`. Cấp 3 = cấp 2 (khác ở chỗ chọn `n` – xem UI).
  - `export function buildDoc2(strip)` → `{v:2, prog}`: id 0,1,2… duyệt trước (khối repeat rồi tới body); `port` chỉ ghi cho
    wave/spin/light; không ghi `n` cho left/right; giữ `n` nếu có ở khối khác; không sửa `strip`.
  - `export function countBlocks2(strip)` (đếm cả repeat và body); `export function canAdd2(strip, block, modelId, level, intoRepeat=false)`:
    khối (op + port) phải có trong `palette(modelId, level)`; tổng < LEVEL_MAX; `intoRepeat` → khối cuối của strip phải là repeat,
    body < 6, không thêm repeat vào repeat.
  - `export function modelStatus(model, hello)` → `{state:'off'|'ready'|'wrong', missing:[]}`: hello null → off; `hello.kind` thiếu = `car`;
    model car cần kind car; model brain cần kind brain và mọi cổng trong `model.ports` có `dev` khớp trong `hello.ports`,
    `missing` = các cổng (theo thứ tự A–D) chưa khớp.
  - `export const CHALLENGES = {car:[…], car2:[…], dog:[…], fan:[…]}` – mỗi mô hình ≥ 3 thử thách `{id, title, level:1|2, target:[strip]}`,
    target 2–6 khối hợp lệ với bảng khối của mô hình ở cấp đó (tiêu đề tiếng Việt ngắn, vd "Cún vẫy 2 lần rồi bật đèn xanh").
  - `export function checkChallenge(strip, target)` → `{marks:[bool theo từng ô target], done}`: so op, port, `n` (áp mặc định theo
    PROTOCOL: v1 cho xe, v2 cho bộ não; cùng mặc định thì coi là bằng), body so đệ quy; `done` = mọi ô đúng và độ dài bằng nhau.
- `src/link.js`: `initialState()` = `{conn:'off', hello:null, ports:[], running:false, stepId:null, err:null}`; `reduce(state, msg)` thuần
  (không sửa state cũ): `open`→connecting; `hello`→on, hello (kind mặc định car), ports; `ports`→cập nhật ports + hello.ports;
  `started`→running, err null; `step`→stepId; `done`/`stopped`→running false, stepId null; `err`→{code,msg}, running false;
  `close`→off, running false; thông điệp lạ → trả nguyên state. `msgHello()`, `msgStop()`, `msgRun(doc)` → chuỗi JSON (`run` mang `v` + `prog`).

## Giao diện (`src/index.html`, `src/style.css`, `src/ui.js`) – theo mockup m1–m4
- Khổ ngang, chạm bằng ngón tay: ô khối kho ≥ 150 px CSS (≈ 21 mm trên iPad), ô dải ≥ 120 px, nút Chạy/Dừng ≥ 160 px tròn;
  `touch-action: manipulation`; không dựa vào hover; chống chọn chữ/kéo ảnh; `user-select:none`.
- `#screen-home` (m1): tiêu đề "Chọn bạn robot", `#model-cards` = 4 thẻ (ảnh, tên, đèn trạng thái theo `modelStatus`: xanh "sẵn sàng",
  xám "tắt", cam "kiểm tra cổng" kèm hình cổng thiếu), dưới mỗi thẻ 3 icon khối tiêu biểu. Chạm thẻ → màn lập trình.
  Dòng nhỏ "Chạm hình để chọn · mỗi bé một lượt".
- `#screen-car` (m2): lưới 6 × 6 `#grid` + xe ảo (dùng `simulate` v1, tô ô đi qua, xe dừng ở mép như v0.1), dải lệnh, kho khối.
- `#screen-model` (m3): `#model-stage` = ảnh mô hình + **chú giải cổng** (ô màu khối + hình ▲★●■ "ổ cùng màu") + hoạt ảnh mô phỏng:
  servo → vòng cung lắc trên ảnh; đèn → quầng sáng màu; motor/quạt → icon quay; wait → đồng hồ cát; bước nào đang chạy thì khối đó sáng.
  Thời gian mỗi bước = `duration()` (mục 8). Khối có cổng mang **hình cổng ở góc trên phải** (▲ ★ ● ■).
- Thanh trên (mọi màn lập trình): `#btn-home` (về m1), `#conn` (ảnh nhỏ + đèn + tên thiết bị + biểu tượng Wi-Fi), `#btn-clear` (xóa dải),
  `#btn-teacher` (≡) mở `#teacher-menu`: chọn cấp `#level-1`/`#level-2`/`#level-3`, ô `#addr` nhập tên/địa chỉ thiết bị (vd `nao-xanh.local`
  hoặc `192.168.4.1`) + nút Nối, nút "Thử thách" (vào m4), dòng phiên bản. Menu giáo viên chỉ mở bằng **nhấn giữ 1 s** (bé chạm nhầm không mở).
- Dải lệnh `#strip`: ô cờ xanh Bắt đầu cố định ở đầu; **chạm khối trong kho = thêm vào cuối** (không cần kéo); chạm khối trong dải = chọn,
  có nút xóa nhỏ; kéo để đổi chỗ là tùy chọn. Ô trống còn lại hiển thị viền nét đứt, ô kế tiếp có dấu ⊕. Khối repeat: chạm khối khi repeat đang
  chọn = thêm vào trong repeat. Cấp 3: khối có `n` hiện chấm/vạch (1–3 hoặc 1–4, KHÔNG hiện chữ số cho cấp 1–2), chạm giữ để đổi.
  Khối `light`/`eye`: chạm đổi màu (vòng màu), không dùng số. Đầy (LEVEL_MAX) → kho mờ đi.
- `#palette` theo `palette(model, level)`, màu nhóm như PROTOCOL (di chuyển xanh dương, đèn/âm tím, điều khiển vàng).
- `#btn-run` (xanh lá, tam giác) và `#btn-stop` (đỏ, vuông) luôn hiện bên phải. Chạy: luôn mô phỏng trên màn; nếu thiết bị `ready` thì
  gửi `run` thật (xe: `buildDoc` v1; bộ não: `buildDoc2`). Bộ não: trước khi gửi gọi `mismatches` với cổng thật – có lỗi thì tô đỏ khối, nói
  "Kiểm tra lại cổng" và không gửi. Xe: mô phỏng chạm mép thì không gửi (như v0.1). Dừng: gửi `stop`, dừng mô phỏng.
- `#screen-challenge` (m4): `#challenge-target` = ảnh mô hình → dãy khối đích; bên dưới dải của bé với ✓ xanh ở ô đúng (`checkChallenge`),
  ô chưa đúng hiện bóng mờ khối đích; xong → 3 sao + âm vui; nút qua thử thách kế.
- Âm/giọng: chạm khối đọc tên tiếng Việt bằng `speechSynthesis` (`vi-VN`, bỏ qua nếu không có giọng); bíp WebAudio ngắn (âm lượng ≤ 0,3).
- Kết nối: trang chạy bằng `http(s):` → tự nối `ws://<location.host>/ws`, gửi `hello`; ô `#addr` cho nối thiết bị khác. Mở file trực tiếp
  (`file:`) → chỉ mô phỏng. Mất kết nối → đèn xám, tự thử lại mỗi 3 s. Không lưu gì ngoài `localStorage` (cấp, địa chỉ), bọc try/catch.
- Lời trên màn tiếng Việt, rất ít chữ (bé chưa đọc) – dùng hình; chữ chỉ cho giáo viên.

## Cài như app (PWA)
- `build.py --out <thư_mục>`: gộp `src/` (bundle module, bỏ import/export, nhúng CSS + JS + 4 ảnh `model-*.jpg` dạng `data:image/jpeg;base64`)
  thành `index.html` + `index.html.gz` (gzip của chính file đó) + `manifest.webmanifest` + chép 3 biểu tượng. Mặc định `--out dist`.
- `<head>`: `<link rel="manifest" href="manifest.webmanifest">`, `<link rel="apple-touch-icon" href="apple-touch-icon.png">`,
  `<meta name="apple-mobile-web-app-capable" content="yes">`, `<meta name="mobile-web-app-capable" content="yes">`,
  `apple-mobile-web-app-status-bar-style`, `apple-mobile-web-app-title` = "STLab", viewport `width=device-width, initial-scale=1,
  viewport-fit=cover`, `theme-color`.
- manifest: `name` "STLab – Lập trình robot", `short_name` "STLab Robot", `lang` "vi", `start_url` "./", `display` "standalone",
  `orientation` "landscape", `background_color`, `theme_color`, icons 192 + 512 (`purpose` "any").
- Service worker: thiết bị phục vụ qua `http://` (không an toàn) nên **chỉ đăng ký khi `isSecureContext`**; bản này không cần file sw
  (có thể bỏ qua đăng ký nếu không có file) – app vẫn chạy được trên http.
- `package.json`: script `test`, `build`. `README.md`: cách chạy thử, cách cài lên iPad/Android ("Chia sẻ → Thêm vào MH chính" / "Cài đặt ứng dụng"),
  cấu trúc file.

# Không làm
- Không sửa `../app/`, `../protocol/`, `tests/`, `assets/`, firmware. Không đổi ngữ nghĩa khối / số thời gian / giới hạn (lấy từ PROTOCOL).
- Không thêm thư viện, CDN, font ngoài, analytics, gọi mạng ngoài thiết bị.
- Không làm m5 (thẻ giấy) – bản sau.

# Tiêu chí PASS
- Gate exit 0 (`node --test "tests/*.test.mjs"`).
- Claude tự kiểm thêm: mở `dist/index.html` trên trình duyệt khổ 1180 × 820 và 1640 × 1140, chụp 4 màn so mockup; chạm thêm khối, chạy mô phỏng xe + cún.
