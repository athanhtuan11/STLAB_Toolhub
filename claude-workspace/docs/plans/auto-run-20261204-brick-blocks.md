# Auto-run 2026-12-04 – dựng tiếp khối hệ gạch STLab (block-coding-car bản mẫu giáo)

Tuan giao (2026-12-04): "thiết kế tiếp các khối tiếp theo cho tới khi hết token thì tắt máy". Phiên KHÔNG người trông:
không hỏi, tự quyết theo kế hoạch + skill; việc cần Tuan quyết → ghi vào README mục "Câu hỏi chờ Tuan" rồi bỏ qua, làm việc kế.

## Đọc trước (bắt buộc)
1. Skill `stlab-brick-block` (`custom/skills/stlab-brick-block/SKILL.md`) – quy trình, quy tắc vít/lưới ống, render, tách bàn theo màu.
2. Skill `mechanical-design` (khe, tách part, bắt vít, support).
3. `maker/block-coding-car/CLAUDE.md` (bảng khe bản mẫu giáo), `design/preschool/form-spec.md` (mục 1, 2, 3.0), README mục bàn in + câu hỏi chờ.
4. Mẫu: `solidcraft/preschool/build_servo_block.py` + `servo-block-params.json` (linh kiện từ STL hãng, đo bằng lát cắt trimesh).

## Việc (làm lần lượt; mỗi khối xong + PASS → commit + push ngay rồi mới sang khối sau)
1. **Khối motor (xe chạy)** – motor CyberBrick (tra `tools/parts-library/components.yaml` mục motor/hộp số CyberBrick, STL/STEP ở
   `community/cyberbrick-official/models/`, đo lát cắt: thân, trục ra, lỗ bắt). Trục ra ló ngang qua vách bên, gắn **bánh/đĩa có núm**
   (lỗ trục theo hình trục hãng; nếu là double-D: số MEC-1 trong skill mechanical-design). Cỡ khối: chọn nhỏ nhất mà 2 vít đáy nằm trên lưới ống
   + mạch RJ45 34 × 28 + motor không va (thêm Checks cho mọi khoảng hở). Có thể ghi phương án 2 bánh (1 khối = 1 motor).
2. **Gạch thêm cho bộ học sinh** – thêm vào `bricks-params.json`: gạch 2×8, tấm 2×6, tấm 6×6, **tấm đế 16×16** (1 tấm, nếu bàn in đủ; tấm đế
   in riêng bàn). Chạy `build_bricks.py`, tách bàn hợp lý (tấm đế bàn riêng).
3. **Bộ não – CHỈ ĐỀ XUẤT, không dựng CAD:** viết `design/preschool/brain-options.md` (2–3 phương án: XA003 + XA004 vs bo ESP32 dạng UNO;
   4 cổng RJ45 = 4 mạch 34 × 28 hay 1 bo tự làm; cỡ khối theo lưới; pin PC003 + công tắc XA007 + buck 5 V; an toàn Li-ion) + đánh đổi +
   khuyến nghị; thêm câu hỏi vào README "Câu hỏi chờ Tuan".
4. Nếu còn token: khối khác có linh kiện đủ số trong components.yaml (vd khối loa/còi, khối nút bấm) – theo cùng quy trình.

## Mỗi khối phải có
`<khoi>-params.json` (số riêng, `_src` cho mọi số; không có nguồn → `TODO`) + `build_<khoi>.py` (brick_lib) + Checks đầy đủ →
`print/print-preschool-<khoi>.yaml` (mỗi bàn 1 màu) → thêm vào `run_all.py` → `python run_all.py --release` PASS (cảnh báo "cần support"
ở sàn/nóc z 2,2–8,6 là cầu giữa ống: ghi "không cần tô support"; cảnh báo khác phải sửa model) → ảnh `design/preschool/<khoi>-v0.1.png`
(render_block.py + make_sheet.py, tự xem ảnh, sửa nếu linh kiện xuyên vách/sai) → README (mục bàn in CHỜ IN + lịch sử + câu hỏi chờ) +
bảng khe CLAUDE.md dự án → commit + push (`git add` đúng file, KHÔNG add `maker/pump-control/WIFI-SETUP.md`, `community/reports/`,
`docs/lego-edu-coding-blocks-research.md` – không phải việc này).

## Không làm
- Không sửa số đã in thật trong `brick-system.json` (núm 5,10, ống 6,50, tự ren 2,4), không sửa khối đèn/servo/gạch đã có trừ khi gate báo lỗi.
- Không sửa `community/`, không đụng dự án khác, không mua/đề nghị mua, không force-push.
- Không chạy lệnh nặng không bọc `tools/print/scripts/memjob.py` (cắt lớp đã bọc trong run_all.py).

## Kết thúc
Ghi tóm tắt (khối nào xong, bàn in, thời gian/gam, TODO, câu hỏi) vào cuối file này mục "Kết quả", commit + push, thêm 1 dòng vào
memory `C:\Users\hoang\.claude\projects\d--04-Stlab-04-STLAB-Toolhub\memory\block-coding-car-du-an.md`. Máy tự tắt sau khi phiên kết thúc
(run-plan.ps1 -Shutdown, còn 5 phút, hủy: `shutdown /a`).

## Kết quả
(phiên tự chạy 2026-12-04, commit `0f77cce` + `35a41d6`)
1. **Khối motor v0.1 – XONG, chờ in.** Dùng **motor 030 + hộp số 1 trục** (bộ ZK003 có 4/bộ; không có N20). Hộp số dài 78,9 → khối
   **12×7 núm × 9 tấm (96 × 56 × 28,8)**: mạch RJ45 trước (gờ kê nâng 6,2 qua `rj45_pocket(under=)`), hộp số thả từ trên, trục double-D ra mặt sau
   qua khe vách mở lên, mayơ in Ø27 + lốp LA027 (lỗ double-D MEC-1 Ø5,53/3,80). Gate 32/32 (gồm kiểm điểm mẫu hộp số không xuyên thân/nắp).
   Bàn `print/plates-preschool-motor/print-preschool-motor.3mf`: thân 58 ph 29,7 g · nắp 39 ph 16,8 g · mayơ 21 ph 5,3 g. Ảnh `design/preschool/motor-block-v0.1.png`.
   TODO: lốp chỉ thấp hơn đáy khối 2,4 mm (khối motor phải là lớp dưới cùng); hướng cắm SH sau motor; mayơ giữ lốp – in thử.
2. **Gạch thêm – XONG, chờ in.** p2: gạch 2×8, tấm 2×6, 6×6 (37 ph, 12,3 g); p3: tấm đế 16×16 (105 ph, 44,8 g) – làm **phẳng dày 2,0 + núm, không ống**
   vì gạch 16×16 đủ ống làm SolidCraft treo > 20 ph, 4,7 GB RAM (đã dừng). Cảnh báo "cần support" chỉ ở nóc/sàn z 2,2–8,6 → không cần tô.
3. **Bộ não – ĐỀ XUẤT** `design/preschool/brain-options.md`: khuyến nghị A (XA003 + XA004, 2 cổng RJ45 trước + sau, khối 6×8 × ~14 tấm, pin ở khối riêng).
4. **Không làm thêm khối:** nút XA008 có STL, nhưng XA004 không có cổng nút vào (K1–K4 chỉ ở shield phát XA005) → chờ Tuan chọn bộ não rồi mới làm khối nút.
- Câu hỏi đã ghi README "Câu hỏi chờ Tuan": cao gầm lốp, cỡ khối motor (phương án đuôi motor ló ra, 8×7), chọn bộ não + số cổng + pin, hướng cắm SH.
- Sự cố trong phiên: lỡ ghi README bằng PowerShell `Set-Content` làm hỏng mã hóa → đã khôi phục từ HEAD và sửa lại trước khi commit (bản commit sạch).
