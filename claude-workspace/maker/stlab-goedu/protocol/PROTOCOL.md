# Giao thức + ngữ nghĩa khối – block-coding-car v1

Claude chốt 2026-11-16. **Nguồn duy nhất** cho firmware (`firmware/car/main/prog.c`) và app (`app/src/sim.js`).
Ca kiểm chung: `golden.json` (sinh bằng `make_golden.py` – bản tham chiếu Python của chính đặc tả này).
Đổi ngữ nghĩa → sửa file này + `make_golden.py` → chạy lại → cả 2 gate phải PASS lại.

## 1. Chương trình (JSON)
```json
{"v": 1, "prog": [ {"id": 0, "op": "fwd", "n": 2}, {"id": 1, "op": "repeat", "n": 2, "body": [ {"id": 2, "op": "left"} ]} ]}
```
| op | Nhóm (màu) | `n` | Ý nghĩa |
|---|---|---|---|
| `fwd` | di chuyển (xanh dương) | 1–4, mặc định 1 | Tiến n ô (1 lần chạy liền) |
| `back` | di chuyển | 1–4, mặc định 1 | Lùi n ô |
| `left` | di chuyển | bỏ qua | Quay trái 90° tại chỗ |
| `right` | di chuyển | bỏ qua | Quay phải 90° tại chỗ |
| `sound` | âm thanh/đèn (tím) | 0–2, mặc định 0 | 0 bíp · 1 còi xe · 2 nhạc vui (~1 s) |
| `eye` | âm thanh/đèn | 0–5, mặc định 0 | màu mắt: 0 đỏ · 1 xanh lá · 2 xanh dương · 3 vàng · 4 tím · 5 tắt |
| `repeat` | điều khiển (vàng) | 2–4, mặc định 2 | Lặp `body` n lần |

Quy tắc hợp lệ (vi phạm → lỗi, KHÔNG chạy gì):
- `v` phải = 1 (`bad_version`); `prog` là mảng không rỗng (`empty`). JSON hỏng / thiếu `prog` → `bad_json`.
- `id`: số nguyên 0–999, không trùng trong toàn chương trình kể cả trong `body` (`dup_id`; thiếu/sai kiểu → `bad_arg`).
- `op` lạ → `bad_op`. `n` không phải số nguyên hoặc ngoài khoảng → `bad_arg`.
- `repeat`: `body` là mảng 1–6 khối (`empty_repeat` nếu rỗng/thiếu, >6 → `too_many_blocks`), **không lồng** `repeat` (`nested_repeat`).
- Tổng số khối (đếm cả khối `repeat` và khối trong `body`) ≤ **12** (`too_many_blocks`).
- Không giới hạn riêng số bước: 12 khối + repeat ≤ 4 + body ≤ 6 ⇒ tối đa 40 bước.
- Khóa lạ trong khối: bỏ qua. Ca kiểm lỗi trong golden mỗi ca chỉ có đúng 1 vi phạm.

## 2. Bung thành bước (expand)
Duyệt theo thứ tự; `repeat` bung `body` n lần, **bản thân khối repeat không sinh bước**.
Mỗi bước = `[id, op, arg]`: `arg` = n đã áp mặc định với `fwd/back/sound/eye`; `arg` = 0 với `left/right`.
Xe gửi `{"t":"step","i":<chỉ số bước>,"id":<id>}` khi BẮT ĐẦU mỗi bước → app tô sáng khối `id`.

## 3. Mô phỏng trên lưới (chỉ app)
- Lưới 6 × 6 ô (1 ô = 150 mm thật). `x` cột 0–5 trái→phải, `y` hàng 0–5 trên→dưới. Hướng `N E S W` (N = lên trên).
- Xuất phát mặc định `{x:0, y:5, h:"N"}` (góc dưới trái, mặt hướng lên).
- `fwd n`: đi từng ô theo hướng; `back n`: đi từng ô ngược hướng (mặt giữ nguyên). `left`: N→W→S→E→N; `right`: ngược lại.
- Ô kế tiếp ra ngoài lưới → **dừng chương trình**, `edge = id` khối đó, xe đứng ở ô hợp lệ cuối cùng (không chạy bước sau).
- `sound`, `eye`: không đổi vị trí.
- `trace` = vị trí `[x, y, h]` SAU mỗi bước đã chạy xong (bước gặp mép: ghi vị trí đã dừng, rồi kết thúc).
- App chỉ bật nút **Chạy xe thật** khi mô phỏng không gặp mép (xe thật không biết mép thảm).

## 4. WebSocket `ws://<xe>/ws` (JSON text, 1 thông điệp / frame)
App → xe:
| `t` | Trường | Xe làm |
|---|---|---|
| `hello` | – | trả `hello` |
| `run` | `prog` (mảng như mục 1) | kiểm + bung; lỗi → `err`; đang chạy → `err busy`; pin yếu → `err batt_low`; OK → `started` rồi chạy |
| `stop` | – | dừng ngay (≤ 50 ms), nhả cuộn, tắt loa → `stopped why:"client"` |
| `dry` | `prog` | chỉ kiểm + bung, KHÔNG chạy → `dry` hoặc `err` (để so khớp với app) |
| `cal` | `steps_cell`, `steps_90` (số nguyên 1000–8000 / 500–4000) | lưu NVS → `cal` (giáo viên chỉnh) |

Xe → app:
| `t` | Trường |
|---|---|
| `hello` | `name` (vd `robot-do`), `color` (`#RRGGBB` màu thân), `fw` (`0.1.0`), `batt_mv`, `busy` (bool), `steps_cell`, `steps_90` |
| `started` | `n` (số bước) |
| `step` | `i`, `id` |
| `done` | – (chạy hết, đã nhả cuộn) |
| `stopped` | `why`: `client` \| `button` \| `batt` \| `wifi` |
| `err` | `code` (mã ở mục 1, hoặc `busy`, `batt_low`, `bad_msg`), `msg` (tiếng Việt ngắn cho giáo viên) |
| `dry` | `steps`: mảng `[id, op, arg]` |
| `cal` | `steps_cell`, `steps_90` |
| `batt` | `mv` – gửi mỗi 5 s tới mọi client |

- Nhiều app cùng mở 1 xe: mọi client nhận `step/done/stopped/batt`; chỉ 1 chương trình chạy một lúc.
- Mất kết nối client đang chạy: **xe vẫn chạy hết** chương trình (bé còn nút Dừng trên xe), không dừng giữa chừng.

## 5. Xe thật (firmware)
- 28BYJ-48 nửa bước (8 pha), 2 motor chạy cùng lúc, đồng bộ bước (cùng số bước, cùng nhịp).
  Tiến: 2 bánh lăn về trước (motor trái và phải gắn đối xứng → chiều quay ngược nhau, đặt bằng `DIR_LEFT`/`DIR_RIGHT` trong `pins.h`).
  Quay trái tại chỗ: bánh trái lùi, bánh phải tiến, mỗi bánh `steps_90` bước.
- Mặc định (tính từ BOM, `TODO` hiệu chỉnh trên thảm thật): `steps_cell = 4054` (150 mm / (π·48 mm) × 4076 bước/vòng),
  `steps_90 = 1231` (vết bánh 58 mm theo CAD: π·58 mm / 4 / (π·48 mm) × 4076). Lưu NVS namespace `car`.
- Tốc độ: khởi động 200 bước/s, tăng tuyến tính tới tối đa 500 bước/s trong 300 bước đầu, giảm đối xứng cuối đoạn
  (giới hạn kéo vào > 600 Hz theo datasheet – không vượt 500). Nghỉ 300 ms giữa 2 bước.
- **Nhả cuộn** (4 chân về 0) khi xong/dừng/lỗi. Nút Dừng (GPIO13, kéo lên nội, chống dội 30 ms) dừng mọi lúc kể cả khi không có Wi-Fi.
- Pin (chia áp 1/2 → GPIO1 ADC1, có hiệu chỉnh ADC): `batt_mv` = mV ở pin. < **4400 mV** → từ chối `run` (`batt_low`);
  đang chạy < **4200 mV** liên tục 2 s → dừng (`stopped why:"batt"`). `TODO` chỉnh ngưỡng khi đo xe thật (NiMH 1,1 / 1,05 V/cell).
- Âm thanh I2S MAX98357A: tự sinh âm (không file), biên độ ≤ 30 % để bảo vệ tai trẻ. Mắt WS2812 ×2 (RMT, `led_strip`).
- Màu mắt trạng thái (khi không chạy chương trình): xanh lá = Wi-Fi OK chờ lệnh · xanh dương nhấp nháy = đang nối Wi-Fi ·
  vàng = chế độ điểm phát (AP) · đỏ nhấp nháy = pin yếu. Độ sáng ≤ 25 %.
- Wi-Fi: STA theo NVS (`wifi` / `ssid`, `pass`), nạp bằng lệnh UART `WIFI <ssid>\t<pass>` (như esp32-s3-cam). Không có cấu hình
  hoặc 20 s không nối được → bật AP `robot-<màu>` (không mật khẩu, IP 192.168.4.1) để dạy không cần mạng lab.
- Tên: NVS `car`/`name` (mặc định `robot-do`), `color` (mặc định `#E0453A`); lệnh UART `NAME <ten> <#mau>`. mDNS `<name>.local`.
- HTTP: `/` = app (gzip nhúng flash), `/ws`, `/info` (JSON như `hello`), `POST /ota` (khóa `X-OTA-Key`, như esp32-s3-cam), rollback bật.

---

# v2 – Bộ não có cổng + khối cắm cáp RJ45 (bản mẫu giáo, Claude chốt 2026-12-04)
Áp dụng cho thiết bị `kind:"brain"` (bộ não bản mẫu giáo – phần cứng chưa chốt, xem `level-1-preschool/design/brain-options.md`).
Xe lập trình (`kind:"car"`) giữ **nguyên v1** ở trên. App máy tính bảng (`app-tablet/`) nói cả 2 bản.
Số thời gian là **mặc định đề xuất, `TODO` chỉnh khi có phần cứng**; app dùng cùng số để mô phỏng.

## 6. Cổng
- Tối đa 4 cổng `"A"`–`"D"`. Mỗi cổng có **hình** để bé nhận (in trên khối + góc khối lệnh trong app):
  A `tri` ▲ · B `star` ★ · C `circle` ● · D `square` ■.
- Loại khối cắm ở cổng (`dev`): `servo` · `light` · `motor` · `none` – bộ não đọc điện trở ID (form-spec 3.2, TODO firmware).

## 7. Chương trình v2
```json
{"v": 2, "prog": [ {"id": 0, "op": "wave", "port": "A"}, {"id": 1, "op": "light", "port": "B", "n": 3},
                   {"id": 2, "op": "repeat", "n": 2, "body": [ {"id": 3, "op": "wave", "port": "A", "n": 2} ]} ]}
```
| op | Nhóm (màu) | `port` | `n` (mặc định) | Ý nghĩa | Thời gian 1 bước |
|---|---|---|---|---|---|
| `wave` | chuyển động (xanh dương) | servo | 1–3 (1) | vẫy n lần (90° → 150° → 30° → 90°) | 1,0 s × n |
| `spin` | chuyển động | motor | 1–3 (1) | motor quay tới n giây rồi dừng | 1,0 s × n |
| `fwd` `back` | chuyển động | – | 1–3 (1) | xe lắp ghép: motor cổng A (bánh trái) + B (bánh phải) cùng tiến/lùi n giây | 1,0 s × n |
| `left` `right` | chuyển động | – | bỏ qua | quay tại chỗ (A lùi + B tiến / ngược lại) | 0,6 s |
| `light` | đèn (tím) | light | 0–5 (0) | màu đèn: như `eye` v1 (0 đỏ · 1 xanh lá · 2 xanh dương · 3 vàng · 4 tím · 5 tắt) | 0,3 s |
| `wait` | điều khiển (vàng) | – | 1–3 (1) | chờ n giây | 1,0 s × n |
| `repeat` | điều khiển | – | 2–4 (2) | lặp `body` n lần (như v1) | – |

Quy tắc hợp lệ = v1 (mục 1) với các thay đổi:
- `v` phải = 2 (`bad_version`). `op` ngoài bảng trên → `bad_op` (v2 KHÔNG có `sound`, `eye`).
- `wave`, `spin`, `light`: `port` bắt buộc, là `"A"`–`"D"` → sai/thiếu → `bad_port`. Op khác: `port` bị bỏ qua.
- Thứ tự kiểm trong 1 khối: kiểu khối → `op` → `id` (bad_arg/dup_id) → `port` → `n` → `body`.
- Giới hạn khối, `repeat`, `body`, lồng: y như v1 (≤ 12 khối, body 1–6, không lồng).
- **Khớp cổng – loại khối** (vd `wave` ở cổng đang cắm đèn) chỉ kiểm khi chạy thật: bộ não trả `err port_mismatch`
  (`msg` nêu cổng). App kiểm trước bằng `ports` trong `hello` và tô đỏ khối sai cổng.

## 8. Bung bước v2
Như mục 2, mỗi bước = `[id, op, port, arg]`: `port` = `""` với op không dùng cổng; `arg` = n đã áp mặc định
(`left/right` → 0). Thời gian bước theo bảng mục 7 (`left/right` 0,6 s; `light` 0,3 s; còn lại 1,0 s × arg) – hàm
`duration(step)` trả mili giây. Bộ não gửi `step` như v1 khi bắt đầu mỗi bước.

## 9. WebSocket bộ não `ws://<bo-nao>/ws`
Như mục 4, khác:
- `hello` (bộ não → app): `kind:"brain"`, `name`, `color`, `fw`, `batt_mv`, `busy`, `ports`: `[{"p":"A","shape":"tri","dev":"servo"}, …]`.
  Xe v1 gửi thêm `kind:"car"` (thiếu `kind` → app coi là `car`).
- Bộ não gửi `ports` (cùng định dạng) mỗi khi cắm/rút khối → app cập nhật đèn cổng.
- `run` nhận chương trình v2; mã lỗi thêm `bad_port`, `port_mismatch`. Không có `cal`.
- Dừng (`stop`, nút trên bộ não, mất pin): mọi motor dừng, servo giữ vị trí, đèn tắt.

---

# v3 – Sự kiện cảm biến chạm (ĐỀ XUẤT, Claude 2026-12-04 – `TODO` chốt khi có khối cảm biến thật)
Chỉ **mở rộng**: v1 (xe) và v2 (bộ não) giữ nguyên, bộ não nhận cả `v:2` lẫn `v:3`. Bản tham chiếu: `make_golden_v3.py` → `golden-v3.json`.

## 10. Cổng + chương trình v3
- `dev` thêm `"button"` (khối cảm biến chạm – nút CyberBrick XA008 trong khối, `level-1-preschool/solidcraft/build_touch_block.py`).
- Chương trình = chuỗi chính `prog` (chạy khi bấm Chạy) + tối đa **2** chuỗi sự kiện `on`:
```json
{"v": 3, "prog": [ {"id": 0, "op": "light", "port": "B", "n": 1} ],
 "on": [ {"id": 10, "op": "when_touch", "port": "C", "body": [ {"id": 11, "op": "wave", "port": "A", "n": 2} ]} ]}
```
| op | Nhóm (màu) | `port` | Ý nghĩa |
|---|---|---|---|
| `when_touch` | sự kiện (cam) | button | khối mở đầu chuỗi: "khi chạm khối ở cổng X thì chạy `body`" – chỉ được nằm trong `on` |

Quy tắc hợp lệ = v2 (mục 7) với các thay đổi:
- `v` phải = 3 (`bad_version`). `on` không có = `[]`; `on` không phải mảng → `bad_json`; > 2 phần tử → `too_many_events`.
- `prog` được rỗng **nếu** `on` không rỗng; cả hai rỗng → `empty`.
- Phần tử `on`: không phải object → `bad_json`; `op` ≠ `when_touch` → `bad_event`. Thứ tự kiểm: `op` → `id` (bad_arg/dup_id) → `port` (`bad_port`)
  → trùng cổng với chuỗi trước (`dup_event`) → `body` (thiếu/rỗng → `empty_event`; > 6 khối → `too_many_blocks`) → từng khối trong `body` như chuỗi chính
  (được có 1 `repeat`, không lồng).
- `when_touch` trong `prog` hoặc trong `body` → `bad_op`.
- `id` không trùng trên **mọi** chuỗi; tổng số khối mọi chuỗi (đếm cả `when_touch`) ≤ **12** (`too_many_blocks`). Kiểm `prog` trước, rồi `on` theo thứ tự.
- Khớp cổng: `when_touch` cần cổng `dev:"button"` – sai → app tô đỏ, bộ não trả `err port_mismatch` khi `run`.

## 11. Bung bước + chạy v3
- Bung: `{"main": [bước…], "on": {"C": [bước…]}}`, mỗi bước như mục 8 `[id, op, port, arg]`; khối `when_touch` không sinh bước.
- Sau `run` OK: `started` (`n` = số bước chuỗi chính) → chạy chuỗi chính (có thể 0 bước) → `done` có `armed:true` nếu có `on`.
- **Đang chờ chạm (armed)**: tới khi `stop`, nút Dừng, `run` mới hoặc **5 phút** không chạm (`TODO` chỉnh) → `stopped why:"idle"`.
- Mỗi lần nhấn nút (sườn nhấn, chống dội 30 ms – `TODO` theo nút thật) bộ não gửi `{"t":"event","ev":"touch","port":"C","run":<bool>}`.
  `run:true` khi không chuỗi nào đang chạy → chạy chuỗi của cổng đó (gửi `step` như mục 8, xong gửi `{"t":"done","chain":"C","armed":true}`).
  Đang chạy chuỗi nào (kể cả chuỗi chính) → `run:false`, **bỏ qua, không xếp hàng** (bé thấy rõ: chạm khi cún đang vẫy thì không có gì).
- Nút ở cổng không có chuỗi `when_touch`: vẫn gửi `event` (`run:false`) để app nháy cổng.
- Chuỗi chính dùng thời gian mục 8; app mô phỏng chạm bằng cách chạm vào khối "Khi chạm" hoặc hình cổng trên mô hình.
- Mã lỗi thêm: `bad_event`, `dup_event`, `empty_event`, `too_many_events`. `hello`/`ports` thêm `"proto":[2,3]` (thiếu → app coi bộ não chỉ nói v2, ẩn khối Khi chạm).

---

# v4 – HUB CHUNG (4 cổng, ma trận 5×5, 2 nút, loa) – cấp 2 trở lên (Claude chốt 2026-12-14, Tuan: 1 hub cho mọi cấp)
Thiết bị `kind:"hub"` nói **v2, v3, v4** (chương trình cấp 1 chạy y nguyên trên hub). App cấp 2 gửi v4. Bản tham chiếu: `make_golden_v4.py` → `golden-v4.json`
(app `app-tablet/src/proto4.js` và firmware phải cho **cùng kết quả** từng ca). Sơ đồ dây: `hardware/hub-wiring.yaml`. Số thời gian = mặc định, `TODO` chỉnh khi có hub thật.

## 12. Hub, cổng, khối
- Cổng `"A"`–`"D"` như mục 6 (▲ ★ ● ■). `dev`: `servo` · `light` · `motor` · `button` · `none` (sau: `motor_enc`, `color`, `distance` – chưa có, `TODO`).
- Trên hub: **ma trận 5×5** (LED màu, 1 màu cho cả hình), **nút Chạy** (bắt đầu/dừng chương trình đang nạp), **nút Chọn** (lập trình được), **loa** (nốt nhạc).
- `hello` (hub → app) như mục 9 + `kind:"hub"`, `proto:[2,3,4]`, `hub:{"matrix":true,"sound":true,"buttons":["run","sel"],"imu":false}`.

## 13. Chương trình v4
```json
{"v": 4,
 "prog": [ {"id": 0, "op": "matrix", "img": "0101000000100011000101110", "color": 3},
           {"id": 1, "op": "repeat", "n": 3, "body": [
              {"id": 2, "op": "motor_on", "port": "A", "dir": 1, "speed": 50, "secs": 1},
              {"id": 3, "op": "sound", "note": 4, "secs": 0.5} ]} ],
 "on":   [ {"id": 10, "op": "when_btn", "btn": "sel", "body": [ {"id": 11, "op": "light", "port": "B", "color": 1} ]},
           {"id": 12, "op": "when_touch", "port": "C", "body": [ {"id": 13, "op": "servo", "port": "D", "angle": 150} ]} ]}
```
| op | Nhóm (màu) | Tham số (mặc định) – miền | Ý nghĩa | Thời gian (ms) |
|---|---|---|---|---|
| `motor_on` | chuyển động (xanh dương) | `port` motor; `dir` 1 \| -1 (1); `speed` 10–100 bước 10 (50); `secs` 0 \| 0,5–10 bước 0,5 (1) | motor quay `dir` với `speed` % trong `secs` giây rồi dừng; `secs` 0 = quay mãi (không chờ) | secs × 1000 |
| `motor_off` | chuyển động | `port` motor | dừng motor | 0 |
| `drive` | chuyển động | `dir` `"fwd"`\|`"back"`\|`"left"`\|`"right"` (`"fwd"`); `secs` 0,5–10 (1); `speed` 10–100 (50) | xe 2 motor: **A = bánh trái, B = bánh phải** (cả 2 phải là motor); trái = A lùi B tiến | secs × 1000 |
| `servo` | chuyển động | `port` servo; `angle` 0–180 bước 10 (90) | quay servo tới góc | 500 |
| `light` | đèn & âm (tím) | `port` light; `color` 0–5 (0) | màu đèn khối (bảng mục 7: 5 = tắt) | 300 |
| `matrix` | đèn & âm | `img` chuỗi 25 ký tự `0`/`1` (hàng trên trước, trái → phải); `color` 0–4 (3) | hiện hình trên ma trận | 200 |
| `matrix_off` | đèn & âm | – | tắt ma trận | 0 |
| `sound` | đèn & âm | `note` 0–14 (0 = Đô C4 … 7 = Đô C5 … 14 = Đô C6, gam Đô trưởng); `secs` 0,25 \| 0,5 \| 1 \| 2 (0,5) | phát nốt | secs × 1000 |
| `wait` | điều khiển (vàng) | `secs` 0,5–10 bước 0,5 (1) | chờ | secs × 1000 |
| `repeat` | điều khiển | `n` 2–10 hoặc 0 = **mãi mãi** (2); `body` 1–10 khối | lặp | – |
| `wait_touch` | điều khiển | `port` button | chờ tới khi chạm khối chạm | tới khi có sự kiện |
| `wait_btn` | điều khiển | `btn` `"sel"` | chờ tới khi nhấn nút Chọn | tới khi có sự kiện |
| `when_btn` | sự kiện (cam) | `btn` `"sel"`; `body` | khi nhấn nút Chọn – **chỉ trong `on`** | – |
| `when_touch` | sự kiện | `port` button; `body` | khi chạm khối chạm (như v3) – **chỉ trong `on`** | – |

Quy tắc hợp lệ (thứ tự kiểm như v2/v3: kiểu khối → `op` → `id` → tham số theo thứ tự cột "Tham số" → `body`):
- `v` = 4 (`bad_version`); `prog` phải là mảng (`bad_json`); `on` thiếu = `[]`, không phải mảng → `bad_json`.
- `op` ngoài bảng → `bad_op`; `when_*` trong `prog`/`body` → `bad_op`; op khác `when_*` trong `on` → `bad_event`.
- `id` số nguyên ≥ 0, không trùng trên mọi chuỗi (`bad_arg` / `dup_id`). Tham số thiếu → lấy mặc định; sai kiểu/ngoài miền/sai bước → `bad_arg`
  (số so sánh với sai số 1e-9). `port` không phải `"A"`–`"D"` → `bad_port`. `drive` không có `port`.
- `repeat`: `body` thiếu/rỗng → `empty`; > 10 khối → `too_many_blocks`; lồng **tối đa 2 mức** (`repeat` trong `repeat`), mức 3 → `too_deep`.
  `body` của `when_*`: như `repeat` (thiếu/rỗng → `empty_event`), được chứa `repeat` (2 mức tính từ đó).
- `on` ≤ **3** chuỗi (`too_many_events`); trùng (`when_btn` cùng `btn`, `when_touch` cùng `port`) → `dup_event`.
- Tổng số khối mọi chuỗi (kể cả `repeat`, `when_*`) ≤ **40** (`too_many_blocks`). `prog` rỗng chỉ hợp lệ khi `on` không rỗng; cả hai rỗng → `empty`.
- Khớp cổng – loại khối (vd `servo` ở cổng đang cắm đèn, `drive` khi A/B không phải motor) chỉ kiểm khi chạy: hub trả `err port_mismatch`,
  app kiểm trước bằng `ports` và tô đỏ khối.

## 14. Chạy v4
- Hub/app **thông dịch cây** (không bung trước vì có `repeat` mãi mãi và `wait_*`). Mỗi khối bắt đầu → hub gửi `{"t":"step","id":<id>}`.
- `motor_on` `secs` 0: motor chạy tiếp, chương trình đi tiếp ngay. Hết `prog` → `{"t":"done","armed":<bool>}`; motor đang quay vẫn quay nếu có chuỗi sự kiện (armed), không thì dừng hết.
- Sự kiện: như mục 11 – chạm/nhấn khi đang chạy chuỗi khác → `run:false`, bỏ qua. `{"t":"event","ev":"btn","btn":"sel","run":<bool>}`.
  Armed tối đa 5 phút không có sự kiện (`TODO`) → `stopped why:"idle"`.
- Dừng (app `stop`, **nút Chạy khi đang chạy**, pin yếu): mọi motor dừng, servo giữ, đèn khối + ma trận tắt → `stopped`.
- **Nút Chạy khi đang rảnh**: chạy lại chương trình nạp gần nhất (lưu RAM) → bé chạy được không cần máy tính bảng.
- Bung để kiểm (golden + mô phỏng): `expand4(prog)` trả danh sách `[id, op, ms]` theo thứ tự chạy cho chuỗi **không có** `repeat` mãi mãi / `wait_*`
  (có thì trả `null`); `ms` theo cột "Thời gian" (`motor_on` secs 0 → 0). Tổng = `sum(ms)`.
- Mã lỗi thêm: `too_deep`. Golden-v4: ≥ 40 ca (hợp lệ + từng mã lỗi + bung).

## 15. Chốt thêm v4 (Claude 2026-12-14, sau khi làm app – firmware theo đúng)
- Thứ tự kiểm đầu tài liệu: `v` (`bad_version`) **trước** `prog` (`bad_json`) – khác v3; golden-v4 là chuẩn.
- `repeat` body thiếu/rỗng → `empty` (v4 không có `empty_repeat`); `too_deep` kiểm trước `body`. `expand4` chỉ bung `prog`, bỏ qua `on`.
- `mismatches4(doc, ports)`: khối có `port` cần đúng `dev` (motor_on/off → motor, servo → servo, light → light, wait_touch/when_touch → button);
  `drive` cần **cả A và B** là motor. Định nghĩa chuẩn trong `make_golden_v4.py`.
- Pin % từ `batt_mv` (2S): 6 000 mV = 0 %, 8 400 mV = 100 %, tuyến tính, kẹp 0–100 – `TODO` chỉnh theo đường xả cell thật.
- `repeat` mãi mãi: mỗi vòng tối thiểu 10 ms (chống treo khi body toàn khối 0 ms).

## 16. Cài mạng hub từ app (Claude 2026-12-19, Tuan chọn "cài Wi-Fi hub từ app")
Mục đích: giáo viên đổi Wi-Fi + tên hub bằng máy tính bảng, không cần máy tính + `wifi-setup.py`. Mở rộng v4 – không đổi mục 1–15.
Luồng thường: hub chưa có Wi-Fi (hoặc 20 s không nối được) → bật **điểm phát mở** `hub-<màu>` (mục 5) → máy tính bảng vào điểm phát, mở `http://192.168.4.1`
→ menu giáo viên → **Cài mạng hub** → chọn mạng trường + mật khẩu → **nhấn nút Chọn trên hub để xác nhận** → hub nối mạng trường (điểm phát vẫn bật) và báo IP mới.

App → hub:
| `t` | Trường | Hub làm |
|---|---|---|
| `net_get` | – | trả `net` cho client hỏi |
| `net_scan` | – | quét Wi-Fi không chặn (~3 s) → `net_scan` gửi **mọi client**; đang quét thì không quét lại (kết quả gửi chung) |
| `net_set` | `ssid`, `pass` | kiểm `ssid_ok`/`pass_ok` (sai → `err bad_net`); đang chạy chương trình → `err busy`; OK → **chờ xác nhận** (dưới) với `what:"wifi"` |
| `name_set` | `name`, `color` | kiểm `name_ok`/`color_ok` (sai → `err bad_name`); đang chạy → `err busy`; OK → chờ xác nhận với `what:"name"` |
| `net_cancel` | – | đang chờ xác nhận → hủy, `err confirm_cancel`; không chờ → bỏ qua |

Chờ xác nhận (chặn người lạ trong điểm phát mở đổi mạng):
- Hub gửi `{"t":"confirm","what":"wifi"|"name","secs":30}` cho mọi client, **ma trận hiện dấu ?** (`"0111010001001100000000100"`, màu 3) + đèn nút nháy nhanh.
- **Nhấn nút Chọn** trong 30 s → lưu NVS → `{"t":"net_ok","what":...}` (mọi client) → áp dụng:
  `wifi` = nối STA mới như lệnh UART `WIFI` (`sta_apply`, điểm phát vẫn bật); `name` = khởi động lại sau 1 s (tên mới cho mDNS + điểm phát).
- **Nhấn nút Chạy** hoặc `net_cancel` → `err confirm_cancel`; hết 30 s → `err confirm_timeout`. Xong/hủy → ma trận tắt, đèn nút về trạng thái thường.
- Trong lúc chờ: nút Chọn/Chạy **không** làm việc thường (không gửi `event`, không chạy lại); `run` → `err busy`. `net_set`/`name_set` mới thay yêu cầu cũ, đếm lại 30 s.

Hub → app:
| `t` | Trường |
|---|---|
| `net` | `name`, `color`, `ssid` (đã lưu, `""` = chưa có – **không bao giờ gửi mật khẩu**), `sta` (bool, đã có IP), `ip` (IP STA hoặc `""`), `ap` (bool), `ap_ssid` |
| `net_scan` | `aps`: `[{"ssid","rssi","lock"}]` – tối đa 12, mạnh trước, bỏ tên rỗng + trùng tên (giữ mạnh nhất); `lock` = có mật khẩu |
| `confirm` | `what`, `secs` |
| `net_ok` | `what` |
Hub gửi `net` cho **mọi client** khi STA có IP hoặc mất kết nối (app đang ở điểm phát thấy ngay IP mới).

Hợp lệ (bản tham chiếu `make_golden_net.py` → `golden-net.json`, độ dài tính theo **byte UTF-8**):
- `ssid_ok`: 1–32 byte, không byte < 0x20 hay 0x7F (được dấu tiếng Việt, dấu cách). `pass_ok`: `""` (mạng mở) hoặc 8–63 ký tự ASCII 0x20–0x7E.
- `name_ok`: a–z 0–9 `-`, 1–24 ký tự (như UART `NAME`). `color_ok`: `#RRGGBB`. Vạch sóng app: RSSI ≥ −55 → 4, ≥ −67 → 3, ≥ −75 → 2, còn lại 1.
- Mã lỗi thêm: `bad_net`, `bad_name`, `confirm_cancel`, `confirm_timeout`.

An toàn / riêng tư: điểm phát mở + WebSocket không mã hóa → mật khẩu Wi-Fi đi dạng rõ trong sóng gần hub lúc cài (chấp nhận cho lớp học;
`TODO` điểm phát có mật khẩu). Hub và app **không lưu/không in/không gửi lại** mật khẩu (app xóa ô mật khẩu sau khi gửi). Nút Chọn xác nhận = phải cầm hub thật.
