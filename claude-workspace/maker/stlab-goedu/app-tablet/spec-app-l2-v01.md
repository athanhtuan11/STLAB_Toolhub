# Spec – app cấp 2 v0.1 (hub chung, giao thức v4) – Claude 2026-12-14

Tuan: "1 hub cho mọi cấp"; "làm app và bài học của app"; "phần cứng và phần mềm tương ứng – học sinh làm theo bài hướng dẫn".
Người làm: `coder`. Không đổi số liệu kỹ thuật/giao thức; chỗ spec mơ hồ → chọn cách đơn giản nhất, ghi `TODO` + báo lại.

## Nguồn (đọc trước)
- Giao thức: `../protocol/PROTOCOL.md` **mục 12–14 (v4)** – là hợp đồng, không tự đổi. Mục 6–11 (v2/v3) để biết kiểu cũ.
- Bài học: `../level-2-essential/lessons/lessons.json` (9 bài, chương trình mẫu v4) – nguồn duy nhất, app đọc file này lúc build.
- Thiết kế đã duyệt: bố cục **B "Hub ở giữa"** – `../level-2-essential/design/app-design-spec.md` + ảnh `../level-2-essential/design/ui-mockups/app-B-{1..5}-*.png`
  (soạn hình, soạn chữ, thiết bị, bài học, ma trận). Màu, cỡ chạm, ký hiệu cổng ▲★●■ theo mục 2 của design spec.
- App hiện có (cấp 1, giữ nguyên hành vi): `README.md`, `src/*.js`, `build.py`, `tests/*` (**không sửa test cũ**; mọi test cũ phải còn PASS).

## Việc
1. **`../protocol/make_golden_v4.py`** – bản tham chiếu Python của mục 13–14: `validate(doc) -> {"ok":True} | {"ok":False,"err":<mã>}` theo đúng thứ tự kiểm,
   `expand4(doc) -> [[id, op, ms], ...] | None`. Sinh `../protocol/golden-v4.json` ≥ 40 ca: mỗi op hợp lệ + mặc định, từng mã lỗi
   (bad_version, bad_json, bad_op, bad_event, bad_arg, dup_id, bad_port, empty, empty_event, too_many_blocks, too_deep, too_many_events, dup_event),
   biên miền số (speed 10/100/105, secs 0/0,5/0,25/10,5, angle 180/185, img 24/25 ký tự, note 14/15), repeat 0 → expand null, wait_* → expand null.
   Kèm kiểm: mọi `program` trong `lessons.json` validate OK (chạy trong script, lỗi thì thoát ≠ 0).
2. **`src/proto4.js`** – `validate4`, `expand4`, `defaults4` khớp từng ca golden-v4.
3. **`src/lessons.js`** + build.py nhúng `lessons.json` (như ảnh base64) – hàm thuần: `lessonList()`, `lessonDone(lesson, doc)` = chương trình có đủ `required_ops`
   (chỉ báo hoàn thành, **không điểm, không lưu, không so sánh** – Tuan 2026-12-04).
4. **`src/sim4.js`** – mô phỏng hub thuần (không DOM): thông dịch cây v4 theo mục 14 (step, motor/servo/đèn/ma trận/nốt, repeat mãi mãi, wait_touch/wait_btn,
   sự kiện when_* với quy tắc "đang chạy thì bỏ qua", Dừng). Chạy theo đồng hồ giả (`tick(ms)`) để test được; UI dùng requestAnimationFrame.
5. **UI cấp 2 trong cùng app** (một bản build, `ui.js` hoặc tách `ui2.js`):
   - Màn **chọn cấp** khi mở app: Cấp 1 Mẫu giáo (→ màn nhà cũ, y nguyên) · Cấp 2 (→ màn soạn B) · Cấp 3 (thẻ xám "sắp có"). Lưu lựa chọn localStorage; menu giáo viên đổi cấp.
   - **Soạn (B-1)**: thanh trên (Nhà, gạt Hình ↔ Chữ, Bài học, Thiết bị, trạng thái hub + pin, khóa giáo viên nhấn giữ 1 s); dải hub giữa có hình hub +
     ma trận 5×5 sống + 4 cổng (icon khối đang cắm từ `ports`, hoặc chọn tay khi mô phỏng); nền chương trình (chuỗi chính + tối đa 3 chuỗi sự kiện,
     khối lồng trong Lặp); kho khối ngang ở đáy chia 4 nhóm màu; nút Chạy xanh / Dừng đỏ bên phải. Chạm kho = thêm; chạm khối = sửa tham số
     (ô số có −/+ theo miền mục 13, chọn cổng, chọn màu 4–6 chấm, chiều quay, nốt); kéo đổi chỗ như cấp 1; kéo ra ngoài = xóa.
   - **Chữ (B-2)**: cùng chương trình hiển thị thành dòng tiếng Việt ("Motor ▲ quay chiều kim đồng hồ 50 % trong 1 giây"), sửa tham số như chế độ Hình.
   - **Ma trận (B-5)**: lưới 5×5 chạm bật/tắt + 6 hình có sẵn (mặt cười, tim, mũi tên, số 1/2/3) + chọn màu → "Xong".
   - **Thiết bị (B-3)**: 4 thẻ cổng (loại khối, nút thử: motor ↺/↻, servo 0/90/180, đèn đổi màu, chạm sáng khi nhấn) + thẻ hub (pin, thử ma trận/loa).
   - **Bài học (B-4)**: danh sách 9 bài (tiêu đề, phút, sao xám/vàng = `lessonDone`), mở 1 bài: mục tiêu, cần lấy, các bước Lắp → Cắm cổng → Lập trình →
     Kiểm tra → Thử thách, an toàn chung; nút "Tôi đã cắm xong" so `ports` với `lesson.ports` (báo cổng sai bằng chữ + màu); nút giáo viên
     "Mở chương trình mẫu" (chỉ khi mở khóa giáo viên). Ảnh lắp: ô giữ chỗ "Ảnh lắp – TODO".
   - **Mô phỏng khi chưa nối hub**: chạy `sim4` – ma trận trên hình hub sáng, icon cổng động (motor quay, servo nghiêng, đèn màu), WebAudio phát nốt,
     chạm icon khối chạm / nút Chọn trên hình hub = sự kiện. Đã nối hub (`hello.kind=="hub"`, `proto` có 4) → gửi `run` v4 qua WS như `link.js`,
     tô khối theo `step`. Khớp cổng sai → tô đỏ khối, không gửi.
   - Tiếng Việt có dấu đúng; vùng chạm ≥ 48 px ở 1180 × 820 và 1366 × 1024.
6. `README.md` app: thêm mục cấp 2 (màn, cách dùng, hash mở thẳng màn: `#l2`, `#l2-text`, `#l2-device`, `#l2-lessons`, `#l2-lesson-<id>`, `#l2-matrix`, `,demo`).
7. Ảnh duyệt: chụp Chrome headless 6 màn (chọn cấp, soạn hình có chương trình bài 4, soạn chữ, thiết bị, danh sách bài, 1 bài mở) vào `review/l2-*.png`.

## Gate (viết test TRƯỚC, chạy thật, không mã giả)
- `node --test "tests/*.test.mjs"` – mọi test cũ PASS + test mới:
  `tests/proto4.test.mjs` (từng ca golden-v4 khớp validate4/expand4), `tests/lessons.test.mjs` (9 bài: chương trình validate4 OK, `required_ops` có trong
  chương trình, `ports` chỉ dùng A–D + dev hợp lệ, mọi bài có build/connect/program_steps/check không rỗng),
  `tests/sim4.test.mjs` (≥ 12 ca: thứ tự step + thời gian tick theo bảng; motor secs 0 chạy tiếp; wait_touch chờ; when_btn khi rảnh chạy / khi bận bỏ qua;
  Dừng tắt hết; repeat mãi mãi chạy tới Dừng), `tests/ui2.test.mjs` (bản build có màn chọn cấp, 5 màn cấp 2, nhúng 9 bài, không lỗi console khi mở
  từng hash – theo cách `ui.test.mjs` đang kiểm).
- `python ../protocol/make_golden_v4.py` thoát 0; `python build.py` ra `dist/index.html` + `.gz` (ghi cỡ gz).
- Báo lại: số test PASS/tổng, cỡ gz, danh sách TODO, đường dẫn ảnh review. Không commit (phiên chính commit).
