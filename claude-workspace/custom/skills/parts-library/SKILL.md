---
name: parts-library
description: Luu anh + thong so linh kien vao thu vien linh kien STLab (tools/parts-library - components.yaml + images/) MOI KHI Tuan gui anh linh kien (bo mach, module, motor, nut, jack, pin, mach sac, cam bien...), dan anh do thuoc, hoac bao so do / so moi cua linh kien ("bo nay 29 x 22", "lo cach mep 2,5", "do lai thi 24", "loai nay cong Type-C"). Dung ca khi anh/so chi la phu trong 1 viec khac (vd. dang sua khay hub ma Tuan gui anh L9110S) - luu truoc roi moi lam tiep. Cap nhat khi thong so thay doi, giu lich su.
---

# Thư viện linh kiện: lưu ảnh + thông số (Tuan 2026-12-16)

Tuan: "nhớ lưu hình ảnh linh kiện vào thư viện linh kiện khi tôi cung cấp nhé (update thông số khi có hoặc thay đổi)".

**Vì sao:** ảnh dán vào chat chỉ nằm ở thư mục tạm của phiên. Hết phiên là mất, phiên sau không xem lại được. Ví dụ
2026-12-16: ảnh L9110S Tuan gửi để chỉ vị trí lỗ đã mất, nên vòng sau đặt sai lỗ và phải xin Tuan gửi lại. Số đo cũng
vậy: nếu chỉ nằm trong `hub-params.json` của một dự án thì dự án khác không biết.

Nơi lưu: `tools/parts-library/` – `components.yaml` (danh mục, 1 nguồn) + `images/<id>/` (ảnh).

## Khi nào làm
- Tuan gửi ảnh linh kiện thật (chụp bo, nhãn, đo thước, chân cắm, mặt dưới…), kể cả khi ảnh chỉ để minh họa một câu hỏi.
- Tuan báo số đo hoặc số sửa của linh kiện (kích thước bo, lỗ, cao linh kiện, loại cổng, chân…).
- Làm **ngay khi nhận**, trước việc chính: ảnh mất thì không lấy lại được.

Không áp dụng: ảnh chụp bản in 3D đã in thử (thuộc dự án), ảnh màn hình phần mềm, ảnh người.

## Các bước
1. **Tìm file ảnh.**
   - Tin nhắn có `[Image: source: <đường dẫn>]` → dùng đường dẫn đó.
   - Không có → `python tools/parts-library/add_image.py --latest 5` để xem các ảnh dán gần nhất, chọn đúng ảnh (xem bằng Read nếu cần).
   - Không thấy trong thư mục tạm (hay gặp: ảnh dán chỉ nằm trong lịch sử phiên) → `--src session` (ảnh mới nhất; `session:2` = ảnh trước đó). Script in đường dẫn file tạm → **xem lại bằng Read** cho chắc đúng ảnh rồi mới lưu.
   - Vẫn không thấy → nói thật với Tuan là ảnh không lưu được trên máy, xin chép file vào `tools/parts-library/images/inbox/` hoặc gửi lại. Không đoán nội dung ảnh.
2. **Chọn `id`.** Tìm trong `components.yaml` (grep tên, mã chip). Có rồi thì dùng `id` cũ; chưa có thì đặt mới,
   kebab-case không dấu, theo mã linh kiện (vd. `l9110s-2ch`, `lm2596s-module`, `cn3302-2s-charger`, `esp32-devkitc-v4-typec`).
   Hàng khác loại (khác cổng/khác kích thước) → `id` riêng, không gộp.
3. **Lưu ảnh:** `python tools/parts-library/add_image.py --id <id> --view <top|bottom|side|label|do-thuoc|...> --src <đường dẫn> --note "<Tuan nói gì về ảnh>"`.
   Script chép vào `images/<id>/<yyyymmdd>-<goc>.jpg`, thu về ≤ 1600 px, không ghi đè, in đoạn YAML.
4. **Cập nhật `components.yaml`** (sửa tay, giữ chú thích và kiểu viết sẵn có):
   - Linh kiện mới: thêm mục với `id`, `ten`, `loai`, `thong_so`, `nguon`, `todo`, `anh`.
   - Thêm dòng vào `anh:` (đoạn YAML script in ra).
   - Số đo của Tuan → `thong_so` kèm nguồn: `"29 × 24 (Tuan đo 2026-12-16, ảnh images/l9110s-2ch/20261216-top.jpg)"`.
     Số đọc từ ảnh mà Tuan chưa xác nhận → ghi `(ước từ ảnh – TODO đo)`. Không bịa số.
   - **Số thay đổi** → sửa giá trị và thêm dòng vào `lich_su:` của mục đó: `- "2026-12-16: rộng 23 → 24 (Tuan in thử: ô chật)"`.
     Không xóa lịch sử. Hai nguồn mâu thuẫn → ghi cả hai.
   - Cập nhật `cap_nhat:` ở đầu file.
5. **Báo dự án đang dùng linh kiện đó.** grep `id`/tên linh kiện trong `maker/*/` (params .json, CLAUDE.md bảng khe).
   Số trong dự án khác số thư viện → nói với Tuan dự án nào lệch, đề xuất cập nhật. Không tự sửa CAD dự án khác nếu
   không phải việc đang làm.
6. **Số lắp ghép mới / đổi số (lỗ, cạnh, cổng) → vẽ HÌNH DUYỆT KÍCH THƯỚC trước khi dựng CAD** (Tuan 2026-12-16):
   viết `images/<id>/dim-spec.json` (w, l, tên các cạnh – cục vít / hàng chân / cổng, lỗ đo từ cạnh trái + dưới, khối phụ, ghi chú TODO)
   → `python tools/parts-library/dim_sketch.py images/<id>/dim-spec.json images/<id>/<yyyymmdd>-dim.png`, gửi Tuan **đường dẫn đầy đủ**
   + 1 câu hỏi "đúng chưa / sai chỗ nào". Có tên cạnh + tâm–tâm thì hiểu nhầm trục lộ ra ngay (L9110S từng sửa 4 vòng vì số truyền bằng chữ).
   Tuan xác nhận rồi mới sửa params CAD. Thêm hình vào `anh:` của mục.
7. Commit cùng việc đang làm (ảnh trong `tools/parts-library/images/` được lên git; ảnh trong `maker/` thì không).

## Mẫu mục
```yaml
  - id: l9110s-2ch
    ten: Module L9110S 2 kênh (2 motor DC)
    loai: driver-motor
    thong_so:
      bo_mm: "29 × 24 × 12 (Tuan đo 2026-12-16; shop 29 × 23,5 / 28 × 21)"
      lo_bat: "4 lỗ Ø3 – cặp A cách cạnh dài 2,5 / cạnh ngắn 6; cặp B cách cạnh ngắn 3,5 / cạnh có cục vít motor 9,5 (Tuan 2026-12-16)"
    nguon: [Tuan đo hàng thật]
    todo: [cạnh nào có cục vít motor A/B – xem ảnh]
    anh:
      - {file: images/l9110s-2ch/20261216-top.jpg, goc: top, ngay: 2026-12-16, ghi_chu: "lỗ + cục vít"}
    dung_trong: [maker/stlab-goedu/hub (hub-params.json driver.tray)]
    lich_su:
      - "2026-12-16: rộng 22 → 23 → 24 (in thử hub vòng 1–2: ô chật)"
```
