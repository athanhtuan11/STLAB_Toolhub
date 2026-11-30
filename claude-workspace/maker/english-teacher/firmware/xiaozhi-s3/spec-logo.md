# Spec: logo STLab trên màn Cú Bông (phương án B) – firmware 2.5.2.16

Claude viết 2026-11-30, giao `coder`. Tuan duyệt: **phương án B** (logo khi chờ/khởi động/ngủ/mất mạng, đôi mắt khi trò chuyện),
**logo A** (đầu cú + chữ STLAB 5 màu), **giữ chữ STLAB nhỏ dưới đáy màn khi trò chuyện**.
Mockup đã duyệt: `../../design/contact-sheet-b.png` (script `../../design/make_screen_b.py`). Ảnh xem trước đúng tọa độ:
`assets/logo/preview-{boot,idle,talk}.png`.
Gate: `python check_logo.py` (Claude viết, KHÔNG sửa) – chạy SAU `sync.ps1` + `build.ps1`.

## 0. Dữ liệu có sẵn (Claude sinh, KHÔNG sửa tay)
- `boards/stlab-s3/stlab_logo_img.c` + `stlab_logo.h`: 4 ảnh LVGL 9 RGB565A8 nhúng trong app (phân vùng assets không OTA được):
  `stlab_owl_head` (đầu cú **không có mắt**), `stlab_wordmark` (chữ 40 px), `stlab_wordmark_sm` (chữ 13 px), `stlab_tagline`.
- Mọi tọa độ/màu/thời gian logo lấy từ macro `STLAB_LOGO_*` trong `stlab_logo.h`. **Không tự đặt số pixel logo trong code.**
  Đổi logo → Claude chạy `python assets/make_logo_assets.py`.

## 1. Ảnh
- `check_display.py` cấm `lv_image_set_src` trong `owl_eyes_display.*` → thêm hàm vào `owl_pic.{h,cc}`, ví dụ
  `lv_obj_t* OwlLogoCreate(lv_obj_t* parent, const lv_image_dsc_t* dsc, int x, int y)` (góc trên-trái, scale 256).
- Tạo trong `SetupUI` **trước** các đối tượng mắt (mắt vẽ đè lên đầu cú): `logo_head_` (HEAD_X/Y), `logo_word_` (WORD_X/Y),
  `logo_tag_` (TAG_X/Y), `logo_word_sm_` (WORD_SM_X/Y). Mặc định ẩn.
- Thêm vào mỗi `Eye` một elip `ring` (vành kem `STLAB_LOGO_RING_HEX`, bán kính `STLAB_LOGO_RING_R`), nằm dưới `ball`. Chỉ hiện ở các trạng thái logo.

## 2. Trạng thái
Thêm `kLookBoot`. `WantedLook`: `kDeviceStateStarting`, `kDeviceStateActivating` → `kLookBoot`; `Connecting`, `Upgrading` vẫn `kLookThink`.

| Look | Hiện | Mắt |
|---|---|---|
| **Boot** | head + word + tagline | như Idle |
| **Idle (MẶC ĐỊNH)** | head + word | vành kem + mắt xanh `#4FC3F7` **100 %** tại (`EYE_X0`/`EYE_X1`, `EYE_Y`), tỉ lệ `s = STLAB_LOGO_EYE_SCALE` áp cho bóng/con ngươi/điểm sáng (cùng công thức mắt to: `kEyeR*s`, `kPupilR*s`, `kPupilDy*s`, `kGlintDx/Dy/R*s`) |
| **Sleep** | head + word, `image_opa` thở 64 ↔ 102 (25–40 %) chu kỳ 4 s | ẩn bóng/vành; 2 cung nhắm (lv_line, `BuildArcPoints`) tâm mắt logo, rx = `EYE_R`, ry = 0,7 × `EYE_R`, góc 20° → 160°, dày 3, màu `#14203A`; "Z" giữ như cũ |
| **Error** | head + word, `image_recolor` `#7A8699` opa 70 % | bóng `#7A8699`, vành pha xám, con ngươi dời xuống (0, +0,3 × `EYE_R`) |
| Listen / Speak / Think / Praise | **word_sm** ở đáy (ẩn head/word/tag/vành) | mắt to như hiện tại (không đổi số) |
| Wifi | như hiện tại (không logo) | như hiện tại |

- `word_sm` **ẩn** khi: có thẻ chữ/bài học (`mini_` hoặc `mode_ != kModeEyes`), đang mở lớp phủ (âm lượng, chủ đề, xác nhận), Wifi, các look logo.
- Màn có nút (controls): logo cùng vị trí (x 79…242 nằm giữa 2 cột nút) – không đổi bố cục nút. Lớp phủ phải nằm trên logo.

## 3. Chuyển động trong logo
- **Chớp mắt** (Idle/Boot, cùng lịch 2,5–6 s, 150 ms): mí = chữ nhật màu `STLAB_LOGO_HEAD_HEX`, rộng/cao `2*RING_R + 4`, che cả vành + bóng.
- **Liếc**: ngẫu nhiên 3–6 s dời con ngươi + điểm sáng 1 trong (±0,3 × `EYE_R`, 0), (0, −0,3 × `EYE_R`), giữ 1,2 s rồi về giữa.
- **Thức dậy**: từ Idle/Boot sang Listen/Speak/Think: `lv_anim` t 0 → 1 trong `STLAB_LOGO_WAKE_MS`: tâm mắt nội suy từ tâm mắt logo
  về tâm mắt to của look đích, tỉ lệ từ `STLAB_LOGO_EYE_SCALE` về tỉ lệ đích; head/word/vành `opa` 255 → 0 trong `STLAB_LOGO_FADE_MS`;
  xong gọi `ApplyLook(đích)` bình thường. **Ngược lại** khi về Idle: mắt thu nhỏ về chỗ trong đầu cú, logo hiện dần. Sang Praise/Sleep/Error: chuyển thẳng.
- Mọi lệnh LVGL trong `DisplayLockGuard` / task LVGL như hiện có. Hủy anim cũ trước khi chạy anim mới (đổi trạng thái liên tục không được treo/nháy).

## 4. Không đổi
Âm thanh, AEC, nút, cảm ứng (chạm logo lúc chờ = như chạm mắt hiện tại), đèn nền (Boot dùng mức Idle), giao thức, màn bài học/thẻ chữ,
mắt nhỏ dải trên bài học. Không sửa `community/`, không sửa `check_*.py`, `stlab_logo*.{h,c}`, `make_logo_assets.py`.
Không nạp, không chạy `release.ps1`.

## 5. PASS
- `VERSION` = `2.5.2.16`.
- `python check_logo.py` PASS (gồm `check_display`, `check_lesson`, `check_touch`, `check_literacy`, build thật).
- RAM tĩnh tăng < 16 KB (ảnh ở flash, `const`).
