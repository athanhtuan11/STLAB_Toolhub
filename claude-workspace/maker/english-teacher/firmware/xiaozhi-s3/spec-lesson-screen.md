# Spec 2.5.2.15: màn BÀI HỌC ĐỌC bố cục cố định + câu tô sáng (karaoke) – Claude viết 2026-11-29

Tuan duyệt hướng (2026-11-29): bố cục cố định cả buổi, **ẩn cột âm lượng khi đang đọc, chỉ giữ 1 nút loa nhỏ** (chạm → lớp âm lượng).
Mockup: `../../design/make_screen_lesson.py` + `design/contact-sheet-lesson.png` (tọa độ/màu/cỡ chữ lấy từ hằng trong script, K = 1).
Nghiên cứu: `../../reports/Màn cảm ứng cho bé học đọc.md` (câu đứng yên, chỉ đổi màu từ đang đọc, tô sáng sớm ~300 ms, chỉ tiếng Anh).

## 0. Giao thức (thêm, không đổi cái cũ)
| Tool bo | Tham số | Ý nghĩa |
|---|---|---|
| `self.screen.show_sentence` | `text` (≤ 6 từ, chỉ `a-z A-Z ' - , . ! ?` và cách), `word` (từ đích, có thể rỗng) | Đặt câu ở dải dưới (mọi từ màu "chưa đọc"); `word` ≠ rỗng và khác thẻ hiện tại → thay thẻ từ tại chỗ |
| `self.screen.sentence_mark` | `index` (int, −1 = đọc xong: mọi từ màu "đã đọc") | Từ `index` = "đang đọc", từ < index = "đã đọc" |

Cả 2 trả `true` ngay. Câu > 6 từ hoặc sai ký tự → bo bỏ câu, dải dưới để khung trống (thẻ giữ).

## 1. BO (firmware)
- L1. Bố cục bài học theo mockup: mắt nhỏ dải trên, **nút loa nhỏ góc trên trái** (trong dải mắt), thẻ từ + dải câu rộng toàn màn.
  Khi đang ở thẻ/câu: **không vẽ cột âm lượng**. Chạm nút loa → lớp âm lượng +/- (nút to theo mockup) **3 s** không chạm thì ẩn;
  chạm +/- dùng lại logic âm lượng hiện có (bước `STLAB_VOL_STEP`, trần `STLAB_MAX_VOLUME`, `SendControl("volume")`).
- L2. Chữ câu Andika: cỡ theo số từ như mockup (tối thiểu 34 px). Cần cỡ mới thì sinh thêm phông bằng `lv_font_conv@1.5.2` như
  `andika_bold_52.c` (cùng bộ ký tự + `, . ! ?` + chữ hoa A–Z), ghi lệnh sinh vào đầu file.
- L3. Màu 3 trạng thái từ theo mockup (đã đọc / đang đọc + gạch chân / chưa đọc). Đổi trạng thái **chỉ đổi màu chữ**, không vẽ
  lại bố cục, không nháy, không di chuyển.
- L4. Câu và thẻ giữ suốt phiên (như 2.5.2.14). Idle/ngủ/Wi-Fi → về mắt như cũ. Màn mắt (không bài học) giữ nút cũ đã duyệt.
- L5. Chạm vào từ trong câu → notification `stlab_touch` `screen:"word"` với từ đó (chỉ khi từ thuộc a-z sau chuẩn hóa).
- L6. `VERSION` 2.5.2.15. Không đổi âm thanh/AEC/nút nói/OTA.

## 2. MÁY CHỦ (`server/live`)
- M1. `screen.py` hàm thuần `english_clauses(text)`: tách lời cô theo `. ! ? : ; ,` và xuống dòng; mệnh đề là tiếng Anh khi **không có
  ký tự có dấu tiếng Việt** và **không chứa từ Việt không dấu thường gặp** (danh sách trong code: con, co, nha, nhe, oi, ba, minh, ban,
  nao, gioi, qua, roi, noi, theo, lai, nhi…; **không** đưa từ trùng tiếng Anh như a, me, hay, do, to), 1–6 từ. Trả list (text, start, end).
  `pick_sentence(text, lesson_words)` → mệnh đề tiếng Anh đầu tiên chứa từ của buổi (ưu tiên), không có thì None.
- M2. Đồng bộ: bridge ghi **vị trí âm thanh** (số mẫu PCM đã đẩy cho lượt hiện tại) lúc mỗi đoạn `output_transcription` tới. Khi có
  câu: `show_sentence` ngay (task nền); với từng từ i, giờ phát ước tính = giờ bắt đầu phát lượt + vị trí âm thanh của từ / tần số mẫu
  ra (+ độ trễ bộ đệm bo, hằng `SENTENCE_PLAY_DELAY_MS`, mặc định = PRE_BUFFER khung × 60 ms) − `SENTENCE_LEAD_MS` = 300;
  hẹn `sentence_mark(i)`. Hết lượt / bị ngắt (`interrupted`, BargeGate) → hủy các hẹn còn lại, gửi `sentence_mark(-1)`.
  Vị trí của từ trong đoạn transcription: nội suy tuyến tính theo ký tự giữa 2 mốc đoạn liền kề (ghi rõ là ước tính).
- M3. Cô nói tiếng Việt → không gửi gì (màn giữ câu/thẻ cũ). Câu > 6 từ → chỉ `show_word` như cũ.
- M4. Lỗi tool → như `screen_call` hiện tại (3 timeout mới tắt). Mọi lỗi im lặng, buổi học chạy như cũ.

## Gate
- `firmware/xiaozhi-s3/check_lesson.py` (Claude viết) + `check_touch.py check_s3.py check_display.py check_literacy.py` PASS, build thật.
- `server/test_lesson_sentence.py` (executor viết, kiểm M1–M3 bằng mock: tách câu Việt/Anh trên ≥ 12 câu thật từ log, lịch mark tăng
  dần, hủy khi ngắt) + `test_screen_touchfix.py test_screen_controls.py test_screen_literacy.py test_full_duplex.py` PASS.
