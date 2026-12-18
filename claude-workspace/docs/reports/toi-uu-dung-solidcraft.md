# Gộp trụ thành một feature, hub nhanh 3×

Hub cấp 2 mất ~15 phút vì `brick_lib` dựng **mỗi núm, ống, lỗ thành một boolean riêng** trên một thân đang lớn dần. Thêm vào đó, SolidCraft mặc định chạy kiểm hợp lệ SMLib đầy đủ sau mỗi feature (`--validation each_feature`). Mỗi lệnh sau phải giao và kiểm lại cả thân, nên tổng thời gian tăng **gần O(N²)** theo số lệnh trên cùng thân. Đo thật: phần dựng hình chiếm **13 ph 03 s**, gate Python `contains()` thêm **~55–60 s**. Riêng khay `tray` (344 lệnh) chiếm **~77–80 %**. Kiểm hợp lệ chiếm **~75 %** thời gian mỗi lệnh, còn boolean thật chỉ **~5–6 %**. Export STL (0,5 s cho 27 file) và lưu `.sc` (≲ 1 s) không đáng tối ưu ([đo thực tế](../research-notes/toi-uu-dung-solidcraft/do-thuc-te.md)). Khuyến nghị số 1 là gom các trụ cùng Ø và cùng cao độ thành **1 sketch nhiều hình tròn + 1 `solid.extrude`**. Cách này đã chạy thử trên tập con thật của hub, cho **hình giống hệt** (cùng số mặt, số cạnh, thể tích) và ước kéo phần CAD từ ~13 ph xuống **~4,7 ph** mà vẫn giữ kiểm hợp lệ. Bỏ dựng nắp lần hai (`cap_asm`) bớt thêm ~33 s. Chế độ iterate có `--validation off` đưa phần CAD xuống **< 1 ph**. Sau các bước đó, gate trimesh ~1 ph trở thành khoản lớn nhất, nên phải xử lý tiếp. Toàn bộ số liệu đo trên i5-13400F (16 luồng), RAM 29,8 GB, SolidCraft CLI 0.40.1, ngày 2026-12-09. Số cho toàn hub là **cộng từ các tập con**: `TODO` chạy lại một lần build đầy đủ để xác nhận.

## Thời gian dồn vào tray và nắp, không phải vào export

`build/hub.json` có **764 lệnh**, trong đó 686 là join/cut dồn vào 4 thân: `tray` 344, `cap` 155, `cap_asm` 155 (giống hệt `cap`, chỉ khác z) và `body` 56. 22 thân `x_*` chỉ có 1–3 lệnh mỗi thân. Riêng `tray` có **117 ống Ø6,5 join + 113 lỗ Ø4,8 cut** cùng cao độ, `cap` có **120 núm Ø5,1** ([đo thực tế](../research-notes/toi-uu-dung-solidcraft/do-thuc-te.md)). Chạy từng tập con (bỏ export) ra bảng sau:

| Phần | Số lệnh | `each_feature` (mặc định) | `--validation off` | Tỉ lệ thời gian hub |
|---|---|---|---|---|
| tray | 344 | **602,5 s** | 85,9 s | ~77–80 % |
| cap (×2 vì có cap_asm) | 155 × 2 | 73,5 s × 2 | 16,7 s × 2 | ~19 % |
| body | 56 | 6,6 s | – | < 1 % |
| export 27 STL `fine` | 27 | ~0,5 s | – | < 0,1 % |
| lưu `.sc` (36,5 MB) + measure + JSON | – | ~14 s | – | ~2 % |
| gate Python `contains()` (sau CAD) | – | ~55–60 s | – | ngoài phần CAD |

Cộng các tập con được ~757 s, lệch **~3 %** so với 783 s đo thật. Cơ chế O(N²) thấy rõ ngay trong `tray`: lệnh đầu tốn 6–17 ms, lệnh cuối 344–644 ms, chưa tính kiểm hợp lệ. Benchmark tổng hợp "hộp + N trụ" cho kết quả: N gấp đôi thì thời gian tăng ×2,5 → ×4,7 (`each_feature`), từ 0,61 s ở N = 10 lên **81,8 s ở N = 160**. Profile tập con `cap` (66 s): `solidcore check` **49,6 s (75 %)**, `SmApiBoolean` chỉ 3,7 s ([đo thực tế](../research-notes/toi-uu-dung-solidcraft/do-thuc-te.md)). Cần lưu ý cột `ms` trong `hub-result.json` (cờ `--results`) **không tính** thời gian kiểm hợp lệ: cột này chỉ cộng ra 124 s cho cả hub, nên không dùng được để đo tiến độ. Phải dùng `--timings` hoặc wall time. Hiện tượng này trùng với kinh nghiệm ở các nhân B-rep khác. build123d ghi trong tài liệu chính thức: fuse từng vật trong vòng lặp mất 4,76 s, gom lại fuse một lần chỉ 0,19 s ([build123d docs](https://build123d.readthedocs.io/en/v0.11.1/_sources/algebra_performance.rst.txt)). Với OCCT, 96 trụ cắt từng cái mất ~120 s, gộp thành một compound rồi cắt một lần còn ~14 s ([OCCT forum](https://occt3d.com/dev/content/performance-improvement-when-using-multiple-cut-boolean-operation-same-solid/index.html)).

## Bảng ưu tiên: gộp trụ trước, rồi mới tới nắp và validation

Xếp theo hiệu quả trên công sức. Số có dấu ~ là cộng từ tập con. Số ghi `TODO` là chưa đo.

| # | Việc | Tiết kiệm (hub) | Công | Đánh đổi / rủi ro |
|---|---|---|---|---|
| 1 | `cyl_many`: trụ cùng (Ø, z0, z1) → 1 sketch + 1 extrude | tray 602,5 → **205,6 s**; cap 73,5 → **33,3 s**; hub ~13 ph → **~4,7 ph** | vừa (sửa `brick_lib`) | Hình đã kiểm giống hệt ở các nhóm đã thử. Chưa thử vòng tròn chồng nhau/chạm mép. `.sc` nhỏ đi nhiều |
| 2 | Bỏ `cap_asm`, dịch STL `cap` bằng trimesh | **−73 s** (−33 s nếu đã làm #1) | nhỏ | `hub.sc` không còn thân nắp ở vị trí lắp. Nếu cần thì dùng `solid.move copy:true` (1 lệnh) |
| 3 | Cờ `--fast` → `--validation off` khi lặp | sau #1+#2: **~55 s** phần CAD (tray 32,7 + cap 10,0 + body ~2) | nhỏ | Chế độ SolidCraft ghi "experimental", thân hỏng có thể lọt. Bản phát hành bắt buộc giữ `each_feature` |
| 4 | Gate trimesh: cài `embreex` hoặc giảm điểm | lên tới ~55 s; `TODO` đo | nhỏ | Sau #1–#3 đây là khoản lớn nhất. Ít điểm thì dễ sót va chạm nhỏ |
| 5 | Gộp 82 `box join` gân/vách tray thành sketch chữ nhật | `TODO` (tray còn ~206 s ef sau #1) | vừa | Hình chữ nhật chạm vách tạo profile ghép, chưa kiểm |
| 6 | Tách tray / body / cap / proxy ra tiến trình song song | ≈ thời gian của part lâu nhất (tray) thay vì tổng; ~40–70 s ef | vừa | Mỗi tiến trình có thể chiếm tới ~3,9 GB RAM, phải bọc `memjob.py`. Gộp `hub.sc` thành bước riêng |
| 7 | Cache theo hash JSON lệnh của từng part | ~100 % thời gian của part không đổi | vừa | Chỉ có lợi khi sửa một part. Khóa phải có cả phiên bản `solidcraft-cli` |
| – | Đổi `quality fine → standard`, bỏ `--save` | < 1 s | – | **Không làm**: không lợi gì, lại đụng chất lượng in |

Mục 1 thắng xa vì xử lý đúng gốc O(N²): 120 boolean thành 1, kéo theo 120 lần kiểm hợp lệ thành 1. Benchmark 81 núm cho thấy sketch + extrude (2,8 s) và `solid.pattern.rectangular` (2,5 s) ngang nhau, cùng nhanh hơn join từng cái (17,7 s) khoảng **6–10×**. Cách `new_body` + `solid.combine` chậm hơn (4,4 s) vì vẫn phải tạo và kiểm N thân ([đo thực tế](../research-notes/toi-uu-dung-solidcraft/do-thuc-te.md), [khả năng CLI](../research-notes/toi-uu-dung-solidcraft/kha-nang-cli.md)). Nên chọn sketch thay vì pattern, vì lưới núm có ô bỏ (`stud_skip`) và ống chỉ nằm ở ô bên trong: sketch nhận danh sách điểm bất kỳ, pattern chỉ hợp với lưới đều. `solid.extrude` mặc định đùn **mọi profile** trong sketch ([khả năng CLI](../research-notes/toi-uu-dung-solidcraft/kha-nang-cli.md)). Nếu chỉ làm mục 3 mà không làm mục 1 thì tray vẫn mất 85,9 s, và bản phát hành vẫn chậm như cũ. Vì vậy mục 1 là việc phải làm, mục 3 chỉ làm thêm.

## Sửa ba file: cyl_many trong brick_lib, cờ fast ở build_hub và run_all

**`brick_lib.py`** (`level-1-preschool/solidcraft/`, cấp 2 import lại file này) thêm vào `Model` một hàm phát ra 1 sketch + 1 extrude, giữ nguyên `cyl()` cũ để script nào chưa sửa vẫn chạy:

```python
def cyl_many(self, tgt, op, d, z0, z1, pts):
    pts = list(pts)
    if len(pts) < 4:                      # TODO: đo ngưỡng; ít trụ thì gộp không chắc lợi
        for x, y in pts: self.cyl(tgt, op, d, z0, z1, x, y)
        return
    self.A("sketch.create", plane={"origin": [0, 0, z0], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]})
    for x, y in pts:
        self.A("sketch.circle.center", center=[x, y], diameter=d)
    self.A("solid.extrude", distance=z1 - z0, operation=op, targets=[tgt])
    # TODO: chép đúng tên tham số / bước đóng sketch từ sc-bench/rewrite.py (bản đã chạy ra hình giống hệt)
```

Sau đó sửa ba hàm gọi. `add_studs`: gom các điểm không bị `skip` rồi gọi 1 lần `cyl_many(B, "join", st['d'], z-0.1, z+st['h'], pts)`. `add_skirt`: tách vòng lặp ống hiện đang xen kẽ join/cut thành 1 `cyl_many` join Ø `tu['od']` cho mọi ống, 1 `cyl_many` cut Ø `tu['id']` cho các ống không nằm trong `bore`, rồi gom các lỗ `bore` theo đường kính. Thứ tự "join hết rồi cut hết" chính là cách đã dùng trên tray thật và ra cùng thể tích (36 878,663 mm³). `block_cap`: gom lỗ ren `tap_d` và các `pockets` cùng (d, depth). Mẫu lệnh đã chạy được nằm trong `rewrite.py` ở thư mục scratch `C:/Users/hoang/AppData/Local/Temp/claude/s/344449565623/scratchpad/sc-bench/`. **Thư mục này có thể bị xóa**, nên chép nội dung cần dùng vào code trước. `Model.run()` nhận thêm tham số `validation="each_feature"`, truyền xuống cờ `--validation`, và cho phép bỏ `--save` khi chạy nhanh (dù lợi ≲ 1 s).

**`build_hub.py`** (`level-2-essential/solidcraft/`) có ba chỗ cần sửa. Thứ nhất, dòng 217 bỏ `cap_asm` khỏi vòng `for name, z0 in (('cap', 0.0), ('cap_asm', BT))`. Bản lắp lấy STL `cap` rồi `apply_translation([0, 0, BT])`, đúng mẫu đã có ở dòng ~379 cho `hub-asm-tmp`. Bảng `ASM_U` (dòng 355) đổi `'cap_asm'` cho khớp. Thứ hai, đọc cờ `--fast` từ `sys.argv` rồi truyền `validation="off"` vào `m.run()`. Thứ ba, ở gate dòng 388–390, khi chạy `--fast` thì giảm số điểm (ví dụ 1 000 thay 4 000/10 000). Bản phát hành giữ nguyên số điểm. Việc cài `embreex` có lợi tới đâu (trimesh tự chuyển sang `ray_pyembree`) là `TODO` cần đo, vì hiện máy dùng ray-triangle thuần numpy trên lưới tray 84 222 tam giác ([đo thực tế](../research-notes/toi-uu-dung-solidcraft/do-thuc-te.md)).

**`run_all.py`** hiện chỉ có ở `level-1-preschool/solidcraft/`. File này chạy 7 script bằng `ThreadPoolExecutor(4)` rồi slice qua `memjob.py` ([pipeline](../research-notes/toi-uu-dung-solidcraft/thuc-hanh-boolean-va-pipeline.md)). Cần chuyển tiếp `--fast` xuống từng script build, và chỉ cho `export_cad.py --release` chạy khi build không ở chế độ fast. Nhờ vậy bản `.sc/.step/.blend` không bao giờ dựng từ hình chưa kiểm hợp lệ. Cấp 2 chưa có `run_all.py`: `TODO` quyết định chép sang hay cho `run_all.py` cấp 1 nhận thêm thư mục cấp 2. Các khối cấp 1 cũng hưởng lợi ngay khi sửa `brick_lib`, ví dụ `light-block` có 199 lệnh, hiện mất 41,6 s (`each_feature`) hoặc 11,7 s (`off`).

Gate chấp nhận cho mỗi bước sửa: so `closed`, `volume_mm3`, số mặt và bbox của từng thân với bản trước khi sửa (thể tích lệch ≤ 0,1 %), rồi chạy `printability.py` → `slice.py` như quy trình 2 tầng.

## Kết luận

Nút thắt nằm ở cách sinh lệnh, không phải ở SolidCraft hay ở cấu hình máy. Chi phí tăng theo bình phương số boolean trên **cùng một thân**, nên một lần sửa `brick_lib` (mục 1) có lợi gấp nhiều lần mọi cờ CLI, và hưởng lợi cho mọi khối trong hệ gạch chứ không riêng hub. Đây cũng là ứng viên hợp lý để gỡ giới hạn cũ "gạch ≥ 16×16 đủ ống làm SolidCraft treo > 20 ph" (`TODO` thử lại sau khi có `cyl_many`). Về cách làm việc, nên tách hai nhịp: lặp thiết kế bằng `--fast` (~1–2 ph mỗi vòng, tính cả gate) và phát hành bằng `each_feature` đầy đủ (~4–5 ph). Sau đó mới cân nhắc song song theo part và cache theo hash, vì khi tray còn ~3,5 ph thì hai cách này chỉ bớt thêm vài chục giây cho mỗi lần chạy đầy đủ.

## Đo lại 2026-12-18: CLI 0.62.0, hub v0.2 (879 lệnh)

CLI đã lên 0.62.0 nên tốn kém do kiểm hợp lệ giảm hẳn (75 % còn ~35 %), nhưng mẫu O(N²) vẫn còn: lệnh đầu của tray mất 7 ms, lệnh cuối ~400 ms. Số dưới đây chạy `build/hub.json` đã bỏ 27 lệnh `file.export_stl`, đo wall time, máy rảnh. Script gộp là `bench-scripts/rw_all.py`: nó gom mọi `solid.cylinder` join/cut trục Z cùng (thân, Ø, cao, z0) có từ 4 cái trở lên thành 1 sketch + 1 extrude. Join đặt ở lần xuất hiện đầu, cut đặt ở lần cuối.

| Bản | `each_feature` | `--validation off` | tray / cap / cap_asm (ef) |
|---|---|---|---|
| Gốc (`brick_lib.cyl` từng cái) | **118 s** | ~86 s (`TODO` đo lại lúc máy rảnh) | 92,6 / 18,6 / 19,0 s |
| Gộp trụ: 582 trụ thành 11 nhóm | **48 s** | **34 s** | 26,9 / 8,7 / 8,5 s |

Hình giống hệt: 25/25 thân cùng `volume_mm3`, cùng số mặt, đều `closed`. Mục #1 (`cyl_many`) vẫn đúng là việc nên làm đầu tiên, nhưng lợi ích bây giờ là ~2,5× chứ không còn 3×. Sau khi gộp, tray còn 27 s, phần lớn nằm ở ~80 `solid.box` join (mục #5). Bỏ `cap_asm` bớt thêm ~8,5 s.

## Đã áp dụng 2026-12-18 (Tuan: "làm hết")

- **Gộp boolean tự động** (`coalesce()` trong `brick_lib.Model.run`) thay cho việc sửa tay từng hàm thành `cyl_many`. Cách gộp: các trụ trục Z và các hộp join|cut cùng thân, cùng (z0, cao) trong một đợt lệnh liên tiếp cùng loại được gom thành 1 sketch + 1 extrude. Mục #5 (gộp hộp) cũng nằm trong cách này. Đã thử trên SolidCraft trước khi làm: hình chồng nhau trong cùng sketch cho kết quả đúng. Hình **lồng nhau** thì sketch biến thành lỗ, ra **sai** thể tích. Hình **chạm cạnh khít** thì SMLib báo lỗi. Vì vậy mỗi sketch chỉ nhận những hình có hộp bao cách nhau ≥ 0,01 mm. Gate: 8 build (hub, fit hub, gạch, 5 khối) cho 87/87 thân giống hệt bản cũ (thể tích, số mặt, hộp bao, kín).
- **`Model.copy()`** dùng `solid.move copy` thay cho việc dựng lại `cap_asm` (6 script), `button_cap_asm` (khối chạm) và `disc_asm` (khối servo).
- **`--fast`** trong `brick_lib` chuyển sang `--validation off`. `run_all.py` truyền cờ này xuống build và không cho đi cùng `--release`.
- **`run_all.py`** thêm cache dựng theo hash, cắt lớp 2 bàn song song (mỗi `memjob` được ½ RAM trống), xuất CAD 2 việc song song, ghi `metrics/runs.jsonl`, `--hub`, `--force`. Exit code giờ báo cả lỗi cắt lớp.

Thời gian wall mỗi build (chạy 4 build song song): hub 190 → 152 s, gạch 88,7 → 41,6 s, khối đèn 32,1 → 24,1 s. Chạy lại `run_all` khi không đổi gì: 268 → 12 s.

**Gate va chạm (Tuan duyệt đổi, 2026-12-18):** khối motor / chạm / TT trước đây mất 151 / 191 / 244 s và 3–5 GB RAM vì `trimesh.contains`. Nay dùng `brick_lib.collide_pairs` (giao khối, ngưỡng ≤ 0,01 mm³) nên còn **39 / 23 / 40 s**, các cặp đều PASS. Kiểm ngược: dịch linh kiện 1 mm (riêng nút XA008 so với nắp là dịch 12 mm ngang) thì giao 1–759 mm³, gate bắt được hết. Ngoài ra `TODO` thử lại giới hạn "gạch ≥ 16×16 đủ ống làm SolidCraft treo" khi đã có bước gộp.
