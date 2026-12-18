# Khả năng SolidCraft CLI giúp dựng script nhanh hơn

Phạm vi: `C:\Program Files\SolidCraft\solidcraft-cli.exe` bản **0.40.1**, đọc ngày 2026-12-09. Thư mục cài chỉ có exe + license, **không có docs/schema**. Nguồn chính: `solidcraft-cli --help` và `solidcraft-cli commands` (JSON 635 lệnh, có mô tả tham số). Ngoài ra có đo thử vài lệnh nhỏ trong scratch (`sc-caps/`), làm lúc một bản build khác đang chạy nền (máy 16 luồng), nên **số ms chỉ dùng để so tương đối**.

Ký hiệu nguồn:
- [help] = `solidcraft-cli --help`
- [cmds] = `solidcraft-cli commands` (trường `params` của lệnh)
- [đo] = test nhỏ tại máy. Ca chuẩn: hộp 80×80×9,6 mm + 100 núm Ø4,8×1,8 mm (N=10×10), hoặc hộp 48×48 + 36 núm (N=6). Mọi cách đều cho cùng thể tích và số mặt (kiểm bằng `eval`).

## 1. Pattern, mirror, copy/move, boolean nhiều tool

### Takeaway
CLI có đủ: `solid.pattern.rectangular/circular/path`, `solid.mirror`, `solid.move` (copy), `solid.combine` (1 target + **danh sách tools**), cùng các pattern trong sketch. Thay 100 lần join tuần tự bằng 1 pattern hoặc 1 sketch extrude thì nhanh hơn khoảng **10 lần** [đo].

### Cited Findings
- `solid.pattern.rectangular`: `features: [names] | bodies: [names] | components: [names]; dir1: [x,y,z]; count1; spacing1; dir2?, count2?, spacing2?; alignment?: left|center|right; reversed?` (số đếm có tính bản gốc) — [cmds]
- `solid.pattern.circular`: `features|bodies|components; axis: X|Y|Z|tên trục|{origin,dir}|{edge|face}; count; angle? (mặc định 360°); alignment?; reversed?` — [cmds]
- `solid.pattern.path` (Pattern on Path) có trong danh sách lệnh. Chưa đọc tham số chi tiết — [cmds]
- `solid.mirror`: `features|bodies; plane: XY|XZ|YZ|tên|{origin,normal}|{origin,x_dir,y_dir}; combine?: join với bản gốc` — [cmds]
- `solid.move`: `bodies; translate?; axis?; angle?; copy?: bool`. Với copy, nó giữ body gốc và biến đổi bản sao. Có thêm `occurrences?` để copy component — [cmds]
- `solid.combine`: `target: body; tools: [body]; operation?: join|cut|intersect; touching?; keep_tools?: bool; new_component?`. Như vậy **một lệnh nhận được nhiều tool** — [cmds]
- Các lệnh `solid.cylinder/box/...` đều nhận `operation?, touching?, targets?: [body], name?, body_name?`. `name` đặt tên feature để pattern tham chiếu — [cmds]
- Có `component.copy_bodies` và `occurrence.copy` (Paste Instance, `translate?`) để tạo bản lặp theo kiểu component/occurrence — [cmds]
- Sketch có `sketch.pattern.rectangular` (tối đa **500 bản** mỗi pattern), `sketch.pattern.circular`, `sketch.mirror`, `sketch.move`, `sketch.transform` — [cmds]
- Đo ở ca 36 núm (total_ms theo `--timings`), cả 5 cách đều ra cùng hình (1 body, 78 mặt, cùng thể tích) [đo]:

  | Cách | Thời gian |
  |---|---|
  | 36 lệnh `solid.cylinder` join tuần tự | 4033 ms |
  | 1 sketch 36 hình tròn + 1 `solid.extrude` join | 962 ms |
  | 1 cylinder (đặt `name`) + `solid.pattern.rectangular features` | 707 ms |
  | 36 cylinder `new_body` + 1 `solid.combine` | 1529 ms (combine 809) |
  | 1 cylinder new_body + pattern `bodies` (tạo 36 body "s", "s (2)"…) + `solid.combine` | 754 ms (combine 724) |

- Pattern `bodies` tạo **các body rời** tên `s`, `s (2)`, …, `s (36)`. Muốn gộp vào khối chính phải gọi tiếp `solid.combine` với danh sách tên — [đo]
- Join tuần tự có chi phí mỗi bước **tăng tuyến tính** (từ 35 ms lên 205 ms sau 36 bước), nên tổng là **O(N²)** [đo]. `--profile` cho thấy mỗi bước "doc evaluate" phải kiểm toàn body (`solidcore check`) và chia lưới lại toàn body (`kernel mesh`) [đo]

### Inferences
- Hub "hàng trăm cylinder join/cut tuần tự mất ~15 phút" khớp với mô hình O(N²): bước sau phải kiểm và chia lưới lại cả khối càng lúc càng nhiều mặt. Cách sửa rẻ nhất là gom các trụ cùng chiều cao và cùng mặt phẳng vào 1 sketch + 1 extrude, hoặc dùng 1 feature + pattern.
- `brick_lib.py` chỉ có hàm `cyl()`/`box()` từng cái. Muốn áp dụng thì thêm hàm kiểu `cyl_many(points, d, z0, z1, op)` để sinh 1 sketch + 1 extrude.

### Gaps
- Chưa đo `solid.pattern.circular`, `solid.pattern.path`, `solid.mirror` (chỉ có tham số từ [cmds]).
- Chưa thử pattern của một feature `cut`, hay pattern nhiều feature cùng lúc. Theo tham số thì được (`features: [names]`), nhưng chưa kiểm.

## 2. Extrude 1 sketch nhiều profile trong 1 feature

### Takeaway
Được. `solid.extrude` mặc định lấy **mọi profile vẽ trong sketch** (vòng nằm trong vòng khác thành lỗ), với `operation: join|cut`. Đo ở 100 trụ: join 0,8 s và cut 0,9 s (validation off), so với 6,5 s và 10,4 s khi làm tuần tự [đo].

### Cited Findings
- `solid.extrude`: `distance | through_all; sketch?: id|name (mặc định sketch đang mở hoặc sketch cuối); profiles?: all | [index] | [{curves}] | [{point:[x,y]}]`. Mặc định là "every drawn profile, except that a loop inside another is its hole". Còn có `operation?: new|join|cut|intersect|auto; targets?; direction?: positive|negative|symmetric; start_offset?; taper?; thin?` — [cmds]
- `sketch.create` nhận `plane: XY|XZ|YZ | {origin:[x,y,z], x_dir, y_dir} | {face:[x,y,z]}; offset?; flip?`. Dùng `{origin:[0,0,9.6],...}` đặt sketch ở độ cao bất kỳ đã chạy được — [cmds], [đo]
- `sketch.circle.center`: `center: [x,y], diameter|radius`. Có `connect` mặc định true (điểm trùng thì tự ràng buộc trùng nhau) — [cmds]
- Đo ở 100 núm hoặc 100 lỗ (wall time, gồm ~150–300 ms khởi động exe) [đo]:

  | Ca | validation each_feature | validation off |
  |---|---|---|
  | Join tuần tự 100 cylinder | 28,2 s | 6,5 s |
  | Sketch 100 tròn + extrude join | 2,9 s | 0,79 s |
  | Pattern rectangular 10×10 | 2,5 s | 0,62 s |
  | Cut tuần tự 100 cylinder | 34,1 s | 10,4 s |
  | Sketch 100 tròn + extrude cut | 3,0 s | 0,90 s |

  Ở cả hai chế độ validation, kết quả đều cùng thể tích, cùng 206 mặt và `closed: true`.

### Inferences
- Với gạch nhiều núm hoặc ống cùng cao độ, chuyển sang "1 sketch / 1 extrude" cho mỗi nhóm (núm, ống, lỗ cùng Ø và cùng z) có thể cắt thời gian 10× trở lên. Cộng thêm `--validation off` nữa thì ~35×. Đây là ước lượng ngoại suy từ ca 100 trụ, chưa đo trên hub thật.

### Gaps
- Chưa thử một sketch có hình tròn **chồng lên nhau** hoặc chạm mép (profile bị cắt thành nhiều vùng), cũng chưa thử trộn tròn và chữ nhật. Theo mô tả, vòng trong vòng sẽ thành lỗ, nên tròn lồng tròn (ống) có thể vẽ 2 vòng để ra vành khuyên. Chưa kiểm.
- Không thấy giới hạn số profile mỗi sketch. Chỉ pattern sketch có giới hạn 500 bản.

## 3. Nhập body đã dựng (STEP/STL/.sc) làm cache

### Takeaway
STEP là cache tốt nhất: nhập vào giữ **B-rep giải tích** (mặt cylinder/plane), boolean tiếp được, và nhanh (~0,2 s). `.sc` qua `component.insert_design` cũng boolean được. Mở `--in x.sc` thì **tính lại cả timeline**, không phải cache. STL/3MF nhập vào là mesh body, **không boolean được**.

### Cited Findings
- `file.insert_step`: `path` (STEP, IGES, .FCStd, .3dm). Body vào design dưới dạng feature Import trong component mới. Có thêm `name?`, `up?`, `matrix?` (đặt vị trí bằng ma trận 3×4/4×4 cứng) — [cmds]
- `component.insert_design`: `path: .sc` tạo component **liên kết** tới file đó; có `translate?` và `reuse?: bool` (dùng lại link sẵn có) — [cmds]
- `file.insert_mesh`: .3mf/.stl/.obj/.ply/.glb thành **mesh body** — [cmds]. Thử boolean thì báo lỗi: `a boolean needs a solid body; mesh bodies can only be moved, measured and exported` [đo]
- `mesh.convert` dựng lại mesh kín thành solid. Phần có tiết diện không đổi thành mặt phẳng/trụ, còn lại thành solid nhiều mặt tam giác (tolerance mặc định 0,05 mm) — [cmds]
- Đo với part 100 núm (64 698 mm³, 206 mặt) [đo]:
  - Nhập STEP 235 ms. Nhập STEP + cut 1 trụ + `solid.move copy` thành 2 body, cả hai giữ `cylinder: 101, plane: 106` mặt: 476 ms.
  - `component.insert_design` .sc 369 ms; thêm cut vào body nhập: 588 ms.
  - Nhập STL 167 ms nhưng không cut được.
  - `run --in part.sc --out x.stl`: 2,7 s với validation mặc định, 0,75 s với `--validation off`. Ngang thời gian dựng lại từ đầu (0,74 s), tức là có replay/tính lại.
  - `bench-open part.sc --parse-only`: parse 16 ms, `saved_model: true`. File .sc có lưu sẵn model, nhưng `run --in` vẫn tính lại.
- `solidcraft-cli script <design.sc> --out script.json` xuất lịch sử design thành script lệnh — [help]

### Inferences
- Mô hình cache khả thi: dựng từng cụm con (ví dụ "mặt núm", "khung ống") một lần → `--out cum.step` → các bản build sau `file.insert_step` rồi join/cut vào. Khóa cache là hash tham số của cụm (tự viết ở Python, CLI không có cache tham số).
- Lưu ý: body nhập nằm trong **component mới**. Join body nhập với body của root có thể phải gom component. Chưa kiểm bước này; test mới chỉ cut vào chính body nhập.

### Gaps
- Chưa kiểm `solid.combine` giữa body STEP nhập (component con) và body tạo ở root.
- Chưa kiểm độ chính xác sau vòng STEP (dung sai, mặt bị tách).
- Không tìm thấy cơ chế "incremental re-run" (chỉ tính lại feature đổi) dùng được từ CLI. App có `timeline.redefine/edit/suppress`, nhưng chạy `run` là một tiến trình mới, phải tính lại.

## 4. Xuất file, bỏ --save, validation, luồng

### Takeaway
Đòn bẩy lớn nhất ngoài cách dựng là **`--validation off`** (nhanh hơn 3–4×; theo profile, kiểm tra chiếm ~69 % thời gian). `--save` gần như miễn phí (~20 ms ở part nhỏ) và **không bắt buộc**. Quality xuất `standard` nhanh nhất. Không có cờ luồng; CLI đã đa luồng sẵn (Rayon), ép 1 luồng thì chậm đi ~65 %.

### Cited Findings
- `run <script.json> [--in ...] [--out FILE]... [--save FILE] [--quiet] [--results] [--timings] [--profile] [--profile-out trace.json] [--json-out FILE] [--allow-errors] [--validation each_step|each_feature|off] [--param-check off|warn|strict] [--quality standard|fine|finest]`. `--save` và `--out` đều là tùy chọn — [help]
- `--validation`: SMLib full check chạy lúc nào. `each_step` = sau mỗi sweep/boolean/blend; `each_feature` = 1 lần mỗi feature (**mặc định**); `off` = không bao giờ (**"experimental"**) — [help], [cmds `diagnostics.validation`]
- Profile của 36 join tuần tự: `solidcore check` chiếm 2753 ms trên 3976 ms (~69 %), `kernel mesh` 472 ms, `SmApiBoolean` chỉ 260 ms — [đo]
- `--quality`: chord bằng 2e-4 / 5e-5 / 1e-5 kích thước body (không dưới 1 µm), mặc định standard. Chỉ ảnh hưởng STL/OBJ/3MF/GLB, không ảnh hưởng STEP — [help], [cmds `file.export`]
- Đo cùng part 100 núm (validation off) [đo]:

  | Đầu ra | Thời gian | Dung lượng |
  |---|---|---|
  | Không xuất | 737 ms | – |
  | `--save .sc` | 760 ms | 84 KB |
  | `--out .step` | 773 ms | 312 KB |
  | STL standard | 740 ms | 920 KB |
  | STL fine | 808 ms | 1,97 MB |
  | STL finest | 879 ms | 4,16 MB |
  | `--out .3mf` | 1576 ms | 207 KB |

- `brick_lib.py` đang xuất STL bằng `file.export_stl ... quality="fine"` (dòng 76) và luôn `--save` (dòng 81) — đọc repo
- `file.export` có `objects?: body|component` cho 3MF (1 object mỗi body, hoặc mỗi component nhiều body), và `format: 3mf-tagged` — [cmds]
- Không có cờ thread trong help. Trong binary có chuỗi `RAYON_NUM_THREADS`, crash_test có nhắc "Rayon worker" — [help], [cmds]. Đo 100 join (validation off): mặc định 6,5 s, `RAYON_NUM_THREADS=1` 10,7 s [đo]
- `fuzz --jobs J` là cờ song song duy nhất có trong help, nhưng dành cho fuzz test chứ không phải build — [help]
- Biến môi trường khác: `SOLIDCRAFT_PROFILE=1` (profile mọi lệnh), `SOLIDCRAFT_GPU`, `--max-file-size` (mặc định 512 MB cho STEP/import, 256 MB cho design) — [help]
- `--timings` in `{timings:[{index,command,ms}], total_ms}`, thêm `--profile` thì có `{boolean_ms, tessellate_ms, other_ms}` từng lệnh. `--profile-out` ghi trace Chrome/Perfetto — [help]

### Inferences
- Chỉ đổi `--validation off` (hoặc gọi `diagnostics.validation {mode:"off"}` đầu script) có thể đưa hub 15 phút xuống khoảng 4–5 phút mà không đổi hình. Ước theo tỉ lệ 3–4× đo được; chưa đo trên hub. Rủi ro: chế độ "experimental", body lỗi không bị chặn. Nên giữ `each_feature` cho bản phát hành, hoặc chạy `eval` kiểm `closed`/`notes` sau khi build xong.
- Song song hóa ở mức tiến trình (mỗi part một `solidcraft-cli run`) là cách duy nhất ngoài Rayon nội bộ. Bản build nền đang chiếm ~1,8 GB RAM, nên chạy song song phải bọc `memjob.py`.
- STL `fine` → `standard`: lưới thô gấp 4 lần theo chord (2e-4 so với 5e-5 kích thước body). Với gạch 80 mm, chord ≈ 0,016 mm, vẫn nhỏ hơn nhiều so với khe +0,2 mm. Tuy vậy, đổi quality là quyết định chất lượng in, cần Tuan duyệt.

### Gaps
- Chưa đo `each_step` (chắc chắn chậm hơn).
- Chưa rõ `off` có bỏ lỡ lỗi thật ở hình phức tạp (fillet, ống chạm thành) hay không.

## 5. Ghi chú hiệu năng, giới hạn, mesh và B-rep

### Takeaway
Kernel là SMLib, làm việc trên **B-rep** (help gọi "SMLib's full check"). Mesh body chỉ để di chuyển, đo và xuất. Không tìm thấy tài liệu hiệu năng chính thức. Repo đã có ghi chú về một gạch đế ≥16×16 làm SolidCraft treo.

### Cited Findings
- Help nói `--validation` là "when SMLib's full check runs"; profile có span `solidcore SmApiBoolean`, `smlib_extrude` — [help], [đo]
- Mesh body: "can only be moved, measured and exported"; muốn thành solid thì dùng `mesh.convert` — [đo], [cmds]
- Skill `stlab-brick-block`: "gạch ≥ 16×16 đủ ống làm SolidCraft treo (> 20 ph, 4,7 GB)", nên tấm đế làm file riêng không có ống — `custom/skills/stlab-brick-block/SKILL.md` dòng 18
- Báo cáo cũ của repo (`docs/reports/Tăng tốc chuỗi CAD tự động.md`) có ghi TODO "SolidCraft có xuất được B-rep không". Kết quả đo ở đây: **có**, `--out x.step` xuất B-rep thật, nhập lại vẫn ra mặt cylinder/plane — [đo]
- Có công cụ đo sẵn: `bench-open <design.sc> --ops script.json` (chạy rồi undo từng lệnh để đo), cùng `--timings`/`--profile` — [help]
- Web: README dự án tangency-labs/solidcraft mô tả SolidCraft là CAD tham số mã nguồn mở viết bằng Rust, MIT/Apache-2.0, có `docs/mcp.md`, `docs/scripts.md`, `docs/architecture.md` và site docs.solidcraft.io. README **không có** thông tin hiệu năng, luồng hay cache — [README](https://raw.githubusercontent.com/bherbruck/solidcraft/main/README.md) (URL redirect/nội dung ghi là tangency-labs; chưa xác nhận đâu là repo chính thức); xem thêm [linuxcommandlibrary](https://linuxcommandlibrary.com/man/solidcraft-cli)

### Inferences
- Treo ở gạch lớn nhiều khả năng cùng cơ chế O(N²) (kiểm + chia lưới lại toàn body mỗi bước). Gom thành 1 sketch/pattern + validation off là hướng thử đầu tiên.

### Gaps
- Chưa đọc docs.solidcraft.io / `docs/scripts.md` (có thể có mục hiệu năng). TODO nếu cần.
- Không tìm thấy cờ "defer recompute"/batch trong CLI. `timeline.compute_all` có, nhưng là để tính lại tất cả.
