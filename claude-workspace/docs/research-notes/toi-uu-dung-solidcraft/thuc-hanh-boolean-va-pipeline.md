# Thực hành tăng tốc dựng CAD B-rep nhiều boolean, và áp vào pipeline STLab (SolidCraft)

Ghi chú nghiên cứu 2026-12-09. Chỉ đọc mã, **không sửa**, không chạy build SolidCraft (lúc đọc có build hub đang chạy:
`build/hub.json` vừa ghi 17:21, `hub-log.txt` còn rỗng).

Bối cảnh đọc được từ máy (nguồn cục bộ, không phải web):
- `solidcraft-cli --help`: nhân hình học là **SMLib** (B-rep NURBS thương mại), không phải OpenCascade. CLI có sẵn
  `--timings` (ms từng lệnh), `--profile` (tách `boolean_ms`, `tessellate_ms`, `other_ms` từng lệnh, ghi trace
  Chrome bằng `--profile-out`), `--validation each_step|each_feature|off` (mặc định `each_feature`: chạy "SMLib's full
  check" sau mỗi feature), `--quality standard|fine|finest`.
- `solidcraft-cli commands`: có `solid.combine` (`target`, **`tools: [body]`** – nhiều tool trong 1 lệnh, `join|cut|intersect`,
  `keep_tools`), `solid.pattern.rectangular` (`features | bodies`, `dir1, count1, spacing1, dir2, count2, spacing2`),
  `solid.move` (`translate`, `copy: true`), `sketch.pattern.rectangular` (≤ 500 bản), `solid.extrude`
  (`profiles: all` – mặc định đùn **mọi** profile của sketch, `operation`/`targets`).
- `level-2-essential/solidcraft/build/hub.json` (lần chạy hiện tại): 764 lệnh – `solid.cylinder join` 364, `solid.cylinder cut`
  158, `solid.box join` 119, `solid.box cut` 70, `file.export_stl` 27. Theo thân: `tray` 344 lệnh, **`cap` 155 và `cap_asm` 155
  (y hệt, chỉ khác z0)**, `body` 56. Tất cả chạy **tuần tự trong 1 tiến trình** `solidcraft-cli run`.

---

## 1. Kỹ thuật nào tăng tốc nhiều nhất cho "hàng trăm trụ nhỏ join/cut vào 1 thân"?

### Takeaway
Gộp mọi tool vào **một** phép boolean (compound / danh sách tools / sketch nhiều profile rồi đùn 1 lần) là kỹ thuật được
nhiều nguồn đo nhất, thường nhanh **~8–25 lần** so với boolean từng cái lên thân đang lớn dần. Đổi sang nhân lưới
(Manifold) nhanh hơn nữa nhưng mất B-rep/STEP chính xác – chỉ hợp cho bản "iterate" xuất STL.

### Cited Findings
- 96 trụ cắt khỏi 1 khối chữ nhật trong OCCT: cắt từng cái ~120 s; gộp tất cả trụ vào 1 compound (`BRep_Builder`) rồi 1 lần
  `BRepAlgoAPI_Cut` ~14 s (≈ 8,5×). Lưu ý: compound sai khi các tool **chồng lên nhau** – khi đó phải fuse tool trước. —
  [OCCT forum: multiple Cut on same solid](https://occt3d.com/dev/content/performance-improvement-when-using-multiple-cut-boolean-operation-same-solid/index.html)
- Bài OCCT khác (20 trụ + 1 hộp, Draw native, tắt song song): compound 0,0722 s, mọi tool trong 1 phép 0,0915 s, tuần tự
  0,3737 s. Nhưng một phép đo khác (vc14 native) lại cho tuần tự nhanh hơn (0,419 s so với 0,739 s) – với **ít** tool, lợi ích
  không chắc chắn; phần tốn nhất là bước giao (intersection), lọc bằng cây bounding box. Tool không giao nhau → cho chung 1
  compound làm tool; tool giao nhau → thêm từng cái vào thuật toán rồi tính 1 lần. —
  [OCCT forum: best approach cutting out many objects](https://occt3d.com/dev/content/what-best-approach-cutting-out-many-objects-one/index.html)
- Tài liệu OCCT: Boolean/General Fuse nhận **số đối số không giới hạn** mỗi nhóm (`SetArguments`, `SetTools`); có tùy chọn
  song song (mặc định tắt), "Gluing option allows speeding-up the intersection of the arguments" (cho đối số trùng/chạm mặt),
  OBB. — [OCCT Boolean Operations spec](https://occt3d.com/dev/doc/overview/html/specification__boolean_operations.html)
- Tóm tắt kết quả tìm kiếm (chưa mở được bài gốc): trong bài test OCCT, nhiều đối số 1,00 s CPU so với 6,67 s xử lý tuần tự
  2 đối số; một người với ~500 hộp được khuyên đưa tất cả làm objects + 1 tool; có báo cáo multi-tool fuse lỗi từ khối thứ 35
  (cần đồng nhất tolerance). — [OCCT: Boolean operations with multiple arguments](https://dev.opencascade.org/content/boolean-operations-multiple-arguments),
  [OCCT: Fuse problem with multiple arguments and tools](https://dev.opencascade.org/content/fuse-operation-problem-multiple-arguments-and-tools) *(số liệu lấy từ snippet tìm kiếm, chưa kiểm trang gốc)*
- build123d (nhân OCCT), tài liệu chính thức: tạo nhiều shape trong vòng lặp → mỗi bước gọi `fuse` + `clean`, chậm dần theo
  số vật đã fuse: **4,76 s**; gom hết rồi `fuse` 1 lần + `clean` 1 lần: **0,19 s** (≈ 25×, M1 Mac). —
  [build123d: Performance considerations in algebra mode (v0.11.1)](https://build123d.readthedocs.io/en/v0.11.1/_sources/algebra_performance.rst.txt)
- r/cadquery (build123d): fuse tuần tự ~28,5 s, fuse 1 lần tất cả ~2,3 s (≈ 12×). —
  [r/cadquery: Boolean operation with many solids](https://redlib.hbubli.cc/r/cadquery/comments/1g8bobg/boolean_operation_with_many_solids_cadquery) *(số liệu từ snippet, không mở được trang)*
- FreeCAD: lời khuyên phổ biến là dựng "dao cắt" thành Array (Draft/Part) rồi **1** Part Cut; Onshape: "quản lý số lượng
  boolean mới là thứ kéo chậm, không phải tessellation kết quả"; tracker FreeCAD "Boolean operations seem surprisingly slow"
  đóng won't fix. — [r/FreeCAD: Array extrude cut bad performance](https://lr.eu.psf.lt/r/FreeCAD/comments/1dnkk5i/array_extrude_cut_bad_performance),
  [FreeCAD tracker #1250](https://tracker.freecad.org/view.php?id=1250) *(qua snippet)*
- Nhân lưới: Manifold so với CGAL Nef (OpenSCAD cũ) nhanh **100–1000×** (đo 2022); so với CGAL fast-csg 5–30×; fast-csg lại
  nhanh 30–150× so với Nef. Batch union 1000 shape: 2D 0,52 s vs 1,13 s tuần tự; **3D thì batch ~9,9 s vs ~10,5 s – gần như
  không lợi**. Python API không tự cache, phải tự giữ kết quả trung gian. —
  [Manifold discussion #383](https://github.com/elalish/manifold/discussions/383)
- Manifold có báo cáo sai ở một số ca đồng phẳng (co-planar); OpenSCAD có ca CGAL dựng được mà Manifold lỗi. —
  [arXiv 2405.12949](https://arxiv.org/pdf/2405.12949), tóm tắt trong kết quả tìm [OpenSCAD list](https://lists.openscad.org/empathy/thread/WC6UVRBYPBFHCXY5Z4BFBUOXWMTDSYAN) *(qua snippet)*
- fast-csg OpenSCAD: micro-benchmark 27–108×, một ca từ >10 giờ còn ~5 phút. —
  [ochafik gist fast-csg benchmarks](https://gist.github.com/ochafik/2db96400e3c1f73558fcede990b8a355) *(qua snippet)*

### Inferences
- Thứ tự ưu tiên cho nhân B-rep (gần như chắc áp được cho SMLib vì cùng bản chất giao mặt–mặt):
  1. **Sketch nhiều profile → 1 lệnh `solid.extrude` join/cut** (núm, ống, lỗ ren cùng cao độ): 1 feature, 1 boolean.
  2. **1 thân tool + `solid.pattern.rectangular bodies:[...]` → `solid.combine tools:[...]` 1 lần** (khi cần pattern 3D).
  3. Gộp tool không giao nhau vào 1 body tool, rồi 1 combine (tương đương compound OCCT).
  4. Cây nhị phân (fuse 2-2) khi buộc phải fuse tuần tự.
- Lợi ích tăng theo số tool: với 20 tool có thể chẳng lợi; với ~100–300 tool (núm 14×10 = 140, ống 13×9 = 117 trên hub)
  nằm đúng vùng các nguồn đo được 8–25×.
- Nhân lưới (manifold3d Python) chỉ đáng cân nhắc cho bản iterate xuất STL/3MF; bản phát hành vẫn phải là B-rep vì STLab cần
  `.sc + .step`. Mà hệ gạch toàn hộp + trụ trục Z – B-rep đã gộp boolean đúng cách nhiều khả năng đủ nhanh, không cần đổi nhân.

### Gaps
- **Không có tài liệu công khai** nào về hiệu năng boolean của SMLib hay SolidCraft; không biết `solid.combine tools:[...]`
  bên trong là 1 phép General-Fuse hay lặp tuần tự, và `solid.pattern.rectangular` tạo pattern bằng boolean từng bản hay gộp.
  Phải đo bằng `--timings --profile` trên script nhỏ (xem mục 3, bước 0).
- `solid.combine` có `touching: separate` mặc định – join các mảnh chỉ chạm cạnh/điểm sẽ tách body; cần kiểm khi gộp tool.

---

## 2. Chi phí boolean tuần tự có tăng theo số mặt của thân không? Độ lớn điển hình?

### Takeaway
Có – được ghi nhận định tính ở nhiều nguồn (mỗi bước chậm hơn bước trước vì thân càng nhiều mặt/cạnh), và định lượng gián
tiếp qua các phép so tuần tự vs gộp (8–25×). Chưa thấy nguồn công bố đường cong O(n²) chính xác.

### Cited Findings
- build123d: "fuse và clean đều chậm hơn khi càng nhiều vật đã được fuse" (vòng lặp 4,76 s vs 1 lần 0,19 s). —
  [build123d algebra performance](https://build123d.readthedocs.io/en/v0.11.1/_sources/algebra_performance.rst.txt)
- OCCT blog (2008): boolean dựa trên giao lưới tam giác (IntPolyh); 2 solid 130+ mặt mỗi cái mất 67 s CPU ở
  `BopTools_DSFiller::Perform()` (nhân cũ); đa luồng tăng tốc 4× (mô hình 100+ mặt) đến 20× (vài chục mặt) – tức chi phí
  phụ thuộc rõ vào số mặt. — [Why Boolean Operations are so sloooooow](https://opencascade.blogspot.com/2008/12/why-boolean-operations-are-so-sloooooow.html?m=1)
- OCCT forum: phần tốn nhất là intersection; cặp được thử giao khi bounding box chồng nhau. —
  [OCCT forum](https://occt3d.com/dev/content/what-best-approach-cutting-out-many-objects-one/index.html)
- Rhino/SolidWorks: "boolean difference từng lỗ cực chậm khi số lỗ tăng". —
  [McNeel forum: Boolean difference speed for many holes](https://discourse.mcneel.com/t/boolean-difference-speed-for-many-holes/9243) *(qua snippet)*
- CadQuery: `clean=True` (ShapeUpgrade_UnifySameDomain) gây lỗi/tốn sau nhiều lỗ; workaround `clean=False`. —
  [CadQuery group](https://groups.google.com/g/cadquery/c/iDev-1SbPRM/m/4w67bZmlAAAJ) *(qua snippet)*

### Inferences
- Lập luận (không phải số đo): mỗi boolean tuần tự phải lọc/giao tool với **toàn bộ** thân hiện tại; thân có thêm ~3 mặt
  mỗi trụ → n trụ cho tổng chi phí ~ Σk ≈ n²/2 nếu bộ lọc bbox không loại hết. Thêm vào đó: SolidCraft mặc định
  `--validation each_feature` → kiểm toàn thân sau **mỗi** feature, cũng tăng theo kích thước thân → cũng ~n². Cả hai biến mất
  khi gộp thành 1 feature.
- Khay hub (`tray`, 344 lệnh, phần lớn là ống vạy + lỗ thoát âm) và nắp (155 lệnh × 2) là ứng viên chính cho 15 phút build.

### Gaps
- Chưa có số đo SolidCraft thực tế: cần `solidcraft-cli run build/hub.json --timings --profile` (sau khi build đang chạy xong)
  để xem ms của lệnh thứ 10 vs thứ 300 trên cùng thân, và tỉ lệ thời gian validation.

---

## 3. Tái cấu trúc cụ thể cho `build_hub.py` / `brick_lib.py` / pipeline

### Takeaway
Đo trước (`--timings --profile`), rồi theo thứ tự lợi/công: (1) bỏ dựng nắp 2 lần – dùng `solid.move copy` hoặc dịch STL bằng
trimesh; (2) núm/ống/lỗ thành 1 feature mỗi nhóm; (3) chế độ iterate `--validation off` + chất lượng thấp; (4) tách mỗi part
1 tiến trình song song; (5) cache theo hash (tham số + brick-system.json + mã) để chỉ dựng part đổi.

### Cited Findings (mã STLab – nguồn cục bộ)
- `brick_lib.Model` chỉ gom lệnh `solid.box`/`solid.cylinder` với `operation: join|cut, targets:[B]` – mỗi núm, ống, lỗ là 1
  boolean riêng lên thân đang lớn (`add_studs`, `add_skirt`, `block_cap`). `Model.export` luôn `quality="fine"`. —
  `claude-workspace/maker/stlab-goedu/level-1-preschool/solidcraft/brick_lib.py`
- `build_hub.py` dòng ~210: `for name, z0 in (('cap', 0.0), ('cap_asm', BT)): block_cap(...)` – dựng nắp 2 lần (155 lệnh mỗi
  lần ≈ 40 % số lệnh boolean). Ngay cuối file đã có tiền lệ dịch lưới bằng trimesh (`mesh.apply_translation([0, 0, Z])` cho
  các STL trong `hub-asm-tmp`). Các gate trimesh `contains()` 4000–10000 điểm/chi tiết cũng chạy mỗi lần. —
  `claude-workspace/maker/stlab-goedu/level-2-essential/solidcraft/build_hub.py`
- `run_all.py`: `ThreadPoolExecutor(4)` chạy 7 script build song song (mỗi script 1 tiến trình `solidcraft-cli`), sau đó slice
  tuần tự qua `memjob.py`, rồi `export_cad.py --fast` (chỉ ghi 3MF). Không có cache bước build. —
  `claude-workspace/maker/stlab-goedu/level-1-preschool/solidcraft/run_all.py`
- `export_cad.py`: file `*.cadhash` = `{script: md5(export_cad.py), flags, parts: {stl: meshhash.signature}}`; chỉ cache bước
  **phát hành** (STL → Blender `.blend` + SolidCraft `insert_mesh/convert` → `.sc/.step`); trùng thì in "CACHE" và bỏ qua.
  So chữ ký hình học có dung sai vì "boolean đổi cách chia tam giác mỗi lần dựng" – tức hash file STL thô không ổn định. —
  `claude-workspace/tools/cad-export/export_cad.py`

### Cited Findings (thực hành chung)
- Cache tự động của OpenSCAD theo cây con (CGAL/PolySet cache): ví dụ người dùng F6 lần đầu ~10 s, dựng lại ~0 s nhờ cache;
  Manifold Python thì không tự cache, phải tự lưu kết quả trung gian. —
  [OpenSCAD list (Jordan Brown)](https://lists.openscad.org/empathy/thread/FXBVTZ2M54VMZG45QU3P4IW2WNBG7TGD) *(qua snippet)*,
  [Manifold #383](https://github.com/elalish/manifold/discussions/383)
- OCCT: chế độ song song trong 1 boolean có, nhưng với ví dụ nhỏ overhead lớn hơn lợi; nhiều người báo `SetRunParallel` không
  giúp mấy → song song **theo part (tiến trình)** chắc ăn hơn song song trong 1 phép. —
  [OCCT forum](https://occt3d.com/dev/content/what-best-approach-cutting-out-many-objects-one/index.html)

### Đề xuất (Inferences – cần đo xác nhận trước khi áp)
**Bước 0 – đo (5 phút công, rủi ro 0).** Khi build hiện tại xong: `solidcraft-cli run build/hub.json --timings --profile
--json-out build/hub-timings.json` và một lần thêm `--validation off`. Xếp lệnh theo ms, so `boolean_ms` vs `tessellate_ms`
vs phần còn lại → biết 15 phút nằm ở boolean, validation, hay xuất STL fine (27 lần export).

**A. Nắp dựng 1 lần (lợi lớn, công nhỏ, rủi ro thấp).** Bỏ `cap_asm`; hoặc
- trong SolidCraft: `solid.move bodies:['cap'] translate:[0,0,BT] copy:true` (1 lệnh, giữ B-rep cho `.sc`), hoặc
- ngoài SolidCraft: chỉ xuất `hub-cap.stl` rồi trimesh `apply_translation([0,0,BT])` ra `asm-hub/cap.stl` – đúng mẫu đã dùng
  cho `hub-asm-tmp`. Ước lượng bỏ ~155/764 lệnh (~20 % lệnh; tỉ lệ thời gian thật phụ thuộc mục bước 0).
  Áp tương tự cho các khối cấp 1 nếu cũng dựng nắp in + nắp lắp riêng.

**B. Gộp feature lặp trong `brick_lib` (lợi lớn nhất dự kiến, công vừa, cần kiểm hình học).**
- `add_studs`: thay n lệnh `solid.cylinder join` bằng 1 sketch tại mặt z (vòng tròn Ø núm ở mọi vị trí không bị `skip`; hoặc
  1 vòng + `sketch.pattern.rectangular` nếu không skip) → **1** `solid.extrude` join `targets:[B]`.
- `add_skirt`: ống = 1 sketch nhiều vòng tròn (đường kính ngoài) đùn join 1 lần, rồi 1 sketch vòng trong đùn cut 1 lần; gân
  (box) có thể chung sketch chữ nhật.
- `block_cap`: lỗ ren / túi / lỗ xuyên cùng chiều sâu → 1 sketch, 1 cut.
- Phương án thay thế nếu sketch khó viết qua JSON: tạo các trụ thành body tool riêng (`new_body`), rồi
  `solid.combine target:B tools:[...] operation:join` **1 lần** (tool không chồng nhau → giống compound OCCT). Cẩn thận
  `touching` và `keep_tools`.
- Giữ API `Model.box/cyl` để không phải sửa mọi script build: thêm lớp "gom" (vd `m.batch(B, 'join')` gom các cyl cùng z0/z1/d
  rồi phát ra 1 lệnh khi `flush`) – các script khối cấp 1 hưởng luôn.
- Bắt buộc: chạy gate sau đổi (`closed`, `volume_mm3`, bbox, các `Checks`) so với bản cũ – thể tích phải khớp ~0,1 %.

**C. Chế độ iterate vs release (lợi vừa, công nhỏ).** Thêm cờ `--fast` cho build script:
`--validation off` (hoặc `each_step`→`off` chỉ khi iterate), `file.export_stl quality` thấp hơn `fine` (hiện cứng trong
`Model.export`), bỏ ghi `.sc` (`--save`) nếu không cần, bỏ hoặc giảm số điểm gate trimesh `contains()` (vd 1000 điểm thay
10000). Release giữ nguyên như hiện tại. Phù hợp quy ước có sẵn `export_cad.py --fast/--release`.
Rủi ro: tắt validation có thể để lọt body hỏng → release luôn bật; `closed` vẫn kiểm qua `inspect.measure`.

**D. Mỗi part 1 tiến trình (lợi theo số nhân CPU, công vừa).** `build_hub.py` hiện là 1 `solidcraft-cli run` cho khay + tầng
mạch + nắp + proxy. Tách thành 3–4 file lệnh (tray, body, cap, proxies) và chạy song song (như `run_all.py`). Thời gian ≈ part
lâu nhất thay vì tổng. Lưu ý RAM: quy tắc STLab bọc việc nặng bằng `memjob.py`; giới hạn số tiến trình song song theo RAM
trống. Cần giữ `hub.sc` gộp cho phát hành: hoặc chạy thêm 1 bước gộp (`file.insert_step` các part) chỉ ở `--release`, hoặc
để `export_cad.py` lo như các khối cấp 1.

**E. Cache theo hash nội dung (lợi rất lớn khi chỉ sửa 1 part, công vừa).**
- Khóa mỗi part = hash(**JSON lệnh SolidCraft của riêng part đó** + phiên bản `solidcraft-cli`). Hash JSON lệnh tự bao luôn
  `brick-system.json`, `hub-params.json` và mã Python (vì chúng chỉ ảnh hưởng hình qua lệnh sinh ra) – chắc hơn hash tham số
  thủ công. Trùng khóa + STL/sc còn → bỏ qua `solidcraft-cli run` cho part đó.
- Bước sinh JSON (Python, vài trăm ms) vẫn chạy mỗi lần; gate giải tích `Checks` vẫn chạy (rẻ).
- Khác `*.cadhash` hiện có: cái đó cache bước phát hành theo chữ ký lưới; cái mới cache bước dựng theo lệnh đầu vào – hai tầng
  bổ sung nhau, và tầng mới giúp tầng cũ trúng cache vì STL không bị dựng lại (không đổi tam giác).

**F. Ít ưu tiên.** Đổi sang nhân lưới (manifold3d) cho iterate: nhanh nhưng phải viết lại toàn bộ dựng hình, mất `.sc/.step`,
có ca đồng phẳng sai – không khuyến nghị khi A–E chưa làm.

Khuyến nghị thứ tự: **0 → A → C → B → D → E.** A và C rẻ, rủi ro thấp; B có thể là lợi lớn nhất nhưng phải xác nhận SolidCraft
thật sự gộp được (bước 0 + script thử 140 núm: tuần tự vs sketch-extrude vs combine).

### Gaps
- Không chạy build/đo được lúc này (build đang chạy) → mọi ước lượng tăng tốc cho SolidCraft là `TODO` cần đo.
- Chưa kiểm `sketch.create` + `sketch.circle`/`solid.extrude` qua `solidcraft-cli run` JSON có tiện cho ~140 profile không
  (giới hạn `sketch.pattern.rectangular` ≤ 500 bản – đủ).
- Chưa biết `solid.pattern.rectangular bodies:` tạo body riêng hay tự join; cần đọc kỹ mục lệnh hoặc thử.
- Chưa tìm được bài viết uy tín riêng về "content-hash caching cho build CAD"; đề xuất E dựa trên nguyên lý cache build chung
  và cơ chế `*.cadhash` sẵn có của STLab.
