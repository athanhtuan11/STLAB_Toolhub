---
name: stlab-brick-block
description: Thiet ke gach va khoi dien tu he gach STLab (STLab GoEdu - cap 0 mau giao) bang thu vien tham so brick_lib + MOT file so chung brick-system.json - num O5,10 / ong O6,50 da in that, vay kep num, nap co num, go-ranh, vit M2.5 tu day, o mach RJ45 ra chan. Dung khi tao khoi moi (den, servo, motor, banh, bo nao...), them loai gach/tam, hoac khi Tuan bao doi kich thuoc (num, ong, mach RJ45, jack, vit...) - chi sua so chung roi chay run_all.py la moi chi tiet doi theo.
---

# Hệ gạch STLab – khối điện tử + gạch thường (Tuan 2026-12-04)

Chỗ làm: `maker/stlab-goedu/level-1-preschool/solidcraft/`. Bối cảnh: `maker/stlab-goedu/level-1-preschool/design/form-spec.md`, bảng khe `maker/stlab-goedu/CLAUDE.md`.

## Một nguồn số
| File | Chứa | Ai đọc |
|---|---|---|
| `brick-system.json` | **số chung**: lưới 8/3,2, núm, ống, váy+gân, nóc gạch, sàn/vách/nắp khối, gờ–rãnh, vít M2.5, mạch RJ45, jack, màu | mọi script qua `brick_lib.load_system()` |
| `brick_lib.py` | hàm dựng: `Grid`, `Model`, `add_skirt`, `add_studs`, `brick`, `block_body`, `block_cap`, `rj45_pocket`, `rj45_proxies`, `Checks` | mọi `build_*.py` |
| `<khoi>-params.json` | **chỉ số riêng** của khối (cỡ nx×ny, số tấm, vị trí vít, linh kiện bên trong) | `build_<khoi>.py` |
| `bricks-params.json` | danh sách gạch/tấm thường | `build_bricks.py` |
| Mẫu khối có sẵn | `build_light_block.py` (LED, 6×6), `build_servo_block.py` (servo + đĩa xoay, 6×8; servo giả từ STL hãng), `build_motor_block.py` (motor 030 + hộp số nằm ngang, 12×7 × 9 tấm, mayơ + lốp LA027; kiểm điểm mẫu linh kiện không xuyên thân), `build_touch_block.py` (nút XA008 bắt 2 vít từ trên vào trụ + mũ Ø20 có gờ chặn dưới nắp, 6×8; nắp `stud_skip` quanh lỗ; kiểm STL hãng nâng 0,1 bỏ mặt tì) | chép làm mẫu |
| Tấm đế lớn | `bricks-params.json` mục `"kind": "base"` (tấm phẳng + núm, không ống, file `baseplate.sc` riêng) | gạch ≥ 16×16 đủ ống làm SolidCraft treo (> 20 ph, 4,7 GB) |

**Đổi số** (Tuan đo hàng thật, in thử khác đi): sửa đúng 1 chỗ trong `brick-system.json` (vd `rj45_board.w`, `jack.h`, `stud.d`)
→ `python run_all.py` → đọc dòng PASS/FAIL. Không chép số chung vào params riêng hay vào script.
Số đã in thật (núm 5,10, ống 6,50, tự ren 2,4) chỉ đổi khi Tuan báo kết quả in mới → cập nhật cả fit-library.

## 1 lệnh
`python run_all.py` = dựng mọi chi tiết song song + kiểm hình học + cắt lớp mọi yaml `print/print-preschool-*.yaml` + `.3mf` lắp ráp.
`--release` thêm `.sc/.step/.blend` (trước khi báo Tuan đo). `--no-slice` khi lặp nhanh.
`--fast` = SolidCraft `--validation off` (vòng sửa, ~1,4× nhanh hơn; **cấm** đi cùng `--release`). `--hub` thêm hub chung. `--force` bỏ cache.
Cache dựng (2026-12-18): khối có script + `brick_lib` + `brick-system.json` + params/STL nó đọc + bản CLI không đổi → bỏ qua (chạy lại ~10 s).
Mỗi lần chạy ghi `maker/stlab-goedu/metrics/runs.jsonl` (`python tools/metrics/runlog.py maker/stlab-goedu/metrics` xem lịch sử).
Thêm khối mới → thêm vào `BUILDS`, `YAMLS`, `ASMS` trong `run_all.py`.

**Tốc độ (2026-12-18, đo):** boolean trên cùng 1 thân chậm dần theo số lệnh (O(N²)). `Model.run()` tự **gộp** trụ/hộp join|cut
cùng thân + cùng (z0, cao) trong 1 đợt liên tiếp thành 1 sketch + 1 extrude (`coalesce`; hub 118 → 48 s, 87/87 thân giống hệt).
Hình chạm/lồng nhau tự tách ra (SolidCraft: lồng → thành lỗ, chạm cạnh → lỗi). Cứ viết `m.cyl`/`m.box` từng cái, đừng tự gộp tay;
tắt để dò lỗi: `STLAB_NO_COALESCE=1`. Bản ở vị trí lắp (nắp, mũ nút, đĩa) = `m.copy(src, dst, dz=...)`, **không** dựng lại lần 2.

## Quy tắc hình học (đã chốt, đừng phá)
- Tọa độ: tâm XY, z = 0 mép váy, **−Y = mặt trước** (mặt có jack RJ45).
- Khối điện tử: kích thước **bội 8 mm**, cao **bội 3,2 mm** (tấm). Váy cao 2,4 (núm 1,8 + 0,6), sàn 0,8 là cầu giữa các ống.
- **Vít giữ nắp: ≥ 2 vít M2.5×6 từ ĐÁY, chỉ đặt ở vị trí ống của lưới** (`Grid.tubes()`; `block_body` assert) – chỗ khác sẽ cấn núm khối bên dưới.
  Ống ở vị trí vít đổi lỗ Ø5,2 (lục giác chữ L 1,5 luồn vào), trụ vít lên tới mặt thân, nắp tự ren Ø2,4.
- Thân–nắp luôn **gờ–rãnh** (không mặt ráp trơn); nắp in phẳng, núm lên; thân in đứng, váy xuống bàn.
- Mạch RJ45 (bản ngang, Tuan tự hàn jack lên bo trần): ô định vị +0,2/bên trên gờ kê 3 (mối hàn dưới bo), mép trước bo sát vách trước,
  khe chữ U mặt trước = thân jack + 0,2, khe trên jack ≤ 1,5 (băng keo xốp). **Hàn dây vào bo trước khi lắp; không hàn header đực chĩa xuống.**
- Khối cao hơn 8 tấm: `rj45_pocket(m, B, ctx, S, under=...)` nâng gờ kê để khe trên jack vẫn ≤ 1,5 (9 tấm → under 6,2).
- Va chạm linh kiện (STL hãng / hộp giả) ↔ thân/nắp: `collide_pairs({ten: mesh}, [(a, b)], BUILD/collide-<khoi>)` + `c.no_hit(...)`
  = thể tích giao khối ≤ 0,01 mm³ (`tools/print/scripts/collide.py`, manifold3d, vài giây; 2026-12-18 thay `trimesh.contains` 2–4 ph, 3–5 GB).
  Chỉ liệt kê cặp cần kiểm (vít giả cố ý ăn vào lỗ). Mặt tì chung cho giao ~0; cần bỏ mặt tì thì dịch bản sao 0,1 (như nút XA008).
  Linh kiện giả ghép từ nhiều hộp chồng nhau → `mesh.split()` kiểm từng mảnh (lưới chồng không phải khối kín).
- Mạch 34 × 28 chiếm gần nửa khối 6×6 → khối có linh kiện to (servo, motor) phải xếp sau mạch hoặc chồng trên mạch (khối cao hơn);
  kiểm chỗ cho 2 vít trên lưới ống TRƯỚC khi chọn cỡ khối.
- Linh kiện lấy số từ `tools/parts-library/components.yaml` + model chính hãng (`community/cyberbrick-official/models/`, đo bằng lát cắt trimesh);
  không có nguồn → `TODO`, ghi `_src` trong params.

## Khối mới – các bước
1. Chép `build_light_block.py` + `light-block-params.json` → `build_<khoi>.py` + `<khoi>-params.json`; đổi nx/ny/plates/vít.
2. Vẽ phần riêng (giá servo, cột LED...) bằng `m.box/m.cyl`; thêm `Checks.ge/le` cho mọi khoảng hở với trụ vít, vành bo, vách.
3. Thêm linh kiện giả `x_*` vào `asm-<khoi>/` để xem lắp ráp; `print/print-preschool-<khoi>.yaml`; thêm vào `run_all.py`.
4. `python run_all.py` → PASS → ảnh duyệt: `blender -b --python render_block.py -- asm-<khoi> <abs/prefix> <canh_mm> "<mau>"` rồi
   `python make_sheet.py <prefix> level-1-preschool/design/<khoi>-vX.png "<tiêu đề>" "<dòng phụ>" "<c1>|<c2>|<c3>|<c4>"` (`
` = xuống dòng). Đường dẫn ra phải tuyệt đối.
   Linh kiện giả từ STL hãng: cắt bỏ đoạn dây cứng (dây thật mềm) để ảnh không xuyên vách.
   **Mỗi bàn in 1 màu** (slice.py chặn bàn 2 màu – hạn chế AMS): nắp trắng, đĩa vàng, thân màu chức năng → bàn riêng.
5. README dự án (mục bàn in + câu hỏi chờ Tuan) + bảng khe CLAUDE.md cùng commit.

## Cảnh báo cắt lớp quen thuộc
printability báo "CẦN SUPPORT" ở nóc gạch / sàn khối (z 2,2–8,6): đó là **cầu giữa ống + gân**, khoảng hở xa nhất ≤ ~3,4 mm → in được,
báo Tuan "không cần tô support". Chỉ lo khi khoảng hở > ~10 mm.

## TODO đang mở
Gạch thật in **đứng** (chân ống trên bàn) còn gạch thử f650 in **úp** → elephant foot có thể làm chặt hơn: kiểm bằng `p1-bricks-test`.
Mạch RJ45 bản ngang + jack: đo hàng thật. Gờ–rãnh nắp: in thử.
