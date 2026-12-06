# Nghiên cứu khối lệnh lập trình trong phần mềm LEGO giáo dục và đồ chơi lập trình mầm non

Mục đích: rút cách thiết kế bộ khối lệnh cho **app kéo thả trên iPad của STLab** (bé mẫu giáo 5–6 tuổi, theo hình, ít chữ;
xem `level-1-preschool/design/form-spec.md` mục 7 + `mockups/m1…m5`). Ngày tra: **2026-12-02** (mọi link truy cập ngày này).
Quy tắc: mỗi ý có link nguồn; nguồn không chính hãng ghi **(bên thứ ba)**; chưa có nguồn hoặc nguồn mâu thuẫn → `TODO`.

> **Sở hữu trí tuệ:** tài liệu này chỉ học **cách tổ chức** (nhóm, số khối, cách biểu diễn tham số, tiến trình theo tuổi).
> STLab **không chép** icon, hình nhân vật, màu bố cục, tên riêng (WeDo, SPIKE, ScratchJr, "Word Blocks", "Icon Blocks",
> Coding Express, Bee-Bot…) vào app. Icon STLab tự vẽ; tên khối là tiếng Việt thông thường (Tiến, Quay, Vẫy, Chờ, Lặp…).

---

## 0. Tóm tắt nhanh

1. Mọi app LEGO giáo dục đều chia khối theo **nhóm màu**: luồng/điều khiển (vàng hoặc cam), motor/chuyển động (xanh lá ở BOOST/EV3),
   cảm biến (cam/vàng), âm thanh + đèn (tím ở BOOST), toán/biến (trắng/đỏ) – xem mục 1.4, 1.7, 1.9.
2. Bản cho bé nhỏ nhất của LEGO (WeDo 2.0, SPIKE Essential icon) **vẫn dùng số** (lực motor 0–10, màu đèn 0–10, số vòng quay)
   – điểm STLab nên làm khác: bé 5–6 tuổi chưa đọc số chắc → tham số bằng **hình/chấm/vạch**.
3. SPIKE Essential có cách hay cho người chưa đọc số: **tốc độ = số vạch xanh (4 mức)**, **xúc xắc = ngẫu nhiên**, **vẽ hình đèn trên lưới**,
   **ghi âm giọng mình thành khối mới** (mục 1.2).
4. Đồ chơi mầm non (Bee-Bot, Cubetto, Code-a-pillar) **bỏ hẳn số**: mỗi khối = 1 bước cố định (15 cm / quay 90°), lặp lại bằng cách
   thêm khối; Cubetto "tránh mọi ngôn ngữ chữ hoặc số", 3–6 tuổi (mục 2).
5. DUPLO Coding Express (PreK–K) đặt **lệnh lên đường ray** bằng gạch màu (đỏ dừng, vàng còi, xanh dương tiếp nhiên liệu, trắng đèn) –
   chương trình là vật thật, ý giống **thẻ giấy m5** của STLab (mục 1.8).
6. LEGO Education Computer Science & AI (2026) xếp **sự kiện, trình tự, hàm** cho K–2; **vòng lặp + điều kiện từ lớp 3**, biến từ lớp 6 –
   STLab nên giữ mức 1 gần như chỉ có trình tự (mục 1.10).
7. Đề xuất STLab: 3 mức – mức 1 ≤ 8 khối/thiết bị, icon thuần, không số; mức 2 thêm tham số bằng hình + sự kiện chạm; mức 3 thêm lặp mãi,
   nếu, nhiều chuỗi song song (mục 4).
8. `PROTOCOL.md` v1 chỉ có khối xe (`fwd/back/left/right/sound/eye/repeat`); cần **v2**: khối `wait`, servo, motor, đèn theo cổng, sự kiện,
   khai báo thiết bị/cổng trong `hello` (mục 5).

---

## 1. Phần mềm LEGO

### 1.1 WeDo 2.0 (lớp 2–4 theo LEGO; app iPad/PC; khối icon + số)
Nguồn chính: **WeDo 2.0 Toolbox** (PDF chính hãng, ©2016 LEGO) –
<https://assets.education.lego.com/v3/assets/blt293eea581807678a/blt87521f32a1f96bff/5f88043c18967612e58a6a00/toolbox-en-us-v1.pdf>.
Cấp lớp chính thức của WeDo 2.0: `TODO` (chưa mở được trang sản phẩm; tài liệu Toolbox không ghi).

| Nhóm | Khối (theo Toolbox) | Tham số |
|---|---|---|
| Luồng (Flow) | **Start** (bắt buộc ở đầu mỗi chuỗi, bấm vào để chạy), **Start On Message**, **Send Message**, **Wait For** (chờ thời gian hoặc cảm biến), **Repeat** (lặp mãi / theo thời gian / tới khi có sự kiện), **Start On Key Press** (chữ cái bàn phím) | chữ/số cho tin nhắn; chữ cái cho phím |
| Motor | **Motor This Way** / **That Way** (chạm để đổi chiều), **Motor Power** (0–10), **Motor On For** (giây, số thập phân được), **Motor Off** | số |
| Đèn + âm | **Light** (đèn Smarthub, **màu là số 0–10**, 0 = tắt, 9 = đỏ), **Play Sound** (chọn âm bằng số; **số 0 = âm tự ghi**) | số |
| Màn hình | Display Background (ảnh theo số), Display, Add/Subtract/Multiply/Divide to Display, Display Closed/Full/Medium | số/chữ |
| Đầu vào cảm biến (gắn vào khối Wait/Repeat) | Any Distance Change, Closer, Further; Tilt Down/Up/Left/Right/No Tilt, Shake; Sound Sensor Change | icon |
| Giá trị | Tilt input (0,3,5,7,9), Distance (0–10), Sound (0–10), Number, Text, Display input, **Random** | số |
| Ghi chú | Bubble (chú thích, không phải khối lệnh) | – |

- Khối là **icon** ("blocks with symbols are used instead of text-based code"), nối thành chuỗi ngang; nhiều chuỗi chạy song song (Toolbox tr. 5–6).
- Mã giả mẫu: "Start motor at power 1 → Wait for 1 second → Stop motor" (Toolbox tr. 8).
- Bài học cho STLab: icon tốt nhưng **tham số đều là số** (cả màu đèn) → không hợp bé 5–6 tuổi; ý **"Wait For" nhận icon cảm biến** và **âm tự ghi** đáng học.
- Màu nhóm khối WeDo 2.0: `TODO` (Toolbox không ghi màu).

### 1.2 SPIKE Essential – khối icon (SPIKE App; LEGO ghi 6–10 tuổi / lớp 1–5)
- Tuổi: "ages 6-10" – <https://www.lego.com/en-sk/service/help-topics/article/about-lego-spike-essential>; FAQ LEGO ghi lớp 1–5 / 6+ tùy nước:
  <https://education.lego.com/en-us/product-resources/45345-spike-essential-resource-page/troubleshooting/spike-essential-faqs>.
- Bài "Word Blocks" của bộ hướng dẫn tắc kè (gecko) ghi cấp **"Infantil P5, 1.º de primaria"** (mẫu giáo 5 tuổi, lớp 1):
  <https://education.lego.com/es-es/lessons/gecko-tutorial-activities/gecko-ta5-word-blocks> – tức LEGO cũng đưa SPIKE Essential xuống tuổi 5.
- Phần cứng: hub 2 cổng, 2 motor nhỏ, ma trận đèn 3×3, cảm biến màu; lập trình "icon- and word-based" (FAQ trên).
- Danh mục khối icon: tài liệu **"SPIKE Essential – Programming Icon Blocks"** (PDF 3 trang, **(bên thứ ba)** lưu tại
  <https://image11.zibster.com/8586/20220906132738_391732.pdf>; chưa tìm được bản trên trang LEGO – `TODO` đối chiếu app SPIKE thật):

| Nhóm | Khối | Cách đặt tham số (điểm học được) |
|---|---|---|
| Sự kiện | **Play** (mọi khối Play chạy cùng lúc khi bấm nút Play), **Color Sensor** (khi thấy màu chọn), **Force Sensor** (nhấn/nhả), **Distance Sensor** (gần hơn ngưỡng, thanh trượt % của 0–200 cm), **Tilt** (nghiêng trước/sau/trái/phải/bất kỳ/nằm phẳng – chọn **mũi tên**), **Loudness** (mic thiết bị, ngưỡng thanh trượt), **Receive Message** (theo **màu**) | màu, mũi tên, thanh trượt |
| Motor | **Motor Speed** (**15 / 40 / 70 / 100 % hiển thị bằng số vạch xanh**, mặc định 40 %), **Run Motor Clockwise / Counterclockwise** (số vòng: nút +/− cả vòng, **núm xoay ¼ vòng**), **Stop Motor** | vạch, núm xoay |
| Đèn | **3×3 Light** (**vẽ điểm màu trên lưới 3×3**), **Random 3×3**, 5×5 Light, Random 5×5 (mỗi khối chờ 0,2 s) | vẽ hình |
| Âm thanh | **Animal Sound** (8 âm, **xúc xắc = ngẫu nhiên**), **Sound Effect** (8 âm), **Music**, **Record Sound** (ghi âm → thành khối mới) | số + xúc xắc |
| Điều khiển | **Wait** (thời gian), **Repeat** (số lần), **Forever**, **Stop** (dừng mọi chuỗi), **Send Message** (theo màu) | số |
| Di chuyển (xe 2 motor) | **Movement Speed** (4 mức vạch), **Move Forward / Backward** (số vòng bánh), **Turn CW / CCW** (số 1 = quay 90°), **Stop Moving** | số |
| Hiển thị / biểu đồ | Display Text, Display Image (xúc xắc ngẫu nhiên), Full-screen; Add 1 to Bar Graph (theo màu), Clear, Full-screen Bar Graph | ảnh, màu |

- SPIKE App đi từ khối icon → khối chữ (dựa trên Scratch) → Python (mô tả app SPIKE trên App Store, qua kết quả tìm kiếm:
  <https://apps.apple.com/gb/app/spike-lego-education/id6443545905> – `TODO` mở trực tiếp xác nhận câu chữ).
- Ma trận đèn có 2 phiên bản khối (3×3 cho Essential có chọn cổng; 5×5 cho hub Prime không chọn cổng): ghi chú cập nhật app SPIKE của LEGO
  <https://legoeducation.atlassian.net/wiki/x/SwB5kgg> (chỉ thấy qua đoạn trích tìm kiếm; trang không tải được – `TODO`).

### 1.3 SPIKE Prime – khối chữ (dựa trên Scratch) + Python
- "Drag-and-drop coding language based on Scratch" + Python: <https://education.lego.com/en-us/product-resources/spike-prime/teacher-resources/tips-tricks>
  (qua đoạn trích tìm kiếm); ma trận 5×5: <https://www.lego.com/en-be/service/help-topics/article/about-spike-prime>.
- Danh mục chính thức của bản SPIKE Prime: `TODO` (chưa có trang LEGO liệt kê). Cấu trúc khối giống EV3 Classroom (mục 1.6, cùng nền Scratch):
  Motor, Movement, Light (5×5: bật hình, đặt điểm, viết chữ – hướng dẫn **(bên thứ ba)** <https://www.scribd.com/document/793652015/SP2BlockGuide>),
  Sound, Events, Control, Sensors, Operators, Variables, My Blocks, + phần mở rộng.
- Với STLab: quá nhiều chữ cho mẫu giáo; chỉ học **hình dạng khối** (mục 1.6) cho mức 3.

### 1.4 MINDSTORMS Robot Inventor (10+ tuổi; đã ngừng)
- Khối chữ kéo thả kiểu Scratch + Python; "similar" Scratch 3.0 nhưng không dùng chung chương trình:
  <https://www.lego.com/en-au/service/help-topics/article/coding-with-the-lego-mindstorms-robot-inventor-app>.
- Tuổi 10+: review **(bên thứ ba)** The Gadget Flow (<https://thegadgetflow.com/product/lego-mindstorms-robot-inventor/>); `TODO` tuổi chính hãng.
- Không phù hợp mẫu giáo – chỉ ghi để đủ danh sách.

### 1.5 EV3 Lab (EV3-G) – khối icon nằm ngang, palette màu
Nguồn: FLLCasts **(bên thứ ba)** <https://fllcasts.com/tutorials/398-ev3-phi-the-different-pallets-in-lego-mindstorms-ev3-g-software>;
tài liệu cơ bản **(bên thứ ba)** <https://sos.wa.gov/sites/default/files/2022-05/LEGOMindstormsEV3ProgrammingBasics.pdf>.

| Palette | Màu | Khối ví dụ |
|---|---|---|
| Action | xanh lá | motor, Move Steering/Tank, âm thanh, màn hình, đèn trạng thái |
| Flow Control | cam | Start, Wait, Loop, Switch, Loop Interrupt |
| Sensor | vàng | đọc cảm biến |
| Data Operations | đỏ | biến, hằng, mảng, logic, toán |
| Advanced | xanh dương | tin nhắn, giá trị thô… |
| My Blocks | xanh ngọc (FLLCasts) – `TODO` | khối tự tạo (My Block Builder) |

Bài học: khối EV3-G là icon + **ô tham số nhỏ có icon chế độ** (chọn chế độ trước, rồi số) – vẫn nhiều số.

### 1.6 EV3 Classroom (Scratch, giống SPIKE)
Nguồn: "LEGO Education EV3 Classroom Blocks – Types and Descriptions" (©2020 LEGO, bản lưu tại Acadia University):
<https://robots.acadiau.ca/files/sites/robots/Uploaded%20Pictures%20and%20Materials/2021-2022%20Files/May%202021%20BottleSumo%20time%20trial%20event/EV3%20Classroom%20Coding%20Blocks%20Visual%20Overview.pdf>

- **Hình dạng khối:** Hat (bắt đầu, nóc tròn), Stack (lệnh), C (lặp/nếu, nằm ở Control), Reporter (giá trị), Boolean (đúng/sai), Cap (kết thúc).
- **Nhóm:** Motor (chạy theo vòng/giây/độ, tốc độ mặc định 75 %), Movement, Display, Sound, Events (When Program Starts, When Color Is,
  When Pressed, When Distance Is, When Brick Button Pressed, When I Receive, Broadcast, When Timer), Control (Wait for Seconds, Wait Until,
  Repeat, Forever, Repeat Until, If Then, If Then Else, Stop, Stop Other Stacks), Sensors, Operators (random, + − × ÷, < = >, and/or/not,
  chuỗi, làm tròn, hàm toán), Variables (biến, danh sách), My Blocks (Define).
- Bài học cho STLab mức 3: **Hat = khối "Khi…"** đặt đầu chuỗi, **C = Lặp/Nếu ôm khối con** – mockup STLab đã có khung Lặp.

### 1.7 NXT-G (2006, Common palette)
- Common palette: Move, Record/Play, Sound, Display, Wait, Loop, Switch – sách No Starch / O'Reilly **(bên thứ ba)**
  <https://nostarch.com/download/nxt-g_ch2.pdf>, <https://www.oreilly.com/library/view/the-art-of/9781593272180/ch04s02.html>.
- Ý hay: **Record/Play** – ghi lại chuyển động motor do tay xoay rồi phát lại (O'Reilly ch04s08:
  <https://www.oreilly.com/library/view/the-art-of/9781593272180/ch04s08.html>) → ý tưởng "dạy bằng tay" cho servo cún (mức 3, `TODO` khả thi
  vì servo PG001 không có phản hồi vị trí ra ngoài).

### 1.8 BOOST / Powered Up (icon, 7–12 tuổi; LEGO tiêu dùng)
- Màu nhóm theo hướng dẫn LEGO: **vàng = luồng** (bắt đầu, dừng, chờ, lặp), **cam = cảm biến**, **xanh lá = motor/chuyển động**,
  **tím = âm thanh và đèn**, xanh dương/ngọc = khối riêng từng mô hình, **trắng = toán/biến** –
  <https://www.lego.com/en-ca/service/help/guide-to-lego-boost-programming-blocks-ka000> (chỉ đọc được qua đoạn trích tìm kiếm; trang tải về rỗng – `TODO`).
- Powered Up (cùng hệ khối, đọc được đầy đủ) <https://www.lego.com/en-us/service/help-topics/article/lego-powered-up-programming-blocks>:
  vàng Flow (Start, **chờ giây = đồng hồ cát**, lặp n lần, lặp mãi), cam Sensor (khi thấy màu, chờ màu, khoảng cách nhỏ hơn, nghiêng hub),
  xanh lá Motor (đặt lực −/+ = chiều, thả trôi, dừng), tím Sound & Light (màu LED cảm biến/hub, độ sáng %, **âm theo thư viện: nhà, còi, tàu,
  xe, máy bay, chó, mèo, …**), ngọc Widget (nút, thanh trượt, cần điều khiển trên màn hình).
- Tham số: tab cổng chữ **A**, tab **chấm màu + bảng màu**, tab số (lực 50, lặp 3), % cho độ sáng.
- Bài học: **tham số màu bằng chấm màu** (không phải số như WeDo) – STLab dùng cách này; **khối riêng theo mô hình** (BOOST) = STLab hiện khối
  theo thiết bị đang nối.

### 1.9 DUPLO Coding Express 45025 (PreK–K; đã "Retired")
- Sản phẩm: 234 chi tiết gồm DUPLO Connected Train Hub + ray, "coding solution for kindergarten", PreK–K:
  <https://education.lego.com/en-us/products/coding-express-by-lego-education/45025>.
- **Gạch hành động (action bricks) đặt trên ray** – tàu chạy qua thì làm:
  - **trắng**: bật/tắt đèn tàu ("The white action brick turns the train's light on and off") –
    <https://education.lego.com/en-us/lessons/preschool-coding-express/train-sound/>;
  - **vàng**: còi hơi (bài học gọi là âm cảnh báo) – cùng trang; **đỏ**: dừng tàu
    (<https://education.lego.com/en-us/lessons/preschool-coding-express/first-trip/>, trang DUPLO trains UK qua đoạn trích tìm kiếm
    <https://www.lego.com/en-gb/themes/duplo/trains>); **xanh dương**: tiếp nhiên liệu (cùng trang UK, đoạn trích);
  - **xanh lá**: `TODO` (bài học chỉ hỏi "tàu làm gì khi qua gạch xanh lá"; trang DUPLO nói chung có "đổi chiều" nhưng không gắn màu).
- App Coding Express: 4 khu hoạt động, có "Journeys" (điểm đến, biển báo giao thông); bài "Character Caterpillar" dạy **đổi hành vi gạch bằng app**
  (qua đoạn trích App Store <https://apps.apple.com/us/app/id1419604286> và
  <https://education.lego.com/en-au/lessons/preschool-coding-express/character-caterpillar/>). 3 khu còn lại: `TODO`.
- Bản DUPLO tiêu dùng: gạch **tím** phát âm/giọng bé tự ghi trong app DUPLO Trains (<https://www.lego.com/en-gb/themes/duplo/trains>).
- Bài học lớn cho STLab: **chương trình là vật thật** (gạch màu) → thẻ giấy m5; **mỗi màu = 1 hành động**, không tham số;
  **cho phép ghi âm giọng bé** gắn vào 1 khối.

### 1.10 LEGO Education Computer Science & AI + Coding Canvas (2026, K–8)
- Bộ K–2, 3–5, 6–8; app **Coding Canvas** (web/iOS) "block-based coding experience with word and icon blocks", không cần đăng nhập, lưu cục bộ,
  giao từ 04/2026: <https://www.lego.com/en-us/aboutus/news/2026/january/lego-education-cs-ai>.
- Khung khái niệm theo cấp (<https://education.lego.com/en-us/resources/computer-science>): **K–2 = trình tự, sự kiện, quan hệ vào–ra, hàm**;
  **vòng lặp + điều kiện = lớp 3–5 trở lên**; **biến = lớp 6–8**.
- Khối cụ thể cho K–2, phần cứng bộ K–2: `TODO` (trang chưa liệt kê).
- "LEGO Education Science app" (theo yêu cầu rà): **không tìm thấy** sản phẩm app lập trình tên này – `TODO` hỏi Tuan nguồn; sản phẩm gần nhất
  là Computer Science & AI ở trên.

---

## 2. Đồ chơi lập trình mầm non (cách cho bé không biết chữ, không biết số)

| Sản phẩm | Tuổi | Lệnh | Tham số | Nguồn |
|---|---|---|---|---|
| **ScratchJr** (app) | `TODO` (trang chủ không tải được; App Store ghi 4+) | 6 nhóm: Kích hoạt (cờ xanh, chạm, va chạm, nhận/gửi tin theo màu), Chuyển động (trái/phải/lên/xuống/quay/nhảy/về nhà), Diện mạo (nói, to, nhỏ, ẩn, hiện), Âm thanh (pop, âm tự ghi), Điều khiển (chờ, dừng, tốc độ, lặp), Kết thúc (kết thúc, lặp mãi, sang trang) | số mặc định trên khối (đi 1 ô, nhảy 2, lặp 2…), sửa bằng bàn phím số; tốc độ 3 mức bằng hình | <https://www.scratchjr.org/pdfs/blocks.pdf>, <https://scratched.gse.harvard.edu/sites/default/files/scratchjr-reference-page.pdf>; màu: vàng = kích hoạt (video, đoạn trích), xanh dương = chuyển động (giáo trình K của Boston College <https://sites.bc.edu/codingasanotherlanguage/wp-content/uploads/sites/18/2022/09/SJR-K-Roadmap-L5.pdf>); màu 4 nhóm còn lại `TODO` |
| **Bee-Bot** (TTS) | 3+ (đại lý) | nút Tiến, Lùi (15 cm), Trái, Phải (90°), Dừng 1 s, Go, Xóa | **không có số** – bấm nhiều lần = đi nhiều bước; nhớ 40 bước (bản cũ) / 200 (See & Say) | <https://blog.tts-group.co.uk/wp-content/uploads/2025/01/Bee-Bot-Teacher-User-Guide.pdf>, <https://resources.terrapinlogo.com/robots/bee-bot/details> |
| **Cubetto** (Primo Toys) | 3–6 | khối gỗ: xanh lá Tiến, Trái, Phải, xanh dương **Hàm** (gói chuỗi ở hàng hàm); nút Go | "tránh mọi ngôn ngữ chữ hoặc số"; **hình + màu** để không nhầm; dạy từng khối một, sửa lỗi = đổi khối | hướng dẫn giáo viên Cubetto <https://learn.sd61.bc.ca/wp-content/uploads/sites/96/2018/04/Cubetto_teachers_guide.pdf>; màu Trái/Phải (vàng/đỏ) chỉ có từ review SLJ <https://schoollibraryjournal.com/story/cubetto-wooden-robot-teaches-toddlers-code-tech-review> – `TODO`; số ô bảng `TODO` |
| **Code-a-pillar** (Fisher-Price) | 3–6 (đại lý) | đoạn thân cắm nối tiếp: tiến, quay trái/phải 90°; gói "Silly Sounds & Lights": đoạn dừng phát nhạc + mắt nháy | không số, mỗi đoạn = 1 hành động | <https://www.walmart.com/ip/52400252>, <https://well.ca/products/fisher-price-think-learn_137370.html>, review <https://www.techlicious.com/review/fisher-price-think-learn-code-a-pillar-review/> (đều bên thứ ba) – `TODO` trang hãng |
| **Osmo Coding Awbie** | 5–10 (Target) / 5–12 (đại lý khác) | khối nam châm: Đi, Nhảy, Nhặt, Lặp; **khối số gắn sau lệnh = nhân số lần** | khối số vật lý | <https://blog.bestbuy.ca/bestbuy-showcase/osmo-coding-awbie-game-overview>, <https://www.digitaltrends.com/computing/osmo-coding-kit> (bên thứ ba) |

Rút ra:
- **Đơn vị cố định** (1 ô, 90°, 1 s) thay cho số – Bee-Bot, Cubetto. Xe STLab đã có ô 150 mm, quay 90° (`PROTOCOL.md` mục 3) → khớp.
- **Hình + màu cùng lúc** (Cubetto) – không chỉ dựa màu (bé mù màu, ánh sáng lớp).
- **Dạy từng khối**, đoán trước rồi mới bấm chạy, sửa lỗi bằng thay 1 khối (Cubetto guide).
- **Hàm** có ở cả Cubetto (3–6 tuổi) lẫn khung K–2 của LEGO CS&AI → có thể đưa "gói khối" sớm hơn vòng lặp (mức 2/3).

---

## 3. So sánh cách biểu diễn tham số (cho bé chưa biết số)

| Cách | Ai dùng | Hợp 5–6 tuổi? | Dùng ở STLab |
|---|---|---|---|
| Số gõ / số 0–10 | WeDo 2.0, EV3, Scratch | Không | Mức 3 |
| Bước cố định, lặp bằng thêm khối | Bee-Bot, Cubetto, Code-a-pillar, DUPLO | **Có** | **Mức 1** |
| Số **chấm** / số vạch | SPIKE Essential (vạch tốc độ) | **Có** | Mức 2: số ô 1–4 = chấm, tốc độ 3 vạch, lặp ×2–4 = chấm |
| Chấm màu | Powered Up/BOOST | **Có** | Màu đèn (đã có trong app v0.1) |
| Mũi tên / hình hướng | SPIKE Essential (nghiêng), ScratchJr (khối hướng) | **Có** | Quay trái/phải, chiều motor, servo trái/giữa/phải |
| Vẽ trên lưới | SPIKE Essential 3×3 | Có (khó hơn) | Mức 3 nếu có ma trận đèn – `TODO` phần cứng |
| Xúc xắc = ngẫu nhiên | SPIKE Essential | Có, vui | Mức 2: âm/màu ngẫu nhiên |
| Ghi âm giọng mình | WeDo (âm 0), SPIKE Essential, DUPLO Trains | **Có, rất thích** | Mức 2 (iPad ghi, phát trên iPad hoặc loa xe – `TODO` kênh truyền âm) |
| Khối vật lý / thẻ | Cubetto, Osmo, DUPLO | **Có** | Thẻ giấy m5 |

---

## 4. Đề xuất bộ khối STLab – 3 mức

Nguyên tắc chung (rút từ mục 1–3):
- Màu nhóm **cố định, trùng màu khối điện tử** (form-spec mục 6): **vàng = bắt đầu/điều khiển** (cờ, chờ, lặp), **xanh dương = chuyển động**
  (bánh, servo, motor), **tím = đèn/âm**, **đỏ = Dừng**. (Cùng logic "vàng = luồng" như BOOST/Powered Up nhưng màu cụ thể, hình khối và icon
  là của STLab.)
- Kho khối **chỉ hiện khối của thiết bị đang nối** (như BOOST theo mô hình) → mỗi màn ≤ 6 khối ở mức 1.
- Khối **Bắt đầu** cố định đầu dải (đã có), không có khối Kết thúc.
- Giữ ~0,6 s đọc tên tiếng Việt (đã có trong spec app v0.1) – thay cho chữ trên khối.
- Mỗi khối có **hình + màu**, không chỉ màu (Cubetto). Dấu cổng ▲/✦ ở góc (mockup m3) khi thiết bị có ≥ 2 cổng cùng loại.

### 4.1 Bảng khối đề xuất

Ký hiệu thiết bị: **Xe** = xe S3 (block-coding-car); **Cún** = bộ não + khối servo (+ đèn); **Quạt** = khối motor + khối đèn;
op = tên trong JSON (★ = **chưa có trong PROTOCOL v1**, cần thêm).

| Khối (tên đọc) | Icon gợi ý (STLab tự vẽ) | Nhóm/màu | Thiết bị | Mức 1 (5–6 t) | Mức 2 | Mức 3 | op |
|---|---|---|---|---|---|---|---|
| Bắt đầu | cờ | vàng | tất cả | cố định đầu dải | = | nhiều chuỗi, mỗi chuỗi 1 khối "Khi…" | (ngầm) |
| Tiến | mũi tên lên | xanh dương | Xe | 1 ô, không số | 1–4 ô = **chấm** | số | `fwd` |
| Lùi | mũi tên xuống | xanh dương | Xe | 1 ô | 1–4 chấm | số | `back` |
| Quay trái / Quay phải | mũi tên cong | xanh dương | Xe | 90° | = | = | `left` / `right` |
| Vẫy | đuôi + cung | xanh dương | Cún | vẫy 1 lần (qua lại) | 1–3 lần = chấm; nhanh/chậm 2 vạch | số lần + tốc độ | `wag` ★ |
| Servo tới vị trí | đĩa + kim 3 vị trí | xanh dương | Cún | – | trái / giữa / phải (hình) | góc 0–180° | `servo` ★ |
| Quạt quay | cánh quạt + mũi tên chiều | xanh dương | Quạt | quay (chiều mặc định) | chiều xuôi/ngược (mũi tên) + 3 vạch tốc độ | % | `motor_on` ★ |
| Quạt dừng | cánh quạt + gạch | xanh dương | Quạt | có | = | = | `motor_off` ★ |
| Đèn | bóng đèn | tím | Xe (mắt), Cún, Quạt | bật **1 màu cố định** theo khối (mỗi màu 1 khối, tối đa 2 màu: đỏ, xanh) hoặc chạm đổi màu | 6 chấm màu + tắt + **xúc xắc** | độ sáng | `eye` (xe) / `light` ★ (cổng) |
| Âm thanh | loa | tím | Xe (loa I2S); Cún/Quạt: phát trên iPad `TODO` | 1 âm (bíp) | 3 âm bằng hình (bíp, còi, nhạc) + **âm bé tự ghi** | thư viện | `sound` (+ `rec` ★) |
| Chờ | đồng hồ cát | vàng | tất cả | 1 s cố định | 1–3 s = chấm | giây số | `wait` ★ |
| Lặp | mũi tên vòng + chấm | vàng | tất cả | **cuối mức 1**: lặp ×2 cố định (đã có trong mockup m3) | ×2–4 = chấm | ×n, **lặp mãi** | `repeat` (+ `forever` ★) |
| Khi chạm / khi nhấn nút | bàn tay chạm | vàng (khối đầu chuỗi) | thiết bị có nút/cảm biến – `TODO` phần cứng | – | có | + khi nghiêng/khi thấy màu/khi gần (nếu có cảm biến) | `when` ★ |
| Chờ tới khi | cát + bàn tay | vàng | như trên | – | – | có | `wait_until` ★ |
| Nếu … thì | ngã ba | vàng | như trên | – | – | có (1 điều kiện, không lồng) | `if` ★ |
| Gói khối (hàm) | hộp có ruy băng | vàng | tất cả | – | 1 gói / thiết bị (kiểu hàng hàm Cubetto) | nhiều gói | `call` ★ |
| Gửi tin / nhận tin màu | phong bì màu | vàng | nhiều thiết bị cùng lớp | – | – | có (điều phối cún + quạt) | `send`/`on_msg` ★ |
| Dừng | ô vuông đỏ | đỏ | tất cả | **nút** luôn hiện (không phải khối) | = | thêm khối Dừng trong chương trình | `stop` (lệnh WS, có) |

Số khối hiện trong kho từng mức (đề xuất):
- **Mức 1 (mẫu giáo 5–6 tuổi):** Xe 6 khối (Tiến, Lùi, Quay trái, Quay phải, Âm, Lặp×2); Cún 4 khối (Vẫy, Đèn, Chờ, Lặp×2 – khớp mockup m3);
  Quạt 5 khối (Quạt quay, Quạt dừng, Đèn bật, Đèn tắt, Chờ). Dải tối đa **8 ô** (mockup m2/m3), **không số, không biến, không lồng**.
  Lặp chỉ xuất hiện sau khi bé đã xếp chuỗi được (giáo viên bật) – vì khung LEGO CS&AI xếp vòng lặp từ lớp 3, còn ScratchJr K và mockup STLab đã có;
  đánh đổi: bật sớm thì bé thích cún vẫy nhiều, nhưng dễ rối khái niệm "bên trong khung".
- **Mức 2 (lớp 1, = cấp 2–3 của app v0.1):** thêm tham số bằng chấm/vạch/mũi tên/chấm màu, âm tự ghi, xúc xắc, Servo vị trí, Khi chạm,
  Gói khối; dải tối đa 12 khối (= giới hạn PROTOCOL hiện tại).
- **Mức 3 (lớp 2–3):** số thật, lặp mãi, chờ tới khi, nếu, nhiều chuỗi + tin nhắn màu, nhiều gói; vẫn không biến tự do (biến dời sang
  bản Scratch/khác nếu cần – theo khung LEGO biến là lớp 6–8).

### 4.2 Ánh xạ sang phần cứng STLab
| Khối | Xe S3 (28BYJ-48, loa MAX98357A, mắt WS2812) | CyberBrick (XA003 + shield XA004) / bộ não UNO |
|---|---|---|
| Tiến/Lùi/Quay | có (bước động cơ, ô 150 mm) | xe CyberBrick motor DC: "1 ô" phải đo thời gian/tốc độ – `TODO` hiệu chỉnh, không có encoder (`TODO` kiểm) |
| Vẫy / Servo | – | servo PG001/PG002 trên cổng servo shield – góc vẫy, tốc độ `TODO` thử trên mô hình |
| Quạt quay/dừng | – | motor LA024 qua cổng motor shield; dòng kẹt `TODO` (form-spec 3.3) |
| Đèn | mắt WS2812 ×2 (`eye`) | LED WS2812 / hub XA006 (`light` theo cổng) |
| Âm thanh | I2S, ≤ 30 % biên độ | kit không có loa (`TODO` kiểm) → phát trên iPad |
| Khi chạm/nút | nút GPIO13 đang là **nút Dừng** → không dùng làm sự kiện; cần nút thứ 2 `TODO` | khối nút/cảm biến chạm: chưa có trong danh sách khối điện tử form-spec – `TODO` |
| Chờ, Lặp, Gói, Nếu | thông dịch trong firmware | thông dịch trong firmware (MicroPython trên XA003 – `TODO` khả thi, form-spec 7) |

---

## 5. Cần sửa `protocol/PROTOCOL.md` (đề xuất v2 – chưa sửa, chờ Claude chính/Tuan chốt)

`PROTOCOL.md` v1 là nguồn duy nhất cho firmware xe + `app/src/sim.js` + `golden.json`; đổi ngữ nghĩa phải sửa cả `make_golden.py`
và chạy lại 2 gate (CLAUDE.md dự án). Các điểm cần thêm:

1. **`v: 2` + giữ tương thích v1** cho xe đã nạp (xe nhận `v:1` vẫn chạy như cũ).
2. **Khai báo thiết bị trong `hello`:** `kind` (`car` | `cyberbrick` | `uno`), `ports`: `[{"p":"A","type":"servo"|"motor"|"led"|"wheel"|"none"}]`
   (từ chân ID, form-spec 3.2) → app chọn bộ khối + vẽ dòng ổ jack "đã nối" (mockup m3). Định dạng chân ID: `TODO` theo mạch.
3. **Op mới:** `wait` (n = 1–3 s ở mức 1–2; đơn vị 0,1 s ở mức 3?), `wag` (n lần, `speed` 0–1), `servo` (`pos` 0/1/2 → góc `TODO`),
   `motor_on` (`dir` ±1, `speed` 0–2 → % `TODO`), `motor_off`, `light` (`port`, màu như `eye` 0–5), `rec` (âm tự ghi – `TODO` cách truyền
   hoặc chỉ phát trên iPad, khi đó **không** gửi xuống thiết bị), `call` (gói khối).
4. **Trường `port`** trong mọi khối gắn cổng (▲/✦ = A/B). Thiết bị trả `err bad_port` nếu cổng không có khối đúng loại.
5. **Sự kiện + nhiều chuỗi:** `{"v":2,"stacks":[{"when":"start","prog":[…]},{"when":"touch","port":"B","prog":[…]}]}`; quy tắc chạy song song,
   giới hạn số chuỗi (đề xuất ≤ 3), xung đột cùng cổng (chuỗi sau thắng?) – `TODO` chốt.
6. **`repeat` n = 0 = lặp mãi** (hoặc op `forever`): bắt buộc nút Dừng (app + thiết bị) và **giới hạn thời gian an toàn** (vd. tự dừng sau
   `TODO` phút) – bé có thể để quạt quay mãi.
7. **`if` / `wait_until`:** điều kiện chỉ từ cảm biến có thật trên thiết bị; không lồng (giống `nested_repeat`).
8. **Mô phỏng (mục 3 PROTOCOL):** hiện chỉ có lưới 6×6 cho xe; cần quy tắc mô phỏng **hình động** cho Cún/Quạt (không lưới, không mép) và
   golden riêng cho các op mới.
9. **Giới hạn khối theo mức** (`maxBlocks` 8/12) và ngữ nghĩa "tham số mặc định khi không gửi `n`" (mức 1 không gửi số) – đã có cho `fwd/back`,
   cần thêm cho op mới.
10. **Chạy xe thật khi mô phỏng chạm mép** – giữ nguyên; với thiết bị không có lưới thì luôn cho chạy.

---

## 6. TODO

- [ ] Đối chiếu danh mục khối icon SPIKE Essential bằng app SPIKE thật (nguồn hiện là PDF bên thứ ba).
- [ ] Danh mục khối chữ SPIKE Prime từ nguồn LEGO; màu nhóm WeDo 2.0; màu 4 nhóm còn lại của ScratchJr; tuổi chính thức ScratchJr, WeDo 2.0, Robot Inventor.
- [ ] Màu xanh lá của Coding Express; 3 khu hoạt động còn lại của app Coding Express.
- [ ] Khối cụ thể cho K–2 trong LEGO Education Coding Canvas (2026); xác nhận "LEGO Education Science app" có tồn tại không (hỏi Tuan nguồn).
- [ ] Màu khối Trái/Phải của Cubetto và số ô bảng; trang hãng Code-a-pillar.
- [ ] Phần cứng: nút/cảm biến chạm cho sự kiện "Khi chạm" (xe: GPIO13 đang là nút Dừng); loa cho CyberBrick; encoder/hiệu chỉnh "1 ô" cho xe motor DC.
- [ ] Góc vẫy / vị trí servo trái-giữa-phải, tốc độ motor 3 mức (% ) – đo trên mô hình thật.
- [ ] Cách truyền âm bé tự ghi (phát trên iPad hay gửi xuống thiết bị).
- [ ] Giới hạn thời gian an toàn cho "lặp mãi"; quy tắc nhiều chuỗi chạy song song cùng cổng.
- [ ] Thử với bé 5–6 tuổi: mức 1 có nên có Lặp không (khung LEGO CS&AI: vòng lặp từ lớp 3; ScratchJr K + mockup m3 có).
