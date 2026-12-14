# Bài học cấp 2 (6–10 tuổi) – STLab GoEdu

_Sinh tự động từ `lessons.json` bằng `make_lessons_md.py` – không sửa tay. App (Cấp 2 → Bài học) dùng cùng nội dung._

## An toàn chung (đọc cho cả lớp trước mỗi buổi)
- Hub có pin Li-ion bên trong: không mở hub, không làm rơi mạnh, sạc khi có cô ở cạnh.
- Chỉ cắm cáp vào cổng của hub và khối STLab – không cắm vào ổ mạng trên tường hay máy tính.
- Chốt và trục nhỏ: không cho vào miệng; cất vào hộp sau giờ học.
- Motor đang quay: không giữ chặt bánh, không để tóc/dây áo gần bánh răng.

## Bài 1. Xin chào Hub! (40 phút)

**Mục tiêu:** Bật hub, nối máy tính bảng và cho hub cười, hát một nốt nhạc.

**Học được:** chương trình là các khối xếp theo thứ tự; ma trận đèn 5×5; nốt nhạc

**Cần lấy:**
- Hub STLab × 1 (bộ hub)

**Lắp:**
1. Đặt hub trên bàn, ma trận đèn hướng về em.
2. Nhấn nút nguồn ở hông phải: đèn nút sáng là hub đã bật.

**Cắm cáp và nối app:**
1. Mở app STLab trên máy tính bảng → chọn Cấp 2.
2. Chờ chấm xanh 'Đã nối' ở thanh trên (cô giúp chọn hub nếu lớp có nhiều hub).

**Lập trình:**
1. Kéo khối Ma trận, chạm để vẽ mặt cười.
2. Kéo khối Nốt nhạc, chọn Đô.
3. Thêm khối Chờ 1 giây rồi khối Ma trận tắt.
4. Nhấn nút Chạy xanh.

**Kiểm tra:**
1. Hub hiện mặt cười rồi tắt.
2. Em nghe được 1 nốt nhạc.

**Chương trình mẫu (cho cô):**
- Ma trận màu vàng: `·■·■· / ·■·■· / ····· / ■···■ / ·■■■·`
- Nốt Đô trong 0,5 giây
- Chờ 1 giây
- Tắt ma trận

**Thử thách:** Vẽ thêm trái tim và cho hub hát 3 nốt Đô – Mi – Sol.

> Ghi chú cho cô: Bài làm quen: chưa cắm khối nào. Nếu không nối được: kiểm Wi-Fi máy tính bảng đang ở mạng của hub.

## Bài 2. Nút Chọn thần kỳ (40 phút)

**Mục tiêu:** Khi nhấn nút Chọn trên hub thì hub hiện trái tim và kêu 'bíp'.

**Học được:** sự kiện: 'khi … thì …'; chương trình chờ người nhấn

**Cần lấy:**
- Hub STLab × 1 (bộ hub)

**Lắp:**
1. Dùng lại hub của bài 1.

**Cắm cáp và nối app:**
1. Nối app như bài 1.

**Lập trình:**
1. Kéo khối cam 'Khi nhấn nút Chọn'.
2. Bên trong: khối Ma trận trái tim + khối Nốt nhạc.
3. Nhấn Chạy, rồi nhấn nút Chọn (bên trái) trên hub.

**Kiểm tra:**
1. Nhấn nút Chọn: trái tim hiện 1 giây rồi tắt.
2. Nhấn lại: lặp lại.

**Chương trình mẫu (cho cô):**
- Khi nhấn nút Chọn
  - Ma trận màu đỏ: `·■·■· / ■■■■■ / ■■■■■ / ·■■■· / ··■··`
  - Nốt Đô cao trong 0,25 giây
  - Chờ 1 giây
  - Tắt ma trận

**Thử thách:** Mỗi lần nhấn, hiện mũi tên thay cho trái tim và kêu nốt Sol.

> Ghi chú cho cô: Nút Chạy (phải) để bắt đầu/dừng; nút Chọn (trái) để bé lập trình. Nhấn Chạy lần nữa = Dừng.

## Bài 3. Đèn giao thông (45 phút)

**Mục tiêu:** Làm cột đèn giao thông đổi màu đỏ – xanh – vàng mãi mãi.

**Học được:** lặp mãi mãi; thời gian chờ; cổng ▲

**Cần lấy:**
- Khối đèn × 1 (bộ khối)
- Cáp RJ45 STLab × 1 (bộ cáp)
- Gạch 2×4 × 4 (bàn gạch)

**Cắm cổng:** ▲ A ← khối đèn

**Lắp:**
1. Chồng 4 gạch 2×4 làm cột.
2. Gắn khối đèn lên đỉnh cột (ấn cho núm khớp).
3. Đặt cột cạnh hub.

**Cắm cáp và nối app:**
1. Cắm cáp: khối đèn → cổng ▲ (A) của hub. Nghe 'tách' là đã vào.
2. Trên app, cổng ▲ hiện hình bóng đèn.

**Lập trình:**
1. Kéo khối Lặp, chọn 'mãi mãi'.
2. Bên trong: Đèn ▲ đỏ, Chờ 3 giây, Đèn ▲ xanh lá, Chờ 3 giây, Đèn ▲ vàng, Chờ 1 giây.
3. Nhấn Chạy. Muốn dừng: nhấn nút Dừng đỏ.

**Kiểm tra:**
1. Đèn đổi đúng thứ tự đỏ → xanh → vàng.
2. Đèn đổi màu mãi cho tới khi nhấn Dừng.

**Chương trình mẫu (cho cô):**
- Lặp mãi mãi
  - Đèn ▲ A màu đỏ
  - Chờ 3 giây
  - Đèn ▲ A màu xanh lá
  - Chờ 3 giây
  - Đèn ▲ A màu vàng
  - Chờ 1 giây

**Thử thách:** Cho ma trận hiện hình người đi bộ khi đèn đỏ.

> Ghi chú cho cô: Cắm/rút cáp được khi hub đang bật. Cáp phải là cáp STLab (bấm thẳng T568B).

## Bài 4. Thanh chắn đường tàu (50 phút)

**Mục tiêu:** Chạm vào nút thì thanh chắn mở lên, 3 giây sau tự hạ xuống.

**Học được:** servo quay tới góc; chờ cảm biến chạm; cơ cấu tay đòn

**Cần lấy:**
- Khối servo × 1 (bộ khối)
- Khối chạm × 1 (bộ khối)
- Thanh lỗ 1×9 × 1 (bàn Technic)
- Gạch lỗ hông 1×4 × 1 (bàn Technic)
- Chốt bấm × 2 (bàn Technic)
- Cáp RJ45 STLab × 2 (bộ cáp)

**Cắm cổng:** ★ B ← khối servo · ● C ← khối chạm

**Lắp:**
1. Ấn gạch lỗ hông 1×4 lên đĩa xoay của khối servo.
2. Bấm 2 chốt vào 2 lỗ đầu của gạch lỗ hông.
3. Gắn thanh 1×9 vào 2 chốt: đó là thanh chắn.
4. Đặt khối chạm phía trước – đó là nút của người gác.

**Cắm cáp và nối app:**
1. Khối servo → cổng ★ (B).
2. Khối chạm → cổng ● (C).

**Lập trình:**
1. Khối Servo ★ góc 0 (hạ chắn).
2. Lặp mãi mãi: Chờ chạm ●, Servo ★ 90 (mở), Nốt nhạc, Chờ 3 giây, Servo ★ 0 (hạ).

**Kiểm tra:**
1. Chưa chạm: thanh chắn nằm ngang.
2. Chạm: thanh mở lên, có tiếng kêu, 3 giây sau hạ.

**Chương trình mẫu (cho cô):**
- Servo ★ B quay tới 0°
- Lặp mãi mãi
  - Chờ tới khi chạm khối chạm ● C
  - Servo ★ B quay tới 90°
  - Nốt Sol trong 0,5 giây
  - Chờ 3 giây
  - Servo ★ B quay tới 0°

**Thử thách:** Khi thanh đang hạ, cho đèn ▲ nháy đỏ (cắm thêm khối đèn).

> Ghi chú cho cô: Servo PG001 có ly hợp: bị kẹt thì trượt, không gãy. Không bẻ thanh chắn bằng tay khi đang chạy.

## Bài 5. Quạt mini 3 tốc độ (45 phút)

**Mục tiêu:** Làm quạt tự chuyển 3 số: chậm → vừa → nhanh, ma trận hiện số đang chạy.

**Học được:** tốc độ motor (%); chương trình chạy theo thứ tự; an toàn với vật quay

**Cần lấy:**
- Khối motor cấp 2 (lỗ chữ thập 2 bên hông) × 1 (bộ khối)
- Trục chữ thập 3 × 1 (bàn Technic)
- Bánh răng 36 (làm mayơ) × 1 (bàn Technic)
- Thanh lỗ 1×7 × 1 (bàn Technic)
- Chốt bấm × 2 (bàn Technic)
- Cáp RJ45 STLab × 1 (bộ cáp)

**Cắm cổng:** ▲ A ← khối motor

**Lắp:**
1. Cắm trục 3 vào lỗ chữ thập ở hông khối motor (ấn tới khi chạm đáy).
2. Bánh răng 36 vào trục: đó là mayơ quạt.
3. Đặt thanh 1×7 lên mặt bánh: lỗ giữa thanh trùng trục, 2 lỗ cạnh lỗ giữa trùng 2 lỗ trên bánh → cắm 2 chốt: đó là cánh quạt.
4. Đặt khối motor trên bàn (cánh hướng ra ngoài mép bàn hoặc kê khối lên 2 gạch 2×4) cho cánh không chạm gì.

**Cắm cáp và nối app:**
1. Khối motor → cổng ▲ (A).

**Lập trình:**
1. Ma trận vẽ số 1, Motor ▲ tốc độ 30 trong 3 giây.
2. Ma trận số 2, Motor ▲ tốc độ 60 trong 3 giây.
3. Ma trận số 3, Motor ▲ tốc độ 100 trong 3 giây.
4. Tắt ma trận. Nhấn Chạy.

**Kiểm tra:**
1. Quạt quay chậm → vừa → nhanh, ma trận hiện 1 → 2 → 3.
2. Hết 9 giây quạt dừng.

**Chương trình mẫu (cho cô):**
- Ma trận màu xanh dương: `··■·· / ·■■·· / ··■·· / ··■·· / ·■■■·`
- Motor ▲ A quay xuôi 30 % trong 3 giây
- Ma trận màu xanh dương: `·■■■· / ···■· / ·■■■· / ·■··· / ·■■■·`
- Motor ▲ A quay xuôi 60 % trong 3 giây
- Ma trận màu xanh dương: `·■■■· / ···■· / ·■■■· / ···■· / ·■■■·`
- Motor ▲ A quay xuôi 100 % trong 3 giây
- Tắt ma trận

**Thử thách:** Làm quạt bấm nút Chọn mới đổi số (dùng khối Khi nhấn Chọn). Đổi chiều quay ở số 3 – gió thổi về đâu?

> Ghi chú cho cô: Cánh quạt là thanh nhựa: đeo kính hoặc đứng cách 30 cm khi chạy số 3. Khối motor cấp 2 có đầu nối chữ thập lắp sẵn ở 2 đầu trục (cô lắp khi ráp khối) – học sinh chỉ cắm trục. Thanh 1×7 dài 56 mm quay ở đường kính 56 → kê khối cao ≥ 30 mm.

## Bài 6. Bánh răng: nhanh hay khỏe? (50 phút)

**Mục tiêu:** Lắp 2 bánh răng 12 và 36 răng, đếm: quay bánh lớn 1 vòng thì bánh nhỏ quay mấy vòng?

**Học được:** tỉ số truyền 36 : 12 = 3; tăng tốc / giảm tốc; chiều quay đảo ngược

**Cần lấy:**
- Thanh lỗ 1×5 × 2 (bàn Technic)
- Trục chữ thập 5 × 2 (bàn Technic)
- Bánh răng 12 × 1 (bàn Technic)
- Bánh răng 36 × 1 (bàn Technic)
- Bạc chặn × 4 (bàn Technic)
- Chốt bấm × 2 (bàn Technic)
- Khối motor cấp 2 × 1 (bộ khối (phần 2))

**Cắm cổng:** ▲ A ← khối motor

**Lắp:**
1. Ghép 2 thanh 1×5 song song bằng 2 chốt ở 2 đầu (khung).
2. Luồn trục 1 qua lỗ số 1, trục 2 qua lỗ số 4 (cách 3 lỗ).
3. Bánh 36 trên trục 1, bánh 12 trên trục 2 – 2 bánh ăn khớp.
4. Bạc chặn 2 đầu mỗi trục cho trục khỏi tuột.
5. Dán 1 mẩu băng dính lên mỗi bánh làm dấu.

**Cắm cáp và nối app:**
1. Phần 1 quay tay: chưa cần cáp.
2. Phần 2: thay tay bằng khối motor ở trục bánh 36, cắm cổng ▲ (A).

**Lập trình:**
1. Phần 2: Motor ▲ tốc độ 20 trong 3 giây – đếm số vòng bánh nhỏ.
2. Đổi motor sang trục bánh 12, chạy lại – bánh lớn quay thế nào?

**Kiểm tra:**
1. Bánh lớn 1 vòng → bánh nhỏ 3 vòng.
2. 2 bánh quay ngược chiều nhau.

**Chương trình mẫu (cho cô):**
- Nốt Đô trong 0,25 giây
- Motor ▲ A quay xuôi 20 % trong 3 giây
- Nốt Đô cao trong 0,25 giây

**Thử thách:** Thêm bánh 20 răng ở giữa (cách 2 lỗ với bánh 12) – chiều quay của bánh cuối đổi thế nào?

> Ghi chú cho cô: Bánh răng module 1: 12 + 36 cách 3 lỗ (24 mm), 12 + 20 cách 2 lỗ (16 mm). Không để ngón tay vào chỗ 2 bánh ăn khớp khi motor chạy. Phần 2: TODO mô hình gá khung bánh răng lên khối motor (khối chưa có lỗ Technic ở hông) – tạm thời cô giữ khung bằng tay/kê gạch.

## Bài 7. Xe hai bánh vẽ hình vuông (50 phút)

**Mục tiêu:** Ghép 2 khối motor + hub thành xe 2 bánh rồi lập trình xe đi 1 hình vuông.

**Học được:** xe vi sai: 2 bánh quay khác chiều thì xe quay; lặp 4 lần; ước lượng thời gian rẽ

**Cần lấy:**
- Khối motor cấp 2 × 2 (bộ khối)
- Bánh xe Ø50 lỗ chữ thập × 2 (bàn khối motor)
- Trục chữ thập 3 × 2 (bàn Technic)
- Bạc chặn × 2 (bàn Technic)
- Tấm 2×4 × 4 (bàn gạch)
- Hub STLab × 1 (bộ hub)
- Cáp RJ45 STLab × 2 (bộ cáp)

**Cắm cổng:** ▲ A ← khối motor · ★ B ← khối motor

**Lắp:**
1. Đặt 2 khối motor cạnh nhau, CÙNG CHIỀU (2 jack cùng quay về phía trước), áp sát hông vào nhau.
2. Úp hub nằm ngang lên trên 2 khối: hub dài 14 núm vừa đúng bề ngang 2 khối – ấn cho núm ăn chặt, hub giữ 2 khối thành 1 xe.
3. Mỗi bên ngoài: cắm trục 3 vào lỗ chữ thập ở hông khối, lắp bánh vào trục, bạc chặn ở ngoài cùng cho bánh khỏi tuột.
4. Chân trượt: chồng 2 tấm 2×4 dưới đầu trước của MỖI khối motor (phía jack, xa bánh) – xe đứng trên 2 bánh + 2 chân trượt.

**Cắm cáp và nối app:**
1. Nhìn từ sau xe tới trước: khối bên TRÁI → cổng ▲ (A), khối bên PHẢI → cổng ★ (B).
2. Cắm ngược trái/phải thì xe rẽ sai – đổi 2 cáp là xong.

**Lập trình:**
1. Lặp 4 lần: Xe đi thẳng 2 giây, Xe rẽ phải 0,5 giây.
2. Thử trên sàn rộng; xe rẽ chưa đủ góc vuông thì đổi thời gian rẽ.

**Kiểm tra:**
1. Xe về gần chỗ xuất phát sau 4 cạnh.
2. Xe kêu 1 nốt khi xong.

**Chương trình mẫu (cho cô):**
- Lặp 4 lần
  - Xe đi thẳng 50 % trong 2 giây
  - Xe rẽ phải 50 % trong 0,5 giây
- Nốt Đô cao trong 0,5 giây

**Thử thách:** Vẽ hình tam giác (rẽ 3 lần) – cần rẽ lâu hơn hay ngắn hơn?

> Ghi chú cho cô: Chạy trên sàn, không chạy trên bàn cao (rơi). Thời gian rẽ phụ thuộc pin và mặt sàn – đây là bài ước lượng, không có đáp số duy nhất. 2 khối motor giống hệt, đặt cùng chiều nên cùng lệnh là cùng chiều lăn; mọi khối motor phải đấu dây motor giống nhau (TODO thử xe thật: lệnh 'tiến' xe chạy về phía jack – sai thì đảo 2 dây motor trong khối, làm 1 lần khi ráp). Bánh Ø50 ló dưới đáy khối 7,6 mm, 2 tấm = 6,4 mm → xe hơi chúc đầu, bình thường.

## Bài 8. Xe biết dừng khi đụng (50 phút)

**Mục tiêu:** Xe chạy thẳng, đụng vật cản thì dừng, kêu 'ối' rồi lùi lại.

**Học được:** motor chạy mãi (0 giây) + chờ cảm biến; phản ứng với môi trường

**Cần lấy:**
- Xe bài 7 × 1 (bài 7)
- Khối chạm × 1 (bộ khối)
- Cáp RJ45 STLab × 1 (bộ cáp)

**Cắm cổng:** ▲ A ← khối motor · ★ B ← khối motor · ● C ← khối chạm

**Lắp:**
1. Gắn khối chạm lên đầu trước xe (trên núm phía trước hub hoặc trên đầu trước khối motor), nút hướng ra trước làm cản.

**Cắm cáp và nối app:**
1. Khối chạm → cổng ● (C); 2 motor giữ như bài 7.

**Lập trình:**
1. Motor ▲ chạy 0 giây (mãi), Motor ★ chạy 0 giây (mãi).
2. Chờ chạm ●.
3. Dừng motor ▲, dừng motor ★, nốt nhạc, xe lùi 1 giây.

**Kiểm tra:**
1. Xe chạy thẳng tới khi mũi chạm vật.
2. Chạm: xe dừng, kêu, lùi 1 giây.

**Chương trình mẫu (cho cô):**
- Motor ▲ A quay xuôi 40 % mãi (không chờ)
- Motor ★ B quay xuôi 40 % mãi (không chờ)
- Chờ tới khi chạm khối chạm ● C
- Dừng motor ▲ A
- Dừng motor ★ B
- Nốt La cao trong 0,5 giây
- Xe lùi 40 % trong 1 giây

**Thử thách:** Lặp mãi: đụng thì lùi, rẽ phải rồi chạy tiếp – xe tự đi quanh phòng.

> Ghi chú cho cô: Vật cản mềm (hộp giấy) – không cho xe đâm cạnh bàn, chân bạn.

## Bài 9. Robot của em (90 phút)

**Mục tiêu:** Tự nghĩ, tự lắp và lập trình một robot dùng ít nhất 2 khối và 1 sự kiện.

**Học được:** kỹ thuật: nghĩ – làm – thử – sửa; kể lại sản phẩm

**Cần lấy:**
- Mọi khối, gạch, chi tiết Technic × 1 (cả bộ)

**Lắp:**
1. Vẽ phác robot ra giấy (dùng khối gì, cắm cổng nào).
2. Lắp theo bản vẽ, thử, sửa.

**Cắm cáp và nối app:**
1. Ghi cổng cho từng khối vào bản vẽ trước khi cắm.

**Lập trình:**
1. Chương trình có ít nhất 1 khối sự kiện (Khi nhấn Chọn / Khi chạm).
2. Thử 3 lần, sửa chỗ chưa đúng.

**Kiểm tra:**
1. Robot làm đúng điều em kể.
2. Em giới thiệu robot cho bạn trong 1 phút.

**Chương trình mẫu (cho cô):**
- Ma trận màu tím: `·■·■· / ■■■■■ / ■■■■■ / ·■■■· / ··■··`
- Khi nhấn nút Chọn
  - Nốt Đô cao trong 0,5 giây

**Thử thách:** Đổi vai: chơi robot của bạn và góp 1 ý.

> Ghi chú cho cô: Không chấm điểm, không so sánh (Tuan 2026-12-04). Cô ghi lại câu bé kể. Chương trình mẫu chỉ là ví dụ.
