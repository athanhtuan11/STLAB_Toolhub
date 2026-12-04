# Auto-run 2026-12-04 (b) – làm nốt bản mẫu giáo block-coding-car rồi tắt máy

Tuan giao (2026-12-04): "tìm hiểu và dựng cũng như những việc chưa làm xong thì tự làm. làm xong tắt máy (hết token cũng tự tắt)".
Phiên KHÔNG người trông: không hỏi; việc cần Tuan quyết → ghi README "Câu hỏi chờ Tuan" rồi làm việc kế. Mỗi việc xong + kiểm PASS →
commit + push ngay (git add đúng file; KHÔNG add `maker/pump-control/WIFI-SETUP.md`, `community/reports/`). Máy tự tắt sau khi phiên kết thúc.

## Đọc trước
- Skill `stlab-workflow` (giao code: spec + gate → `tools/delegate/delegate.py`; free FAIL 1 vòng/ mã giả → agent `coder`), skill `stlab-brick-block`,
  skill `mechanical-design`. `maker/block-coding-car/CLAUDE.md` (bảng khe), README (mục bàn in + câu hỏi chờ), `protocol/PROTOCOL.md` (v1 + v2 mục 6–9).
- Quyết định Tuan 2026-12-04: bộ não = **ESP32-S3-DevKitC-1** (UNO làm sau), driver **L9110S** (có sẵn), motor nhiều loại (vd motor vàng TT),
  **sẽ làm khối cảm biến** (bài "khi chạm"), sao = chỉ báo hoàn thành, KHÔNG nhân vật dẫn chuyện / biểu tượng tự đánh giá, không tương thích LEGO,
  jack RJ45 trên mạch ra chân bản ngang (Tuan tự hàn jack). Không tự đề nghị mua thêm.
- Bài học: `docs/reports/Bài học LEGO Education cho STLab.md` (khung 35 ph 6 pha, 12 bài) – đã có quyết định Tuan ở đầu file.

## Việc (theo thứ tự)
0. **Khối bộ não** đã sửa số DevKit (commit fd96d35): chạy `solidcraft/preschool/run_all.py --release`, render lại `design/preschool/brain-block-v0.1.png`
   (render_block.py + make_sheet.py, chữ không dùng ký tự ★ – font thiếu), cập nhật README mục khối bộ não (bỏ "kê xốp 3,5" → "tì lên vỏ module, đệm 0,4").
1. **README dọn tham chiếu cũ**: bàn thử núm v1/v2 đã chuyển vào `backup/20261204-block-coding-car-cu/` – sửa đoạn README trỏ tới
   `print/plates-preschool-fit*` (ghi "đã in xong, file ở backup").
2. **Khối cảm biến chạm v0.1 (CAD)**: nút CyberBrick XA008 (components.yaml `cb-xa008-button`, STL/STEP hãng – đo lát cắt như khối servo) trong khối nhỏ nhất
   chứa được mạch RJ45 34 × 28 + nút; mũ nút to cho tay bé (≥ Ø20, hành trình theo nút thật, khe theo skill); 2 vít đáy trên lưới ống. Theo đúng quy trình skill
   (params `_src`, Checks, bàn in tách màu, run_all, ảnh duyệt). Nếu số nút không đủ → TODO + vẫn dựng nháp tham số.
3. **Giao thức v3 – sự kiện cảm biến** (chỉ mở rộng, KHÔNG đổi v1/v2): `dev:"button"` trong `ports`; khối `when_touch` (port) làm khối mở đầu chuỗi thứ 2
   ("khi chạm cổng X thì chạy …"), thông điệp `event` bộ não → app; quy tắc hợp lệ + mã lỗi; viết `protocol/make_golden_v3.py` + `golden-v3.json` (bản tham chiếu
   Python, giữ v2 nguyên). Ghi rõ là đề xuất, `TODO` khi có phần cứng.
4. **App máy tính bảng v0.3** (spec + gate trước, giao delegate → coder nếu free hỏng): (a) chặn khung Lặp rỗng khi bấm Chạy (nghiên cứu: lỗi hay gặp nhất của trẻ),
   (b) khối "khi chạm" theo v3 + mô hình mẫu có nút (thêm thẻ m1 nếu hợp lý, giữ 4 thẻ cũ), (c) m5 thẻ giấy: trang in A4 các khối (SVG) cho cả nhóm xếp trước,
   (d) kéo để đổi chỗ khối trong dải (tùy chọn). Gate cũ phải còn PASS; thêm test mới; ảnh review 4–5 màn tự xem.
5. **Firmware bộ não v0.1 (ESP-IDF, ESP32-S3)** – giao `coder` (firmware): `firmware/brain/`, mẫu theo `firmware/car/` (Wi-Fi STA/AP, mDNS, HTTP phục vụ
   `app-tablet/dist` nhúng gzip, WebSocket theo PROTOCOL mục 9 v2 (+ v3 nếu xong), thông dịch chương trình bằng hàm C dùng chung bảng thời gian v2, test host
   bằng golden-v2 như firmware xe, đọc ID cổng bằng ADC (TODO điện trở), servo LEDC 50 Hz, L9110S PWM (giới hạn duty – TODO điện áp motor), WS2812 RMT,
   nút Dừng, OTA). Chân GPIO: chọn theo datasheet DevKitC-1 (tránh strapping/PSRAM/USB như xe) và ghi `hardware/brain-wiring.yaml`. Gate: test host PASS +
   `build.ps1` build thật. Không nạp mạch (chưa có phần cứng).
6. **Khối motor vàng (TT) v0.1**: tra số motor vàng giảm tốc TT phổ biến (thân ~70 × 22,5 × 18,8, trục double-D – nguồn cộng đồng/datasheet, ghi `_src`;
   thêm vào `tools/parts-library/components.yaml` nếu đủ nguồn) → khối motor TT theo quy trình skill (bánh in dùng mayơ double-D theo số trục).
7. **Giáo án 12 bài** theo báo cáo (bỏ nhân vật/biểu tượng tự đánh giá; đánh giá = cô quan sát; sao chỉ báo hoàn thành): `lessons/preschool/bai-01..12.md`
   tiếng Việt (mục tiêu + mã MT, chuẩn bị, 6 pha + phút, câu hỏi gợi mở, tiêu chí quan sát, an toàn). Giao `doc-writer` từ gạch đầu dòng; Claude duyệt số/an toàn.

## Không làm
- Không sửa số đã in thật (núm 5,10, ống 6,50, tự ren 2,4), không đổi v1/v2 giao thức, không đụng dự án khác, không sửa `community/`, không force-push,
  không nạp firmware/điều khiển thiết bị thật, không đề nghị mua đồ.

## Kết thúc
Ghi "Kết quả" cuối file này (việc xong / dở / TODO / câu hỏi cho Tuan), commit + push, thêm 1 dòng memory
`C:\Users\hoang\.claude\projects\d--04-Stlab-04-STLAB-Toolhub\memory\block-coding-car-du-an.md`. Máy tự tắt (run-plan.ps1 -Shutdown, 5 phút, hủy `shutdown /a`).

## Kết quả
Phiên tự chạy 2026-12-04 chiều (Claude Opus).
- **0. Bộ não** XONG: `run_all.py --release` 5 khối PASS; ảnh `design/preschool/brain-block-v0.1.png` render lại; README/bảng khe: "tì lên vỏ module, đệm 0,4".
- **1. README** XONG: bàn thử núm v1/v2 → "đã in xong, file ở backup/20261204-block-coding-car-cu/".
- **2. Khối cảm biến chạm v0.1** XONG (chờ in): 6×8 × 8 tấm, XA008 bắt 2 vít M2.5 vào trụ, mũ Ø20 có gờ chặn Ø23; gate 35/35; 2 bàn 63 ph 27,3 g; ảnh `touch-block-v0.1.png`. Commit 300b6b3.
- **3. Giao thức v3** XONG (đề xuất): PROTOCOL mục 10–11, `make_golden_v3.py` → 22 ca; v1/v2 `--check` OK. Commit 75b20cb.
- **4. App v0.3** XONG: spec + gate `tests/v03.test.mjs` (Claude viết trước) → opencode (vòng 1 FAIL, vòng 2 treo → dừng) → mã đạt gate; `coder` sửa 3 lỗi giao diện thấy trên ảnh
  (kho khối dog2 khuất, thẻ Lặp đè thẻ Bắt đầu, hàng khối tràn thẻ m1). Gate 82/82. Chưa thử trên iPad (CSS `:has()`).
- **5. Firmware bộ não v0.1** XONG (chưa nạp): `firmware/brain/`, pytest 87/87 + build thật 1,0 MB; xe cũ 45/45. Commit 4e6e286. Chân: `hardware/brain-wiring.yaml`.
- **6. Khối motor TT** DỞ: không có nguồn số (repo không có STL/datasheet; web/ask-gpt bị chặn quyền) → không dựng bằng số đoán; câu hỏi đo ở README.
- **7. Giáo án** XONG: `lessons/preschool/` 12 bài + 3b "Khi chạm" + README (doc-writer tự viết vì ask-gemini bị chặn). TODO mã MT bài 1, 2, 3b, 6, 7, 8, 11, 12.
- Câu hỏi cho Tuan (README "Câu hỏi chờ Tuan"): chân motor RJ45 7/8 + điện trở ID; khối chạm 6×8 hay 6×6 cao 12 tấm; số đo/STL motor TT.
- Chờ in: khối chạm (`print/plates-preschool-touch/`), cùng các bàn chờ in cũ (gạch, đèn, servo, motor, bộ não).
