# Gate khối bộ não: chạy lại nhanh sau khi sửa số nhỏ

Phạm vi: `maker/stlab-goedu/level-1-preschool/solidcraft/build_brain_block.py` (bản v0.2 trong working tree, 2026-12-12),
`brick_lib.py`, `run_all.py`, `tools/cad-export/export_cad.py`. **Chỉ đọc**: không chạy SolidCraft, không chạy build.
Số thời gian lấy từ file kết quả và dấu thời gian file của lần build 2026-12-12 ~15:32. Không có số đo mới.
Đọc trước: [khả năng CLI](kha-nang-cli.md), [đo thực tế hub](do-thuc-te.md), [báo cáo hub](../../reports/toi-uu-dung-solidcraft.md).

Ký hiệu nguồn:
- [bb:N] = `build_brain_block.py` dòng N
- [lib:N] = `brick_lib.py` dòng N
- [ec:N] = `tools/cad-export/export_cad.py` dòng N
- [cmds:N] = `bench-scripts/commands.txt` dòng N (bản lưu `solidcraft-cli commands`, CLI 0.40.1)
- [mtime] = dấu thời gian file trong `solidcraft/`, `stl-brain/`, `asm-brain/`, `build/`

**Kết luận một dòng:** khoản chậm nhất **không phải SolidCraft** mà là gate trimesh `contains()` (~5 ph, theo mtime).
55/66 mục kiểm là số học thuần, đã tính xong **trước** khi gọi SolidCraft, nên tách được chế độ `--checks-only` chạy vài giây.

## 1. Thời gian đi đâu (ước từ file có sẵn)

### Takeaway
Một lần build ≈ **8 ph**: CAD ~2,5 ph (ước), xuất STL + lưu `.sc` ~21 s, gate trimesh **~5 ph 10 s**.
Không có `runs.jsonl` cho stlab-goedu: build bộ não chưa bọc `tools/metrics/runlog.py`.

### Cited Findings
- `build/brain-block.json` có 549 lệnh: `solid.cylinder` 403, `solid.box` 122, `file.export_stl` 23, `inspect.measure` 1.
  Theo thân: `tray` 243, `cap` 107, `cap_asm` 107, `body` 50, 18 thân `x_*` mỗi thân 1–2 lệnh. [đếm `build/brain-block.json`]
- Cột `ms` trong `build/brain-result.json` cộng được 24,3 s: tray 18,6 s, cap 2,35 s, cap_asm 2,27 s, body 1,0 s. [đếm `brain-result.json`]
  Cột này **không tính** thời gian kiểm hợp lệ. Ở hub, tray có `ms` 91,9 s nhưng wall 602,5 s (×6,6), còn cap là 16,6 s so với 73,5 s (×4,4). [đếm `hub-result.json`], [do-thuc-te.md]
- Mốc thời gian [mtime], ngày 2026-12-12:
  - 15:32:00,8 → 15:32:16,8: 23 lần `file.export_stl` (khoảng 16 s). Tray STL 24,5 MB = 489 748 tam giác, cap 277 074, body 104 226.
  - 15:32:21,7: lưu `brain-block.sc` (10,5 MB).
  - 15:32:22,6 → 15:32:23,2: trimesh dời STL tầng mạch lên vị trí lắp. [bb:191-194]
  - **15:37:33,6**: ghi `stl-brain/colors.json`. Dòng này chạy ngay sau vòng `contains` [bb:195-203], nên vòng `contains` mất ~310 s.
  - 15:37:40: `brain-block.json` bị ghi lại nhưng `brain-result.json` không đổi, tức là lần chạy kế tiếp bị ngắt giữa chừng.
- Gate trimesh hỏi tổng cộng 80 000 điểm: 5 linh kiện × 6000 điểm × 2 lưới, cộng 20 000 điểm của khay so với tầng mạch. [bb:197-201]
  Lưới đích là tray (490 k tam giác) và body (104 k). Máy dùng trimesh 5.2.2, chưa có `embreex`, nên chạy backend `trimesh.ray.ray_triangle` (numpy thuần). [kiểm import tại máy]
- Skill có ghi: "`contains` chậm, đừng lấy > 10 000 điểm". Dòng [bb:201] đang lấy 20 000 điểm. [`custom/skills/stlab-brick-block/SKILL.md`, mục Quy tắc hình học]

### Inferences
- CAD ước ≈ tray 18,6 × 6,6 + cap 2,3 × 4,4 × 2 + body ~6 ≈ **150 s**. Số này chưa đo (`TODO`).
- Lưới STL rất dày do `quality="fine"` [lib:76] (chord = 5e-5 × cỡ thân, [kha-nang-cli.md:110]). Lưới dày làm `contains` chậm và ăn RAM.
  Đây nhiều khả năng là chỗ "nặng máy" khiến phải ngắt (`TODO`: đo peak RAM bằng runlog).
- Có thể đã có 2 lần build chạy chồng nhau: `brain-block.sc.bak` mang mốc 15:30:18. Nếu đúng vậy thì các số trên bị chen. Không xác nhận được.

## 2. Phần nào cần SolidCraft, phần nào thuần Python

### Takeaway
Gate có 66 mục. **55 mục là số học** trên params/ctx và đã tính xong ở [bb:145-188], trước `m.run` [bb:190].
Chỉ 11 mục `contains` [bb:195-201] và cờ `closed` của 22 thân [lib:253-254] mới cần hình thật.
Như vậy `--checks-only` làm được: dừng ngay sau dòng 188, gọi `k.report([])`.

### Cited Findings
- `Model.A()` chỉ append dict vào `self.cmds` [lib:47-48]. Chỉ `Model.run()` mới gọi `solidcraft-cli` [lib:78-85]. Toàn bộ phần dựng lệnh phía trên là Python thuần.
- Các mục số học:
  - `block_common` ×2: 11 mục cho tầng mạch (có jack), 7 mục cho khay [lib:233-248];
  - tầng mạch: 21 mục [bb:151-171];
  - khay: 16 mục [bb:173-188].
- `ctx` / `ctx_t` (BT, FLT, ix, iy, seat, board_z...) do `upper_body`, `block_body`, `rj45_pocket` trả về [bb:22-38], [lib:135-157], [lib:177-200], không phụ thuộc kết quả CAD.
- `import trimesh` nằm ở đầu file [bb:9]. Muốn `--checks-only` nhanh thì phải import trễ.

### Inferences
- `--checks-only` ≈ khởi động Python + vài trăm phép tính, ước **< 2 s** (`TODO` đo). Muốn vậy cần:
  (a) đọc cờ `--checks-only`;
  (b) dời `import trimesh` xuống sau `m.run`;
  (c) sau dòng 188 thì `nf = k.report([])`, in dòng PASS/FAIL, rồi `sys.exit`.
- **Bỏ sót gì:** thân không kín hoặc boolean lỗi; va chạm chưa viết thành `k.ge/le` (ví dụ vành mạch sạc chạm gối đỡ, trụ cắt X xuyên chỗ khác); support/cắt lớp.
  Vì vậy chế độ này chỉ dùng trong vòng lặp. Trước commit hoặc cắt lớp vẫn phải chạy gate đầy đủ.

## 3. Dựng riêng từng thân và cache

### Takeaway
Tách theo thân là **an toàn về hình**, vì mỗi lệnh chỉ đụng đúng một thân, không lệnh nào nối hai thân.
`brain-block.cadhash` **không** phải cache của build: nó chỉ là cache cho bước phát hành `.sc/.step/.blend` của `export_cad.py`, và file hiện tại đã cũ.

### Cited Findings
- Mọi lệnh hình học đều có `targets: [1 thân]` hoặc `body_name` [lib:51-52], [bb:96, 117]. Không có `solid.combine` hay `solid.move`. [đếm `brain-block.json`]
- Cơ chế `.cadhash` [ec:116-131]:
  - khóa = md5 của `export_cad.py` + cờ + `meshhash.signature()` của từng STL trong `asm-brain/`;
  - signature = diện tích, thể tích, mô-men, bbox; so khớp theo `rtol 1e-8` [`tools/print/scripts/meshhash.py`:44-59];
  - khóa trùng thì bỏ qua Blender + SolidCraft insert/convert/STEP. Chế độ `--fast` thì chỉ ghi `.3mf` và return trước bước cache [ec:113-115].
- `brain-block.cadhash` ghi ngày 2026-12-04 và liệt kê các part của v0.1 (`x-devkit-ant`, `x-header-a`...). Danh sách này không khớp `asm-brain/` hiện tại, nên lần `--release` tới chắc chắn không trúng cache. [mtime], [đọc file]
- Đổi số chỉ kéo theo những thân dùng số đó:
  - `charger`, `cell`, `bms`, `saddle` → chỉ `tray` + `x_*` của khay [bb:83-109, 116-123];
  - `driver` (L9110S) → chỉ `body` (gân kẹp) + `x_driver` [bb:63-70, 115];
  - `cap` phụ thuộc `ctx` (ix, iy, vít nắp) [lib:160-174], nên đứng yên khi đổi linh kiện bên trong.
- `run --in x.sc` vẫn tính lại cả timeline, không có cơ chế incremental. [kha-nang-cli.md:88-99]

### Inferences
- Cache theo thân: tách `m.cmds` theo thân đích, lấy khóa = md5(JSON lệnh của thân đó + phiên bản `solidcraft-cli`).
  Băm lệnh đã sinh tốt hơn băm params, vì tự bắt được cả thay đổi ở `brick-system.json` và `brick_lib.py`.
  Nếu khóa trùng và STL còn đó thì bỏ qua thân đó. Lợi rất lớn khi sửa L9110S: chỉ dựng body (50 lệnh, `ms` 1 s) thay vì cả 549 lệnh.
  Nhưng khi sửa mạch sạc hoặc cell thì **vẫn phải dựng tray**, mà tray chiếm ~75 % CAD. Lúc đó lợi chỉ còn ~25 %, và phải làm thêm `cyl_many` thì mới nhanh hẳn.
- Hệ quả: `brain-block.sc` của build sẽ không còn chứa đủ thân. Không sao, vì `export_cad.py --release` ghi đè đúng file đó từ `asm-brain/*.stl` [ec:103-108].

## 4. Cờ SolidCraft áp vào `Model.run`

### Takeaway
`Model.run` hiện luôn chạy `--save` + `--results`, validation mặc định `each_feature`, và xuất STL `fine` [lib:76-85].
Ba cờ có ích là `--validation off`, bỏ `--save`, và `inspect.clearance` / `inspect.interference` để thay gate trimesh.
Không có cờ batch/headless riêng: CLI vốn đã headless và đa luồng (Rayon).

### Cited Findings
- `run ... [--validation each_step|each_feature|off] [--quality ...]`; chế độ `off` được ghi là "experimental". [kha-nang-cli.md:107-108], [cmds:6222]
- `--validation off` nhanh hơn 3–4× ở tray và cap của hub (602,5 → 85,9 s; 73,5 → 16,7 s). [do-thuc-te.md], [báo cáo hub, bảng 1]
- `--save` gần như miễn phí ở part nhỏ [kha-nang-cli.md:116]. Ở bộ não, đoạn lưu `.sc` 10,5 MB + measure ước ~5 s [mtime].
- `inspect.clearance`:
  - tham số `bodies`, `against`, `min_volume` (mặc định 0,01 mm³), `clearance` (mm);
  - trả `overlaps` (thể tích chồng) và `near` (khoảng cách);
  - "Distances are measured on the exact faces and edges"; thân lưới (STL nhập) không được đo.
  [cmds:3406]
- `inspect.interference`: kiểm từng cặp, lọc trước bằng bbox và lưới, rồi giao **chính xác** song song, có `budget_s`. [cmds:3373]
- `solid.move` có `translate` và `copy: true`. [kha-nang-cli.md:20]

### Inferences
- Gợi ý chữ ký: `Model.run(..., validation="each_feature", save=True)`. Thêm `--validation <v>` vào lệnh, và bỏ `--save` khi `save=False`.
- Thay 11 mục `contains`, trong cùng script:
  - `solid.move bodies:[body] translate:[0,0,TBT] copy:true` (1 lệnh, không boolean);
  - rồi `inspect.clearance bodies:[x_cell0, x_cell1, x_bms, x_charger, x_usbc, tray] against:[tray, <body đã dời>]`;
  - FAIL khi có `overlaps`.
  Cách này **chính xác hơn** lấy mẫu điểm, vì lấy mẫu có thể lọt chỗ chồng nhỏ, và có luôn khoảng hở mm để đặt ngưỡng.
  Thời gian chưa đo (`TODO`), nhưng các cặp đều là box/cylinder với 1 thân phức tạp và được lọc bbox trước.
  Đánh đổi: phải chạy chung tiến trình với các thân, nên khó kết hợp với cache theo thân (thân lấy từ cache thì phải nhập STEP, xem [kha-nang-cli.md:77-97]).
- Nếu giữ trimesh, có ba cách rẻ:
  (a) linh kiện giả đều là hộp hoặc trụ, nên kiểm ngược lại: lấy `tray_m.sample(N)` rồi xét điểm có nằm trong hộp/trụ không bằng numpy (mili-giây);
  (b) chế độ fast lấy ≤ 2000 điểm;
  (c) cài `embreex` (`TODO` đo, giống mục 4 của báo cáo hub).

## 5. Đề xuất (xếp theo lợi / công)

| # | Việc | Lợi (ước, chưa đo) | Công | Đánh đổi / rủi ro sót lỗi |
|---|---|---|---|---|
| 1 | `--checks-only`: dừng sau [bb:188], import trimesh trễ | vòng sửa số ~8 ph → **< 2 s** cho 55/66 mục | nhỏ (~10 dòng) | Không kiểm hình: thân hở, va chạm ngoài công thức. Chỉ dùng khi lặp |
| 2 | Gate va chạm rẻ: linh kiện giả hộp/trụ thử bằng numpy, khay–tầng mạch ≤ 2000 điểm khi `--fast`; hoặc `inspect.clearance` | ~310 s → **vài giây** (numpy); clearance `TODO` | nhỏ–vừa | Ít điểm thì dễ sót chồng nhỏ. Clearance chính xác hơn nhưng chưa đo tốc độ |
| 3 | Bỏ `cap_asm` (dời STL `cap` thêm `BT` bằng trimesh như [bb:191-194]); xuất tray/body 1 lần rồi chép file thay vì export 2 lần [bb:129-142] | −107 lệnh (~10 s ef), export −vài s | nhỏ | `brain-block.sc` không còn nắp ở vị trí lắp. Bản lắp vẫn đủ nhờ `export_cad` |
| 4 | `--fast` → `validation="off"` (+ bỏ `--save`) qua `Model.run` | CAD ~150 s → ~40–50 s | nhỏ | "experimental": thân hỏng có thể lọt. Phát hành giữ `each_feature` |
| 5 | `cyl_many` trong `brick_lib` (báo cáo hub, mục 1): tray có ~81 ống vừa join vừa cut | tray ước −60 % trở lên | vừa | Đã kiểm hình giống hệt trên hub. Lợi cho mọi khối |
| 6 | Cache theo thân, khóa md5 lệnh của thân + phiên bản CLI | sửa body/nắp: bỏ ~75 % CAD; sửa khay: ~25 % | vừa | Lỗi khóa thì dùng STL cũ sai. Bắt buộc có `--force` và in "CACHE" rõ ràng |
| 7 | Bọc build bằng `runlog.py` (ghi `runs.jsonl`, peak RAM) | có số thật thay cho ước | nhỏ | – |

Nhịp đề xuất sau khi sửa số:
1. `--checks-only`, vài giây.
2. `--fast` (#2 + #3 + #4), ước < 1 ph.
3. Gate đầy đủ (`each_feature` + gate va chạm đầy đủ) trước commit, cắt lớp hoặc `--release`.

Làm #1 + #2 trước: hai việc này nhắm đúng khoản lớn nhất, công nhỏ, không đụng hình in.

## Gaps
- Toàn bộ thời gian là ước từ mtime và cột `ms`, chưa có wall time CAD của bộ não. `TODO`: một lần chạy có `--timings` + runlog khi máy rảnh.
- Chưa đo `inspect.clearance` trên thân 490 k tam giác hiển thị, chưa đo RAM của `contains`.
- Chưa đọc docs chính thức online của SolidCraft (`docs/scripts.md`). Nguồn CLI ở đây là bản lưu `commands.txt` + `--help` trong các ghi chú trước.
