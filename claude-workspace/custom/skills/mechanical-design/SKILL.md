---
name: mechanical-design
description: Thiet ke co khi cho du an maker STLab (khong phu thuoc CAD - SolidCraft mac dinh) - ga/khung, chon lo/chot/khe tu fit-library, mau thiet ke CyberBrick da chay, chot/truc khop quay, vach mong khi noi khe, support, huong dan lap cho hoc sinh, luu y dien, DAU RA FILE CAD BAT BUOC (.sc + .step + .blend), MOI cho tach part phai co moi ghep am duong/go pho bien (khong mat rap tron). Dung TRUOC khi dung bat ky chi tiet lap ghep, ga dong co, khung robot, hop so, vo hop.
---

# Thiết kế cơ khí STLab

> Tách từ skill `robotics-cad` (FreeCAD) ngày 2026-11-11, khi tooling FreeCAD chuyển vào
> `backup/20261111-legacy-freecad/`. Phần này dùng cho mọi CAD; CAD mặc định là **SolidCraft**.
> Các ví dụ pushrod-arm dưới đây là bài học thật từ thời FreeCAD; script của chúng nằm trong backup.

## Nguồn dữ liệu
- Danh mục linh kiện: `tools/parts-library/components.yaml`
  (nguồn duy nhất – không có bản sao). Đọc **trước** khi dùng thông số linh kiện; không có trong danh mục
  → nói rõ là chưa có nguồn, ghi `TODO`.
- Linh kiện có `thu_vien: cyberbrick` (CyberBrick của Bambu Lab): model nằm ở
  `community/cyberbrick-official/models/<model>` (STEP + STL chính thức,
  datasheet trong `../pdf/`). Bộ thu XA004 cần 7,4–12,6 V; hộp pin 3 × AAA (4,5 V) chỉ đủ cho bộ phát.
- Linh kiện có `thu_vien: boards` / `espressif`: đường dẫn tính từ `library_roots` trong `components.yaml`
  (board Arduino + module ESP32 chính hãng; Pi 5, Pi Zero 2 W, ESP32-DevKitC V4, ESP32-S3-DevKitC-1, STM32 Nucleo-64,
  Blue Pill, D1 mini, ESP32-CAM **dựng từ bản vẽ**).
  Mục có `dung_tu_ban_ve: true`: lỗ bắt + vị trí cổng tin được; chiều cao linh kiện là ước → chừa khe, nhắc đo hàng thật.
- `bbox_mm` là hộp bao **gồm cả chân/cổng nhô ra**; khoảng cách lỗ bắt lấy từ `thong_so`, không suy từ bbox.

## Khi thiết kế gá/khung
1. Hỏi (nếu chưa rõ): linh kiện nào, gắn vào đâu, vật liệu in, có cần tháo lắp không.
2. Lấy kích thước từ danh mục; chỗ nào nguồn mâu thuẫn (vd. SG90) → thiết kế có rãnh/khe chỉnh,
   và nhắc đo hàng thật.
3. Tham số hóa: file `*-params.json` cạnh script dựng (độ dày thành, dung sai, đường kính lỗ).
4. Kiểm tra: in được không cần support không? thành ≥ 2 đường in? lỗ M3 chừa dung sai (giá trị trong
   chưa có số đo in thử → TODO)?
   **Support (Tuan 2026-10-25): KHÔNG vẽ/dựng support vào model hay STL** (không `Support_*`, `support: true` chỉ là
   ghi chú) – Tuan tự tô support trong Bambu Studio. Support tự vẽ từng lấp lỗ trục Worm và rãnh thanh răng Housing của
   pushrod-arm. Việc của mình: báo rõ chi tiết/vùng nào CẦN support (printability WARN: mm², z) và **lỗ/khe/rãnh chức
   năng nào phải giữ trống** (để Tuan không tô support vào đó). Ưu tiên vẽ để khỏi cần support (vát 45°, giọt nước).
   **Nới khe / khoét rãnh → kiểm lại thành bên ngoài** (Tuan 2026-10-25: Housing pushrod-arm "mất 1 bên thành phía
   ngoài, bật support hay không đều bị"): nới rãnh thanh răng lên ±6,3 mm trong khi mặt ngoài vỏ ở 6,5 mm → vách
   **0,2 mm** < 1 đường đùn → slicer bỏ hẳn, in ra hở thành (check/printability đều không báo). Mỗi lần cắt/nới hốc,
   đo vách còn lại tới mặt ngoài ≥ **2 đường in** (≈ 0,9 mm với profile classic 0,42 + 0,45). Đắp ra ngoài thì chạy
   `kinematics_test.py` – Housing chỉ đắp được 0,7 mm vì Boom001 vào tới cách 1,0 mm khi xi-lanh duỗi hết. Cách tìm:
   cắt lưới **theo hướng in** (lấy từ 3MF) từng lớp 0,2 mm, mặt cắt có 2·diện tích/chu vi < 0,45 mm = vách mỏng.
5. Báo lại: kích thước chính (mm), khối lượng ước tính (vật liệu PLA/PETG), các giả định.

## Đầu ra file CAD – BẮT BUỘC mọi dự án (Tuan 2026-11-06, nhắc lại 2026-11-27: "CAD không có file cho Blender hay bất kì phần mềm CAD nào")
Chỉ có STL hướng in / 3mf là **thiếu** – Tuan cần mở ra đo để tự tìm chỗ sai. Dù dựng bằng Blender, SolidCraft hay script:
1. Script dựng xuất `out*/asm/<chi-tiet>.stl` – mỗi chi tiết **đúng vị trí lắp**, mm (không phải hướng in).
2. **Vòng sửa** (Tuan duyệt 2026-11-27): `export_cad.py <asm> <ten> --fast` → chỉ `<ten>.3mf` (~1 s, mỗi part 1 object có tên, mm).
   **Phát hành / trước khi báo Tuan đo**: chạy không `--fast` (vd. `run_v3.py --release`), có cache chữ ký hình học → cạnh `asm/`:
   - `<ten>.sc` SolidCraft (mặc định, mỗi chi tiết 1 component, đã Convert Mesh → solid, đo mặt/cạnh được)
   - `<ten>.step` mở bằng Fusion 360 / FreeCAD / Onshape / SolidWorks
   - `<ten>.blend` Blender, mỗi chi tiết 1 object, đơn vị mm
   Công cụ tự làm sạch lưới (gộp đỉnh, pháp tuyến) và báo chi tiết nào không thành solid – không im lặng.
3. Gắn bước này vào **lệnh 1 lệnh của dự án** (`run_*.py`, chạy song song với kiểm) – không để phụ thuộc trí nhớ.
   Mẫu: `maker/english-teacher/cad/run_v3.py`. Dự án dựng thẳng bằng SolidCraft: `.sc` gốc + `--out x.step`.
4. Các file này không commit (gitignore) nhưng **phải có trên máy**; trước khi báo xong kiểm file tồn tại và đưa đường dẫn
   `.sc` trước, `.step`/`.blend` sau, rồi mới tới bàn in `.3mf`.

## Tiết kiệm thời gian vòng sửa (Tuan duyệt 2026-12-16)
- **Số lắp ghép từ Tuan → hình duyệt kích thước trước** (`tools/parts-library/dim_sketch.py`, skill `parts-library` bước 6), CAD sau.
- **Đang sửa theo bàn thử → chỉ chạy kiểm nhanh (`--checks-only`, vài giây) + dựng/cắt lớp BÀN THỬ.** Dựng đủ + cắt lớp bộ in chính
  MỘT lần khi bàn thử đạt (bộ chính chưa in thì cắt lớp mỗi vòng là phí ~20 ph).
- **Va chạm lắp ráp = giao khối**: `tools/model-study/.venv/Scripts/python.exe tools/print/scripts/collide.py <asm> --solids a,b --pairs a:b`
  (manifold3d, vài giây, ít RAM). KHÔNG dùng `trimesh.contains` trên lưới lớn (hub GoEdu: ~10 ph, 8 GB, hết RAM 2 lần).
  Ngưỡng ≤ 0,01 mm³; đã thử bắt va chạm thật (dịch 1,5 mm → 60 mm³).
- Script dựng tự chuyển STL cũ không còn trong bản dựng ra `backup/<ngày>-...-stale-asm/` trước khi kiểm (file cũ từng làm FAIL giả).
- Việc độc lập (bàn thử + bộ chính, nhiều dự án) chạy song song nền, mỗi việc bọc `memjob.py 10`.

## Đo lường mỗi lần chạy + sau mỗi lần in (Tuan duyệt 2026-11-27)
- Lệnh 1-lệnh của dự án (`run_*.py`) ghi `cad/metrics/runs.jsonl` qua `tools/metrics/runlog.py` (thời gian, RAM đỉnh tiến trình con,
  cache hit/miss/partial, số tam giác, commit, mode) và tự in `CHAM DI:` khi 2 lần liên tiếp vượt trung vị + MAD. Xem: `python tools/metrics/runlog.py <metrics>`.
- Sau mỗi lần Tuan in/lắp: ghi `python tools/metrics/printlog.py maker/<du-an> --yaml ... --plates ... --result pass|rework|fail --fit <moi-ghep>=tight|ok|loose --cause ...`
  (`prints.jsonl`, commit được) → `--report`: tỉ lệ đạt, khe vừa/chặt/lỏng theo mối ghép, Pareto nguyên nhân. Dùng để chỉnh bảng khe.
- Trong Blender: `cProfile` KHÔNG thấy thời gian `bpy.ops`/depsgraph → muốn tách thời gian từng boolean/part phải tự đặt timer.

## Tách part – LUÔN có mối ghép định vị, KHÔNG BAO GIỜ mặt ráp trơn (QUY TẮC CỨNG, Tuan 2026-11-27)
Mọi chỗ tách part (vỏ 2 nửa, tách màu hạn chế AMS, tách vì to quá bàn in, nắp/hộp, khay/vách) phải có **mối ghép âm dương
hoặc dạng gờ phổ biến** để tự định vị trước khi bắt vít/dán. Mặt phẳng trơn + vít = 2 part trượt lệch, khó lắp (Cú Bông v3).
Chọn dạng **ngay khi quyết định đường tách**, trước khi đặt vách/giếng vít sát mặt ráp; ghi dạng + khe vào bảng khe CLAUDE.md dự án.

| Dạng | Dùng khi | Số mặc định (khe = thật + 0,2, maker/CLAUDE.md) |
|---|---|---|
| **Gờ – rãnh liền** (tongue & groove, lip) | vỏ/hộp, nửa mang gờ KHÔNG có vách trong chạm mặt ráp, hoặc nửa đó in hướng khác | gờ ≥ 1,0 dày (≥ 2 đường in) × 1,5–2,0 cao; rãnh +0,2 bề dày, +0,2 đáy; thành còn lại ≥ 1,2 |
| **Bậc chồng mép** (rabbet / half-lap) | thành mỏng 2–3 mm, cần kín sáng/kín bụi | bậc = ½ thành, chồng 1,5–2,0; khe 0,2 |
| **Gờ rời** (spline, vòng in phẳng) | cả 2 nửa in úp mặt ráp và có vách trong trên mặt ráp (gờ liền sẽ nhấc vách → support) | gờ 1,0 × 4,0 (2,0/nửa), rãnh 1,2 × 2,2 mỗi nửa – mẫu Cú Bông `seam-spline` |
| **Chốt định vị** (pin/dowel + lỗ) | part phẳng ghép mặt, tách vì to quá bàn, cần tháo lắp nhiều | chốt in Ø3–4 hoặc đoạn filament 1,75; lỗ + 0,2; ≥ 2 chốt, xa nhau tối đa; lấy số fit-library nếu có |
| **Mộng đuôi én / mộng vuông** (dovetail, mortise) | tách part dài/to quá bàn in, chịu kéo trong mặt phẳng | góc đuôi én 10–15°, khe 0,2/bên; vát 0,5 đầu mộng |
| **Lẫy gài** (snap-fit) | nắp/bụng/mặt nạ tháo không cần vít | dày 1,2, gờ 0,6–0,8, khe 0,2 – **in mẫu thử** (chưa có số PETG in thật) |
| **Ngàm xoay** (bayonet) | vòng tròn: vành loa, nắp tròn | khe ≥ 0,40–0,45 (đã in thật, Cú Bông) |
| **Côn tự định tâm 45°** | mối ráp tròn/oval cần tự canh tâm, in không support | côn 45° cả 2 bên, khe 0,2 pháp tuyến |

**Ràng buộc in (bắt buộc kiểm):** part mang phần nhô ra in úp mặt ráp xuống → mọi mặt khác trên mặt ráp bị nhấc khỏi bàn
đúng bằng chiều cao phần nhô → support. Phần chìa < 2,5 mm (`short_overhang_mm`) printability bỏ qua; mặt nhấc lớn hơn → đổi
dạng (gờ rời / chốt) hoặc đổi nửa mang gờ. Trần rãnh âm hướng xuống bàn: rộng ≤ 2,5 hoặc vát 45°.
**Gate:** assembly-check phải có mối ghép mới trong `assembly.json` (đường lắp + được giữ), `kiem-lap-rap-moi-cap-part`;
render/plot mặt ráp kiểm gờ chạy ở đâu, bỏ mẩu < 20 mm (dễ gãy). Mối ghép chưa có số in thật → ghi `TODO in thử` + đưa vào bàn thử nhỏ.

## Bắt vít phải giữ chắc + lắp được (Tuan 2026-11-27, Cú Bông v3)
- **Không giữ chi tiết bằng 1 điểm vít** (vành loa chỉ vây trên → rơ ~0,7 mm dọc trục qua khe côn 0,3). Mỗi chi tiết chịu lực/rung:
  ≥ 2 điểm giữ cách xa nhau (vd. vây trên + vít đáy qua đế) hoặc 1 vít + mặt tựa định vị đối diện.
- **Ngàm xoay chịu rung (loa)** → thêm nấc khóa: gờ < min(khe rãnh, khe ấn tới đáy) – 0,05 (Cú Bông: gờ 0,20, ấn 0,25 < 0,3).
- **Chi tiết nhỏ hơn ống thử Ø31,7 (bé < 3 tuổi hóc)** → không giữ chỉ bằng lẫy; dùng **vít giấu từ trong**. Lẫy 1 chiều = tháo là gãy.
  Giãn nở nhiệt PETG (~0,05 mm trên Ø36, ΔT 20 °C) nhỏ hơn khe 0,2 – vấn đề thật của lẫy là sai số in + chùng dần.
- **Mọi vít phải có đường tua vít thẳng** (Ø8 × 80) tại đúng bước lắp + lỗ mồi đủ vật liệu → khai báo vào gate
  (`hidden_screws`/`screws6` trong params, gate_owl_v3 mục 2/2b); chặn đường → **đổi thứ tự lắp** trước khi đổi hình.
- **Vít giấu cần mặt tì phía trong in được:** vỏ in úp mặt ráp → mặt tì hướng về bàn = trần. Sau khoang rộng KHÔNG đóng vách đặc được
  (nón đặc đỉnh hướng xuống bàn = lơ lửng, slicer FAIL). Cách in được: hốc sâu kết thúc côn 45° (mỏ), hoặc **thanh kẹp rời** in phẳng,
  hai đầu vát theo côn 45° sẵn có (bụng Cú Bông `belly-clamp`), chống xoay bằng vấu chữ D (cạnh phẳng chỉ trong bề dày vách, mặt dưới vát 45°).

## Tra kho thông số lắp ghép – BẮT BUỘC (Tuan 2026-10-30)
Trước khi chọn bất kỳ đường kính lỗ/chốt/khe nào: `tools/model-study/.venv/Scripts/python.exe
tools/model-study/fit-library/fit_lib.py recommend <interface>` (vd `rotate-joint-5mm`, `screw-M2.5`). `basis: verified`
= STLab in thử thật → dùng; `community` = số lấy từ **sản phẩm hoàn thiện đã chạy** (Tuan 2026-10-31) → dùng làm mặc
định, ghi nguồn trong spec. Xem `print` của mục: tác giả in **PLA, không bù lỗ** → số đã gồm co lỗ của PLA; STLab in PETG
thì chỉ mối **ép** (moay-ơ, nam châm) cần in 1 chi tiết trước khi in cả bộ. Không có trong kho → `TODO`, không đoán.
Số mới đo/in thử → thêm vào kho (skill `model-study`).
Lưu ý: khe 0,40 (tipflow) là khớp **1 lỗ**; chốt xuyên **nhiều** chi tiết STLab đã in thật 0,4 → kẹt, dùng 0,6 (mục dưới).

## Mẫu thiết kế đã chạy – học từ model cộng đồng (CyberBrick)
Chi tiết + số: `docs/research-notes/` (`tipflow-robotic-arm-fits.md`, `mec-1-forklift-fits.md`). Ưu tiên các mẫu này
thay vì tự nghĩ cách mới:
- **Bánh vào trục ra hộp số 030:** lỗ **double-D** ép chặt, không vít (MEC-1: tròn Ø5,53, phẳng cách 3,80; trục hãng
  Ø5,3 / 3,6). Vỏ đỡ trục ra Ø5,7 (2 tác giả cùng số). Tháo bánh dễ hỏng hộp số → ghi vào ASSEMBLY.md.
- **Hộp số tự in:** chỉ có motor + bộ bánh răng rời (vd 48:1 kit Ultimate) → in vỏ + nắp, M2.5 xuyên Ø2,7 + bậc đầu Ø5,0.
  Đã có vỏ hãng (LA024/LA013) thì không in.
- **Chốt in nằm ngang:** Ø4,7 vát 2 mặt còn 4,07 (in nằm, bền theo thớ), mũ Ø6, vào lỗ Ø5,0 (khe 0,3) – khớp nâng/xích.
- **Xích lắp bấm:** lưỡi lỗ Ø5,0 dày 3,4 trên chốt liền Ø4,4 dài 3,8, bóp nhẹ để lắp; in 100 % infill.
- **Vỏ trên không vít:** 4 trụ Ø7,5 (đầu Ø4,0 / vai Ø6,5) đẩy vào lỗ vỏ dưới rồi trượt ra sau để khóa + nam châm 4×2
  (ổ Ø4,1 sâu 2,1–2,2, nhỏ keo, đúng cực) → mở vỏ nhanh, hợp học sinh.
- **Vít:** M2.5×6 BHCS (lục giác 1,5) cho mọi mối ghép; tự ren Ø2,2–2,4, xuyên Ø2,7–2,8. Servo 9g: 2 lỗ cách 27,8, Ø1,8–2,0.
- **Arm servo 9g in 3D (2026-11-12, `tools/parts-library/printables/servo-horn-sg90`):** lỗ trục **tròn, không vẽ răng** – miệng Ø5,00 sâu 0,49
  rồi côn tới Ø4,64 ở sâu 2,70, ép thẳng lên trục khía (Print2Drive, A1 + PETG, vừa SG90/MG90/PG001/PG002). Vít Ø2,70 +
  loe 90° lên Ø5,00. Lỗ arm in ≥ Ø1,2 (Ø1,0 đúc của CyberBrick in ra bít). Dáng tương thích CyberBrick: fit-library
  `cyberbrick-horn/link-hole`. Cần arm servo → copy `params.json` dự án này, đừng vẽ lại hub.
- **Khung kiểu Technic, lắp không vít (2026-11-18, DDWMAKER Modular Bricks Kart, `ddwmaker-mecanum-kart-fits.md`):**
  dầm pitch 8, dày 8, lỗ Ø4,92 xuyên + bậc Ø6,1 sâu ~0,9 hai mặt. **Chốt in nằm ngang** Ø4,6 vát 2 mặt còn 3,8, gờ giữa
  Ø5,6 (nằm trong bậc), 2 đầu ngạnh Ø5,84 + khe xẻ dọc 2,4–3,0 để bóp lọt rồi bung → bấm được, rút được bằng dụng cụ
  nhổ chốt in kèm. Vỏ mô-đun (receiver, pin, servo) có lỗ Technic → ráp như xếp gạch; in dư ~5 % số chốt. fit-library
  `ddw-kart/technic-pin-printed`.
- **Bánh mecanum in (cùng nguồn):** Ø48,2, 8 con lăn TPU 90A Ø10,6×25,4 (lỗ Ø4,02, in 0 % infill 3 vách) + 2 bạc PLA
  Ø3,96 có vành Ø6,4 ép 2 đầu, bạc lỗ Ø2,44 quay trên **trục đồng Ø2×33** (khe 0,44). Đầu trục nằm trong lỗ mù Ø2,2
  nghiêng 45° của 2 nửa vành, bị kẹp khi siết 3 vít M2.5 (tự ren Ø2,3, xuyên Ø2,9 + bậc Ø5,2) – không ép trục, không keo.
  Bánh A/B đối xứng gương, có khắc chữ. Khớp lục giác ~6,12 vào servo 360° (PG002) – 4 servo thay 4 motor vì receiver
  CyberBrick chỉ có 2 cổng motor nhưng 4 cổng servo.
- **Support:** tác giả chỉ bật cho 1–2 khung lớn; còn lại thiết kế để in không support (đúng luật Tuan: không vẽ support vào STL).

## Chốt / trục khớp quay (cập nhật 2026-10-25 – Tuan: chốt pushrod-arm "quá khít", "rỗng sẽ yếu lực")
**Ca thật pushrod-arm:** chốt xuyên nhiều chi tiết (`Pin_S`: Turret_one_piece ↔ Spacer_S ↔ Boom001) in Ø5,0 trong lỗ Ø5,4
= khe **0,2 mm/bên** → in ra **không nhét vào được**; ruột chốt **rỗng vì in infill 40 %** (model đặc); `Pin_jaw2` in
**đứng**; lỗ vít M2.5 sâu đúng bằng phần vít ăn vào (vít chạm đáy). Đã sửa (`freecad/scripts/history/
2026-10-25_pins_clearance_solid.py <D>`): thân Ø4,8 (0,3 mm/bên), vát đầu 0,4, mặt phẳng đáy, lỗ vít sâu 5,5, bàn in
P8 đặc 100 %, bộ chốt thử `print/print-pin-gauge.yaml`, test `T7Pins`.

**Quy trình chốt / trục cho mọi dự án:**
- Chốt xuyên **nhiều** chi tiết: khe tính với **MỌI** lỗ dọc chốt (lỗ nhỏ nhất quyết định), không chỉ 1 lỗ.
- Chi tiết có lỗ đã in, chỉ sai khe → **sửa (thu nhỏ) chốt, in lại chốt**, không in lại chi tiết lớn.
- **In bộ chốt thử trước** (vài cỡ cách 0,1 mm, vạch đánh dấu trên mũ, ~10 phút) cắm vào lỗ thật → chọn cỡ → chạy script với cỡ đó.
- Lỗ vít ở đầu chốt: Ø mồi theo vít (M2.5 tự ren trong PETG: Ø2,2), **sâu = chiều dài vít − washer + 0,5–1 mm**; không khoan sâu hơn.
- Chi tiết nhỏ **chịu lực** (chốt, trục, then, vấu) → bàn in riêng **100 % infill**; ghi trong print.yaml, không để chung bàn 40 %.
- Script đổi chốt trong hệ riêng (Placement ≠ I, vd. chốt đi theo cụm kẹp): dựng hình trong hệ riêng rồi gán `Shape` +
  đặt lại `Placement`; **không dùng `transformShape` để đổi hệ** (FreeCAD chỉ gán Placement → bị áp 2 lần, lỗi thật 2026-10-25).
- `BoundBox` của mặt cong có thể rộng hơn thật (~0,4 mm) → kiểm vị trí bằng `isInside` / mặt cắt, không tin hộp bao.
1. **Ưu tiên trục kim loại cho khớp chịu lực:** bu lông/chốt thép (vd. M5 hoặc chốt Ø5 xuyên lỗ in Ø5,4–5,6) + đai ốc
   khóa nylon hoặc phe/vít đầu. Thép không gãy theo lớp, không mòn, không cần in lại khi hỏng. Cánh tay mở dùng ổ bi /
   bạc ở khớp (BCN3D Moveo: 608ZZ, 62x, bạc tự bôi trơn – `docs/cad-mechanisms-teaching-research.md` mục 1).
   Chỉ dùng chốt IN cho khớp nhẹ hoặc khi Tuan muốn toàn bộ in.
2. **Chốt in (nếu dùng):**
   - In **NẰM** (trục song song bàn) để lớp chạy dọc chốt: PETG Basic σ kéo XY 51 MPa, theo Z chỉ 35 MPa (TDS, −31 %) →
     chốt in đứng gãy ngang theo lớp. Thêm **mặt phẳng D ~0,5 mm** ở đáy để nằm vững, không cần support.
   - **Đặc 100 %** (infill 100 % hoặc đủ vòng tường); Ø ≥ 5 mm; không khoét lỗ dọc suốt thân (lỗ vít chỉ ở đầu, sâu tối thiểu).
   - Vát 0,3–0,5 mm hai đầu chốt và miệng lỗ (dễ luồn, bù elephant foot).
3. **Khe theo kiểu lắp** (ghi rõ trong script + test, không dùng một số chung):
   | Kiểu | Khe mỗi bên | Ví dụ |
   |---|---|---|
   | Ép / cố định | 0–0,1 mm | chốt hộp số Ø3,9 / Ø4,0 |
   | Trượt chặt (không quay) | 0,2 mm | — |
   | **Quay / trượt nhiều** | **≥ 0,3 mm** (Prusa KB: chi tiết chuyển động ≥ 0,3 mm – `TODO` nguồn không nói rõ mỗi bên hay tổng → lấy mỗi bên cho chắc) | chốt khớp tay, bánh răng, rãnh trượt |
   | Trục kim loại trong lỗ in | 0,2–0,3 mm | bu lông M5 trong lỗ Ø5,4–5,6 |
   Lỗ in nhỏ hơn bản vẽ (nophead polyholes); lỗ NGANG (trục song song bàn) còn bị dẹt đỉnh → dùng lỗ giọt nước / vát đỉnh.
   Số cuối cùng chốt bằng **mẫu thử** trên máy thật: chốt → bộ chốt thử (`make_pin_gauge.py` của pushrod-arm làm mẫu);
   lỗ/hốc khác → coupon 0,1–0,4 mm (`TODO` chưa có coupon chuẩn STLab).
   **Đặt tên bàn in thử (Tuan 2026-12-15: "để dễ phân biệt")** – mọi bàn chỉ để thử khe/lắp, không phải chi tiết thành phẩm:
   yaml `print/print-testing-<ten>.yaml`, `plates_dir: plates-testing-<ten>` → file in `plates-testing-<ten>/print-testing-<ten>.3mf`.
   Giữ tiền tố `plates-` vì Toolhub (`studio/toolhub/prints.py`) chỉ nhận thư mục `plates/` hoặc `plates-*`. Script dựng mẫu thử:
   `build_fit_test_<ten>.py`, STL ở `stl-fit-<ten>/`. Mẫu cũ (`plates-*-fit`, `plates-*-test`) đổi tên khi đụng tới, thư mục cũ → backup.
4. **Kiểm bằng hình học, đưa vào test:** với mỗi chốt, đo đường kính thân + mọi lỗ đồng trục trên chi tiết lắp → khe ≥ ngưỡng
   theo kiểu lắp; báo chốt in đứng / chốt < 5 mm / thân bị khoét dọc (`WARN`).

## Hướng dẫn lắp cho học sinh (Tuan 2026-10-25: "học sinh lớp 6 lắp sẽ khó lắm. chi tiết từng bộ phận")
Mẫu: `maker/pushrod-arm/ASSEMBLY.md` (34 bước) + `freecad/scripts/render_assembly_steps.py` + `tools/print/scripts/assembly-pdf.py`.
- **Mỗi bước 1 việc**, gom theo cụm (Đế, Mâm, Tháp, …); lắp cụm con trên bàn rồi mới gắn lên máy.
- Mỗi bước: **Cụm** · **Cần lấy** (tên dễ hiểu + `Label` × SL + "bàn Px" / "mua") · 3 ảnh · các bước đánh số (câu ngắn) ·
  **Kiểm tra** (làm đúng mới sang bước sau) · **[Cần người lớn]** ở tiêu đề khi có mạch/động cơ/pin/đo tư thế.
- **Ảnh (phong cách Tuan duyệt 2026-10-25, `docs/assembly-instructions-style-research.md`):** 1 ảnh "thao tác" / bước –
  chi tiết **mới vàng STLab #E8B33A**, đã lắp **xám nhạt đặc #D3DDD8**, mọi chi tiết **viền #16231D** (FreeCAD `Flat Lines`);
  chỉ hiện **cụm đang lắp**; **tách chi tiết mới theo hướng lắp + đường nét đứt** tới chỗ gắn; chụp 2400×1800 → tự cắt
  khung → 1200×900; ảnh bìa màu thật. KHÔNG làm mờ (trong suốt) cả máy, KHÔNG dùng màu chọn xanh của FreeCAD.
  Bước lặp (vd. xi-lanh thứ 2) gộp 1 bước "làm giống bước …". Mẫu: `pushrod-arm/freecad/scripts/render_assembly_steps.py`
  (bảng bước: bối cảnh, chi tiết mới + vector tách, cụm di chuyển cùng, hướng nhìn) + `crop_assembly_images.py`.
  Render qua `gui_run.py`; **tự kiểm ảnh trắng và chụp lại**; `steps.json` báo chi tiết chưa thuộc bước nào → phải rỗng.
- Phần kỹ thuật (tự hãm, tỉ số, TODO) để mục **Ghi chú cho thầy/cô** cuối file. Lưu ý BẮT BUỘC (pin, servo không bảo vệ
  kẹt, mỏ hàn…) – xem memory "Lưu ý vào hướng dẫn lắp" và `backup/20261111-legacy-freecad/tools/robotics-cad/CLAUDE.md`.
- **Sai kích thước linh kiện → sửa chi tiết gốc** (vd. trụ đế đúng chiều cao bộ thu), không thêm ống kê/đệm tạm. Chỉ kê tạm khi
  chi tiết gốc đã in và Tuan đồng ý; khi đó ghi ngay việc "làm lại chuẩn" vào README mục nâng cấp (pushrod-arm
  `Receiver_riser` 2026-10-25).
- Thứ tự lắp phải xét **hành vi cơ cấu** (tự hãm, chỉ vào được 1 hướng) – quét đường lắp từng cụm trên model, không chỉ tiếp xúc.

## Điện (nhắc khi ghép linh kiện)
- ESP32/Pico là logic 3.3 V: HC-SR04 Echo (5 V) cần chia áp; servo/động cơ cấp nguồn riêng, chung GND.
