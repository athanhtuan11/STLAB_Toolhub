# Quy tắc chung STLab (dùng cho MỌI người làm trong repo)

Nguồn: rút từ memory máy Tuan (2026-12-02) để máy khác cũng nhận. Đổi quy tắc → sửa file này (qua PR, Tuan duyệt),
không để memory và file này nói khác. Chi tiết từng dự án vẫn ở `CLAUDE.md` của dự án; phân vai ở
`claude-workspace/docs/COLLABORATION.md`.

## Người làm
- **Tuan** (chủ STLab, Đức Trọng, Lâm Đồng) – làm chính, quyết định thiết kế, duyệt PR khu chung.
- **Chị Tuan** – làm phụ, tài khoản Claude Pro riêng, làm trên nhánh + PR (xem COLLABORATION.md).
- Trả lời **tiếng Việt**, ngắn gọn, thực dụng; code/lệnh/tên biến tiếng Anh. Nhiều lựa chọn → khuyến nghị + đánh đổi.
- Đơn vị **mm**, ghi rõ V, A, W, °C, g. Không chắc → `TODO`, **không bịa** thông số linh kiện.
- Phần cứng: nêu rủi ro an toàn (điện áp, pin Li-ion, nhiệt) TRƯỚC khi hướng dẫn.
- Không xóa/ghi đè file có sẵn khi chưa hỏi; đồ thừa **chuyển** vào `backup/<YYYYMMDD>-<ly-do>/`, không xóa.
- Không đưa mật khẩu/API key/token vào file; dùng biến môi trường.

## Đặt tên, chỗ để
- Tên thư mục/file/script/khóa YAML/URL: tiếng Anh, kebab-case, không dấu. Nội dung tài liệu tiếng Việt.
- `maker/<du-an>/` chỉ dự án (1 dự án 1 thư mục); công cụ dùng chung ở `tools/`; phụ kiện in cho 1 linh kiện ở
  `tools/parts-library/printables/<ten>/`.
- Skill/agent chỉ có 1 nguồn trong `claude-workspace/custom/` hoặc `community/`; nơi khác là symlink theo
  `community/links.tsv`. **Không sửa gì trong `community/`** (chỉ đọc, ghim phiên bản).
- Ảnh/video/âm thanh, `.sc/.step/.blend/.3mf`, PDF trong `maker/` không commit, chỉ để trên máy.

## Dự án mới
- Chỉ dự án **cho trẻ** (mầm non → THPT). Không train/fine-tune model; dùng model có sẵn thì được.
- **Bước 0 "Giao diện"**: dáng sản phẩm + mockup UI, duyệt bằng **ảnh** (contact sheet), rồi mới làm cơ khí/chức năng.
- Tuan gửi **ảnh / số đo linh kiện** → lưu ngay vào `tools/parts-library/` (ảnh `images/<id>/`, số `components.yaml`, đổi số thì thêm `lich_su`) – skill `parts-library` (2026-12-16).
- Cần thông số lắp ghép → fit-library → mẫu cộng đồng đã in/chạy thật (chép nguyên cụm, ghi nguồn + commit) →
  datasheet → mới hỏi Tuan đo.
- "Nghiên cứu xem cần cải thiện gì" = báo cáo tham khảo cộng đồng, **không tự sửa**; Tuan quyết rồi mới làm.
  Gợi ý của Tuan chỉ là ví dụ – tự rà đủ nguồn, liệt kê cả mục không được nhắc.
- README dự án cập nhật **cùng commit** với thay đổi; giữ mục "Câu hỏi chờ Tuan", hỏi lại câu chưa trả lời.

## CAD và in 3D (chi tiết: skill `mechanical-design`, `maker/CLAUDE.md`)
- CAD mặc định **SolidCraft**; vòng sửa xuất `.3mf`, phát hành đủ `.sc + .step + .blend` (`tools/cad-export/export_cad.py`).
- Lỗ/khe lắp ghép = kích thước thật **+ 0,2 mm** (khớp xoay PETG lớn hơn); số đã in chạy thật trong fit-library giữ nguyên.
- Mọi chỗ tách part có **gờ âm dương/chốt/đuôi én**, không mặt ráp trơn. Bắt vít ≥ 2 điểm giữ, tính đường tua vít.
- Gate lắp ráp kiểm **mọi cặp part + linh kiện mua** (va chạm, đường lắp, cái gì giữ).
- Nhựa mặc định **Bambu PETG Basic @BBL A1**, Textured PEI; không hỏi cuộn/màu. Hạn chế AMS → tách part đơn sắc.
- **Không vẽ support** vào model (Tuan tô trong Bambu Studio); báo vùng cần support + lỗ/khe giữ trống; chi tiết nhỏ có brim.
  Ưu tiên sửa model để khỏi cần support.
- Giao file in = **1 file `.3mf` nhiều plate** cho mỗi bộ in, cắt lớp PASS (`tools/print/scripts/slice.py`), kèm giờ + gam.
  Mẫu thử chỉ in đúng chỗ lắp, gộp 1 bàn, cái đã đạt không in lại.
  Bàn in thử đặt tên có **testing**: `print/print-testing-<ten>.yaml` → `plates-testing-<ten>/print-testing-<ten>.3mf` (skill `mechanical-design`).
- Số lắp ghép Tuan đưa → **hình duyệt kích thước** (`tools/parts-library/dim_sketch.py`) Tuan xác nhận rồi mới CAD. Đang sửa theo bàn thử
  → chỉ kiểm nhanh + bàn thử; dựng đủ + cắt lớp bộ chính khi bàn thử đạt. Va chạm = `tools/print/scripts/collide.py` (2026-12-16).
- Kiểm 2 tầng: test nhanh của dự án → `printability.py` → `slice.py`. Việc nặng bọc `tools/print/scripts/memjob.py`.
- Hướng dẫn lắp luôn kèm `ASSEMBLY.pdf`, có lưu ý an toàn cho học sinh.

## Git
- Kiểm đạt → commit + push. Không force-push, không đổi lịch sử, không commit bí mật/file nặng.
- Ai được commit thẳng `main`, khu nào phải qua PR: xem `claude-workspace/docs/COLLABORATION.md`.
