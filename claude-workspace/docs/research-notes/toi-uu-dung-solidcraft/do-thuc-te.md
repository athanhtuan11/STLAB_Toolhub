# Đo thực tế: thời gian build hub cấp 2 bằng `solidcraft-cli run` đi đâu

Máy đo: i5-13400F (16 luồng), RAM 29,8 GB, Windows 11, SolidCraft CLI bản đang cài ở `C:\Program Files\SolidCraft`.
Ngày đo: 2026-12-09. Không chạy build hub đầy đủ nào; chỉ đo (a) 2 lần build hub đầy đủ do người khác chạy (theo
dấu thời gian file), (b) các JSON tổng hợp nhỏ và các **tập con** lệnh tách từ `build/hub.json` (cap, body, tray riêng,
bỏ export). Mọi lần đo SolidCraft đều chạy 1 tiến trình duy nhất (script chờ máy rảnh), trừ 2 số có ghi "bị chen".
File đo (tạm, trong scratchpad, có thể bị xóa):
`C:/Users/hoang/AppData/Local/Temp/claude/s/344449565623/scratchpad/sc-bench/` (gọi tắt `sc-bench/`): `bench.py`,
`gen.py`, `gen2.py`, `rewrite.py`, `t-*.json` (timings), `prof-*.txt` (profile), `clean.txt`, `rw.txt`.
Cờ đo dùng: `--timings` (ms từng lệnh), `--profile` (bảng span SMLib) – theo `solidcraft-cli run --help`.

**Kết luận một dòng:** ~84 % thời gian là **kiểm hợp lệ SMLib sau mỗi feature** (`--validation each_feature`, mặc định),
và chi phí đó (cùng boolean) **tăng tuyến tính theo độ phức tạp thân** → tổng **O(N²)** theo số lệnh join/cut trên
cùng thân. Khay `tray` (344 lệnh) chiếm ~77 % thời gian. Export STL, `--save` và tạo các thân `x_*` gần như không tốn gì.

## 1. hub.json có bao nhiêu lệnh, theo loại và theo thân?

### Takeaway
764 lệnh: 686 boolean (join/cut) dồn vào 4 thân – `tray` 344, `cap` 155, `cap_asm` 155 (giống hệt cap, chỉ khác z),
`body` 56; 22 thân `x_*` chỉ 1–3 lệnh; 27 `file.export_stl quality=fine`; 1 `inspect.measure`.

### Cited Findings
- Tổng theo loại: `solid.cylinder join` 364, `solid.cylinder cut` 158, `solid.box join` 119, `solid.box cut` 70,
  `solid.box new_body` 22, `solid.cylinder new_body` 3, `file.export_stl` 27, `inspect.measure` 1 — [hub.json](../../../maker/stlab-goedu/level-2-essential/solidcraft/build/hub.json) (đếm bằng script)
- Theo thân: `tray` = box join 82, cylinder join 121, cylinder cut 137, box cut 3 (+1 new) ; `cap` và `cap_asm` mỗi cái
  = cylinder join 120 (núm Ø5,1 cao 1,9 tại z 3,1), box cut 29, cylinder cut 5 (+1 new) ; `body` = box join 32, box cut 9,
  cylinder join 3, cylinder cut 11 (+1 new) ; `x_*` 22 thân, tổng 27 lệnh — [hub.json](../../../maker/stlab-goedu/level-2-essential/solidcraft/build/hub.json)
- Trong `tray`: 117 ống Ø6,5 cao 2,45 join tại z 0 + 113 lỗ Ø4,8 cao 2,5 cut tại z −0,1 (vay kẹp núm) — `sc-bench/rewrite.py` nhóm theo (d, h, z)
- Export: 27 lệnh `quality: "fine"`; `tray` và `body` export 2 lần (stl-hub + asm-hub), `cap` 1 lần, `cap_asm` 1 lần — [hub.json](../../../maker/stlab-goedu/level-2-essential/solidcraft/build/hub.json)
- So sánh: khối đèn cấp 1 (`light-block.json`, 6×6 núm) có 208 lệnh (cylinder join 99, cylinder cut 35, box join 44,
  box cut 12, 9 export) — [light-block.json](../../../maker/stlab-goedu/level-1-preschool/solidcraft/build/light-block.json)

### Inferences
- Khay có 230 lệnh hình trụ lặp cùng kích thước → ứng viên số 1 để gộp (xem mục 3).
- `cap_asm` lặp lại 155 lệnh của `cap` chỉ để có bản dịch z cho kiểm lắp; `build_hub.py` vốn đã dịch STL bằng trimesh
  (`apply_translation`) cho thư mục `hub-asm-tmp`, nên có thể tạo STL lắp ráp từ STL `cap` dịch z thay vì dựng lại.

### Gaps
- hub.json ghi lúc 17:21 còn hub-result.json lần chạy 17:16 có cùng 764 lệnh; không so từng tham số giữa 2 lần.

## 2. Chi phí mỗi lệnh có tăng theo độ phức tạp thân không? Thời gian chia cho phần nào?

### Takeaway
Có. Mỗi join/cut tốn tỉ lệ với số mặt hiện có của thân (khay: 6 ms ở lệnh đầu → ~600 ms ở lệnh cuối, chưa kể kiểm
hợp lệ), nên N lệnh trên 1 thân tốn ~N². 75 % thời gian một lệnh là `solidcore check` (kiểm hợp lệ SMLib), boolean
thật chỉ ~5–6 %. Build hub ~13 phút phần CAD = tray ~10 ph + cap ~1,2 ph × 2 + phần còn lại < 15 s; sau đó Python kiểm
xuyên ~1 ph.

### Cited Findings
**Thời gian thật 2 lần build hub đầy đủ (dấu thời gian file):**
- Lần 1: tiến trình bắt đầu 17:21:01 → toàn bộ 27 STL ghi trong 0,5 s lúc 17:34:04,6–17:34:05,0 → `hub.sc` (36,5 MB) +
  `hub-result.json` xong 17:34:18,7 → tiến trình thoát 17:34:25. Phần dựng hình = **13 ph 03 s**; export ≈ 0,5 s;
  lưu .sc + measure + JSON ≈ 14 s; thoát ≈ 7 s; RAM tiến trình lên ~3,7–3,9 GB — đo bằng `ls --full-time`, `tasklist`
- Lần 2 (17:46:55 → STL 18:00:50 → .sc 18:01:06 → thoát 18:01:16): dựng hình 13 ph 55 s (bị chen bởi vài benchmark nhỏ của tôi ~3 phút đầu), lưu ≈ 16 s
- Tổng cột `ms` trong `hub-result.json` (cờ `--results`) chỉ **124 s** cho 764 lệnh, trong khi dựng hình mất ~783 s →
  cột `ms` của `--results` **không tính** thời gian kiểm hợp lệ — [hub-result.json](../../../maker/stlab-goedu/level-2-essential/solidcraft/build/hub-result.json); xác nhận: tray chạy `--validation off` = 86 s ≈ tổng `ms` tray trong result 85 s (`sc-bench/clean.txt`)

**Tập con thật tách từ hub.json (bỏ export), wall time:**

| Tập con | Số lệnh | `each_feature` (mặc định) | `--validation off` | Tỉ lệ |
|---|---|---|---|---|
| tray | 344 | **602,5 s** | 85,9 s | 7,0× |
| cap (cap_asm như nhau) | 155 | 73,5 s (66,0 s lần profile) | 16,7 s | 4,4× |
| body | 56 | 6,6 s | – | – |
| light-block cấp 1 (so sánh) | 199 | 41,6 s | 11,7 s | 3,6× |

— `sc-bench/clean.txt`, `sc-bench/t-hubtray-ef.json`, `t-hubcap-ef3.json`, `t-light-ef.json`
- Cộng ước lượng: 602,5 + 2 × 73,5 + 6,6 + (x_* < 1 s) ≈ **757 s** so với 783 s đo thật (chênh ~3 %) → chia phần:
  **tray ~77–80 %**, **cap + cap_asm ~19 %** (cap dựng 2 lần = ~73 s thừa), body < 1 %, export < 0,1 %, lưu .sc ~2 %.
- Trong tray (theo cột `ms` không kiểm hợp lệ, tổng 85 s): cylinder cut 47,3 s (137 lệnh, TB 345 ms), cylinder join
  23,7 s (121 lệnh, TB 196 ms), box join 12,5 s (82 lệnh, TB 152 ms), box cut 1,7 s — [hub-result.json](../../../maker/stlab-goedu/level-2-essential/solidcraft/build/hub-result.json)
- Tăng theo vị trí lệnh (cột `ms`, tray): 10 lệnh đầu 6–17 ms, 10 lệnh cuối 344–644 ms; TB theo 5 khúc: 61 / 168 / 236 /
  337 / 437 ms. Cap: 5–20 ms đầu → 278–320 ms cuối — [hub-result.json](../../../maker/stlab-goedu/level-2-essential/solidcraft/build/hub-result.json)

**Benchmark tổng hợp: hộp + N trụ Ø5,1 join lên mặt (lưới 8 mm), wall time:**

| N | each_feature | off | lệnh cuối (ef) |
|---|---|---|---|
| 10 | 0,61 s | 0,27 s | 67 ms |
| 20 | 1,50 s | 0,54 s | 105 ms |
| 40 | 4,79 s | 1,46 s | 197 ms |
| 80 | 17,50 s | 4,64 s | 428 ms |
| 160 | 81,80 s | 13,18 s | 928 ms |

- Mỗi lần N gấp đôi, thời gian ×2,5 → ×3,2 → ×3,7 → ×4,7 (ef); ×2,0 → ×2,7 → ×3,2 → ×2,8 (off) → gần O(N²), phần kiểm
  hợp lệ còn tệ hơn O(N²) ở N lớn — `sc-bench/t-j*-ef.json`, `t-j*-off.json`
- Cắt N lỗ Ø3 xuyên hộp: N = 20/40/80/160 → 1,56 / 5,19 / 19,2 / 80,4 s (ef); N = 80 off 6,6 s — `sc-bench/t-c*.json`
- `--validation each_step` (N = 80) = 18,5 s, không nhanh hơn `each_feature` (17,5 s) — `sc-bench/t-j80-es.json`
- Profile tập con cap thật (66,0 s wall): `solidcore check` **49,6 s (75 %)**, `solidcore bounds` 5,1 s, `SmApiBoolean`
  3,7 s (5,6 %), `kernel mesh` (tessellate mỗi feature) 2,1 s, copy/chuyển BRep (`SmApiBrepCopy`, `FlatFromBrep`,
  `BrepFromFlat`) ~2,6 s — `sc-bench/prof-hubcap.txt`
- Profile N = 40 tổng hợp (4,6 s): `solidcore check` 3,24 s (70 %), `kernel mesh` 0,54 s, `SmApiBoolean` 0,30 s — `sc-bench/prof-join40.txt`
- `--validation` chỉ có 3 giá trị `each_step|each_feature|off`, mặc định `each_feature` — `solidcraft-cli run --help`

**Export STL và --save:**
- Export 1 thân 81 núm (168 mặt): standard 33 ms (706 KB), fine 64 ms (1,57 MB), finest 137 ms (3,36 MB); 10 lần export
  fine liên tiếp ~65 ms/lần — `sc-bench/t-p81-*.json`. Trong hub thật 27 STL ghi xong trong ~0,5 s.
- `--save`: cap thật (.sc 10,0 MB) ef 66,6 s có save so với 73,5 s không save (dao động ±7 s); off: 16,4 s có save vs
  16,7 s không; wall − total_ms ≈ 0,3–0,7 s → lưu .sc 10 MB ≲ 1 s — `sc-bench/rw.txt`, `clean.txt`
- Kích thước .sc theo số feature: 81 trụ join tuần tự → 2,85 MB; cùng hình bằng 1 pattern → 65 KB; cap 155 lệnh → 10 MB;
  hub → 36,5 MB — `sc-bench/*.sc`
- `inspect.measure` cuối: 0,7 s (thân 168 mặt) đến 1,1–4,7 s (cap/tray) — `t-*.json` (lệnh cuối)

### Inferences
- Thủ phạm chính không phải "nhiều lệnh" mà là "nhiều lệnh **trên cùng một thân đã to**", nhân với kiểm hợp lệ full mỗi bước.
  Mọi cách giảm số lệnh boolean trên thân lớn (gộp, pattern) hoặc tắt kiểm hợp lệ khi lặp đều có lợi gấp nhiều lần.
- `--validation off` khi lặp thiết kế: hub ước ~124 s phần CAD thay vì ~13 ph (theo tổng `ms` result). Đánh đổi: không
  còn SMLib full check từng feature → thân hỏng có thể lọt; nên giữ `each_feature` cho bản phát hành.
- Bỏ dựng `cap_asm` (dịch STL cap bằng trimesh như đã làm với hub-asm-tmp) tiết kiệm ~73 s (ef) mà không đổi hình.
- Lưu .sc và export không đáng tối ưu (< 20 s tổng).

### Gaps
- Chưa đo lần build hub đầy đủ với `--validation off` hoặc bản viết lại (theo yêu cầu không chạy build đầy đủ); con số
  toàn hub là cộng từ tập con.
- Không rõ có cách "chỉ kiểm hợp lệ thân cuối" (ví dụ build `off` rồi `eval --validation each_feature` trên .sc) – chưa thử.
- Thời gian thoát tiến trình 7–10 s (giải phóng ~3,9 GB?) – chưa xác minh nguyên nhân.

## 3. Cách nhanh nhất CLI hỗ trợ để làm nhiều feature giống nhau?

### Takeaway
Một sketch nhiều hình tròn + 1 `solid.extrude` (join/cut), hoặc `solid.pattern.rectangular` trên 1 feature: nhanh hơn
join từng cái **~10×** ở 81 núm, hình ra **giống hệt** (cùng số mặt, cạnh, thể tích). Áp vào hub thật (giữ kiểm hợp lệ):
cap 73,5 → 33,3 s, tray 602,5 → 205,6 s; ước toàn hub ~13 ph → **~4,7 ph**; thêm `--validation off` → **< 1 ph**.

### Cited Findings
- CLI có `solid.pattern.rectangular` (`features|bodies|components`, `dir1, count1, spacing1, dir2?, count2?, spacing2?`),
  `solid.pattern.circular`, `solid.pattern.path`, `sketch.pattern.rectangular`, `sketch.circle.center`,
  `solid.extrude` (`sketch`, `distance`, `operation: new|join|cut|intersect`, `targets`), và
  `solid.combine` (`target: body; tools: [body]; operation: join|cut|intersect; keep_tools`) — `solidcraft-cli commands` (634 lệnh, lưu ở `sc-bench/commands.txt`)
- 81 núm Ø5,1 trên hộp 72×72 mm, wall time (ef / off): join từng cái 17,7 s / 5,3 s; sketch 81 tròn + 1 extrude
  2,8 s / 1,2 s; 1 trụ + `solid.pattern.rectangular` 9×9 2,5 s / 1,1 s; 81 thân `new_body` + 1 `solid.combine` 4,4 s /
  1,4 s. Riêng lệnh chính: extrude 1,93 s, pattern 1,61 s, combine 1,87 s (+81 × ~20 ms tạo thân) — `sc-bench/t-a-*.json`
- Cả 4 cách cho cùng thân: 168 mặt, thể tích 19 484,5 mm³ — `sc-bench/r-*.json`
- Viết lại tập con hub thật (chỉ thay nhóm trụ cùng d/h/z bằng sketch + extrude, giữ thứ tự các lệnh khác):
  - cap: 120 núm → 1 sketch + 1 extrude join: ef 73,5 → **33,3 s**, off 16,7 → **10,0 s**
  - tray: 117 ống join + 113 lỗ cut → 2 sketch + 2 extrude: ef 602,5 → **205,6 s**, off 85,9 → **32,7 s**
  - Hình giống hệt bản gốc: cap 364 mặt / 711 cạnh / 30 574,847 mm³ / 24 138,89 mm²; tray 783 mặt / 1 626 cạnh /
    36 878,663 mm³ / 56 189,52 mm², cả hai `closed: true` — `sc-bench/rw.txt`, `sc-bench/r-hub-*.json`
- Ước toàn hub sau viết lại (ef): tray 206 + cap 33 + cap_asm 33 + body 7 ≈ 279 s (~4,7 ph); bỏ thêm cap_asm ≈ 246 s;
  với `--validation off`: 33 + 10 + 10 + ~2 ≈ 55 s — cộng từ các số trên

### Inferences
- Phần còn lại của tray sau viết lại (~206 s ef) chủ yếu là 82 box join (gân/vách) + 24 cut lẻ; gân cùng cao độ có thể
  gộp tiếp thành 1 sketch nhiều hình chữ nhật + 1 extrude (chưa đo).
- Sketch + extrude tiện hơn pattern cho vị trí không đều (lưới núm có lỗ khuyết, ống chỉ ở ô bên trong); pattern gọn
  nhất cho lưới đều. `solid.combine` chậm hơn vì vẫn phải tạo N thân rồi kiểm.
- Trong `brick_lib.Model` có thể thêm hàm kiểu `cyl_many(tgt, op, d, z0, z1, pts)` sinh 1 sketch + 1 extrude; .sc cũng
  nhỏ đi nhiều (2,85 MB → 65 KB ở ví dụ 81 núm).

### Gaps
- Chưa kiểm sketch + extrude với vòng tròn chạm/chồng nhau hay chạm mép thân (ở hub thật hình ra giống hệt nên ổn cho
  các nhóm đã thử).
- Chưa đo `solid.pattern` khi feature gốc nằm trên mặt có lỗ khuyết, và chưa đo sketch rectangle cho gân.

## 4. Chi phí kiểm bằng Python (trimesh `contains()`)?

### Takeaway
~55–60 s mỗi lần build (đo khi máy rảnh), gần như toàn bộ là `tray.contains()` (lưới tray 84 222 tam giác, không có
embree nên dùng ray-triangle thuần Python/numpy). Đây là khoản lớn thứ 3 sau tray và cap.

### Cited Findings
- Vòng kiểm 21 linh kiện `x-*` × 3 thân (4 000 điểm mỗi linh kiện): **54,9 s**; cả script 58,3 s; lần đo đầu (khi có
  SolidCraft chạy song song) 59,1 s, trong đó vs tray 48,7 s, vs body 10,4 s, vs cap 0,01 s — `sc-bench/pyside2.py`, `pyside.py`
- Lưới: tray 84 222 mặt, cap 49 592, body 7 604; nạp 3 lưới 0,16 s; trimesh 5.2.2, `embreex` không cài → `RayMeshIntersector` (ray_triangle) — `sc-bench/pyside.py`
- Ca chậm nhất đều là "vs tray" với toàn bộ 4 000 điểm nằm trong bbox tray (lọc bbox không giúp): x-bms 9,2 s,
  x-sport1j 7,9 s, x-cell-b 5,4 s, …; kết quả đều 0 điểm xuyên — `sc-bench/pyside2.py`
- `body.contains(tray.sample(10000))` 0,09 s; `body.contains(cap.sample(10000))` 1,28 s — `sc-bench/pyside2.py`
- Cùng `tray.contains(4 000 điểm)` gọi 2 lần: 7,6 s rồi 49,0 s (lần đo bị chen CPU) → thời gian dao động mạnh — `sc-bench/pyside.py`

### Inferences
- Cài `embreex` (trimesh tự dùng `ray_pyembree`) hoặc giảm số điểm/thay bằng kiểm hộp–lưới cho các linh kiện là hộp
  12 mặt có thể cắt khoản này xuống vài giây – **chưa đo**.
- Có thể kiểm xuyên ngay trong SolidCraft (`solid.combine operation=intersect keep_tools` rồi đo thể tích) – chưa đo,
  và sẽ thêm boolean trên thân lớn (đắt, xem mục 2).

### Gaps
- `manifold3d` không cài nên chưa so phép giao lưới; chưa thử embree.
- Chưa đo phần trimesh nạp + dịch + ghi lại 13 STL hub-asm-tmp (ước nhỏ, < 1 s theo thời gian nạp lưới).
