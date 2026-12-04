# Phần mềm LEGO Education cho trẻ 4–8 tuổi và cách app dẫn bài học

Ngày tra: 2026-12-04. Nền đã có (không lặp lại): bảng nhóm khối WeDo/SPIKE/ScratchJr/Coding Express/CS&AI trong
`maker/block-coding-car/docs/lego-edu-coding-blocks-research.md` (mục 0, 1.1, 1.2, 1.9, 1.10).
**Sở hữu trí tuệ:** chỉ học cấu trúc bài + sư phạm; STLab không dùng nhân vật (Maria, Sofie…), hình, icon, tên sản phẩm LEGO.

## 1. App nào còn dùng (2026), phần cứng nào, nền tảng, kết nối, trạng thái ngừng

### Takeaway
Năm 2026 LEGO Education đang thay cả dòng: SPIKE (Essential + Prime) ngừng bán trực tiếp từ 30/6/2026, app SPIKE còn hỗ trợ tới
30/6/2031; thay bằng **LEGO Education Computer Science & AI** (app **Coding Canvas**, web + iPad, không đăng nhập) và
**LEGO Education Science** (K–8, có thể chạy không màn hình). WeDo 2.0 và Coding Express đều là sản phẩm "retired".

### Cited Findings
**SPIKE App (SPIKE Essential 45345 + SPIKE Prime 45678) – ĐANG NGỪNG**
- Sau 30/6/2026 LEGO Education kết thúc bán trực tiếp danh mục SPIKE; không thêm tính năng mới sau ngày này; đại lý bán tới hết hàng — [LEGO Education – SPIKE update 2026](https://education.lego.com/spike-update-2026)
- Linh kiện thay thế tới 30/6/2028; app SPIKE được sửa lỗi/cập nhật cho macOS, Windows, Chromebook, Android, iOS tới **30/6/2031**, sau đó vẫn online nhưng không cập nhật — [SPIKE update 2026](https://education.lego.com/spike-update-2026)
- Toàn bộ giáo trình SPIKE còn trên LEGOeducation.com/lessons và trong app tới 30/6/2031; dự án lưu cục bộ (iOS/Android trong "My programs"; bản web phải tự tải về) — [SPIKE update 2026](https://education.lego.com/spike-update-2026)
- Sản phẩm thay thế LEGO gợi ý: LEGO Education Science (khoa học) và Computer Science & AI (tin học/AI); FIRST LEGO League dùng SPIKE được tới mùa 2027–2028 — [SPIKE update 2026](https://education.lego.com/spike-update-2026)
- Yêu cầu máy SPIKE Essential: iPad Air 2/iPad Mini 4 trở lên, iOS 13+; Android tablet ≥ 8", 3 GB RAM, 3 GB trống; Chromebook chạy app Android (Android 7.0+, cần Google Play); Bluetooth 4.0+ ghi cho ChromeOS/Windows; cần Internet để tải cập nhật/nội dung trong app, tài liệu giáo viên, một số tính năng (vd thời tiết trực tiếp) — [SPIKE Essential system requirements](https://education.lego.com/en-us/product-resources/45345-spike-essential-resource-page/downloads/system-requirements)
- Cấu hình Chromebook khuyến nghị: Celeron 2955U 1,40 GHz, 4 GB RAM, 3 GB lưu trữ, Bluetooth 4.0+ — [LEGO help: SPIKE on Chromebook](https://www.lego.com/en-us/service/help-topics/article/tips-for-installing-the-lego-education-spike-prime-app-on-a-chromebook)
- Kết nối hub qua **Bluetooth**: mở dự án → bấm biểu tượng Hub trên Programming Canvas → giữ nút giữa hub để bật → bấm nút Bluetooth → chọn "LEGO Hub" trong danh sách → Connect; kết nối xong hub phát tiếng; trên iOS hub có thể hiện là "Toy" — [SPIKE Essential – Start here: play (student)](https://education.lego.com/en-us/teacher-resources/lego-education-spike-essential/start-here/lego-education-spike-essential-start-here-play-student/)

**LEGO Education Computer Science & AI + Coding Canvas – MỚI 2026**
- Công bố 1/2026; 3 bộ theo cấp: K–2 (45520), 3–5 (45521), 6–8 (45522); hộp gồm gạch, "interactive hardware", connection card, cáp sạc, hướng dẫn lắp; giá từ 339,95 USD/bộ; giao hàng từ 4/2026 — [LEGO press release 1/2026](https://www.lego.com/en-us/aboutus/news/2026/january/lego-education-cs-ai)
- Mâu thuẫn ngày bán: trang 45520 (K–2) và bundle K–2 ghi "Pre-order. Shipping September 2026", trong khi 45521 ghi "Available now" — [45520](https://education.lego.com/en-us/products/lego-education-computer-science-and-ai/45520/); [45521](https://education.lego.com/en-us/products/lego-education-computer-science-and-ai/45521/)
- Bộ K–2 (45520): 276 gạch, **1 single motor + 1 color sensor**, 1 connection card, 1 cáp USB; bundle lớp = 6 bộ + 2 bộ sạc + 8 connection card — [45520](https://education.lego.com/en-us/products/lego-education-computer-science-and-ai/45520/)
- Coding Canvas: khối kéo thả dạng **chữ hoặc icon**, chạy trên trình duyệt hoặc app iPad; bảng khối + code khởi đầu riêng cho từng bài; có gói Python cho mức cao; không cần đăng nhập học sinh, dữ liệu lưu cục bộ — [CS&AI landing](https://education.lego.com/en-us/lego-education-computer-science-and-ai); [press release](https://www.lego.com/en-us/aboutus/news/2026/january/lego-education-cs-ai)
- Trang 45520 ghi Coding Canvas "works offline once installed" — [45520](https://education.lego.com/en-us/products/lego-education-computer-science-and-ai/45520/)
- App Store: Coding Canvas miễn phí, chỉ iPad, iPadOS 17.6+, 122,3 MB, 17 ngôn ngữ, "K–8"; nối không dây với phần cứng LEGO Education tương thích; v1.0.0 (25/3), **v1.1.0 (31/8) thêm icon blocks**, v1.3.0 (23/10); 4 đánh giá TB 3,5/5, có người phàn nàn lỗi bỏ dòng code, nhận dạng tư thế (pose) lỗi — [App Store: Coding Canvas](https://apps.apple.com/us/app/id6759788923)
- Phần cứng hệ mới dùng **Bluetooth Low Energy 4.2**, sạc USB-C (Double Motor 45651); Controller 45652 nối với motor để chơi trực tiếp hoặc nối laptop/tablet để lập trình, dùng làm điều khiển từ xa hoặc cảm biến kích hoạt trong model — [Double Motor 45651](https://education.lego.com/en-us/products/lego-education-double-motor/45651/); [Controller 45652](https://education.lego.com/en-us/products/lego-education-controller/45652/)

**LEGO Education Science (K–8) – MỚI 2025**
- Công bố 1/2025, giao từ 8/2025 — [LEGO press release 1/2025](https://lego.com/en-us/aboutus/news/2025/january/lego-education-science)
- Bộ K–2 (45620): 278 gạch, 3 hướng dẫn lắp, 1 double motor, cáp USB; 40 bài chuẩn NGSS (Life/Physical/Earth & Space Science, Engineering Design); bài mẫu "Beach House Builder" nhóm 4, 45 phút — [Science K–2 45620](https://www.education.lego.com/en-us/products/lego-education-science/45620/)
- Controller "pairs … via a connection card, removing the need for wires, screens, or coding", chạy tới 90 phút/lần sạc — (bên thứ ba) [Teaching.com.au](https://www.teaching.com.au/product/lego-education-controller)
- Education Week: bài Science không phải giáo trình đầy đủ, chưa được đánh giá độc lập — (bên thứ ba) [EdWeek 1/2025](https://www.edweek.org/teaching-learning/legos-latest-offering-the-building-blocks-of-science-lessons/2025/01)

**WeDo 2.0 – RETIRED**
- Nằm trong danh mục "retired products" — [LEGO Education retired products](https://www.education.lego.com/en-us/downloads/retiredproducts/); [WeDo FAQ (retired)](https://education.lego.com/en-us/product-resources/retired-products/wedo/faqs-troubleshooting)
- Trang App Store (theo kết quả tìm kiếm) ghi app "will continue to be available until July 31st, 2026" — [App Store: WeDo 2.0](https://apps.apple.com/us/app/id1011085891). Khi tải ngày 2026-12-04 trang này trả **HTTP 404** → có thể đã gỡ khỏi App Store (TODO xác nhận; chưa kiểm Google Play/Windows).
- Năm 2024 LEGO từng gia hạn app WeDo 2.0/EV3 trên store "tới ít nhất 8/2024" — (bên thứ ba) [Spectrum Educational blog](https://spectrumed.ca/en/blog/update-legor-mindstormsr-education-ev3-legor-education-wedo-2-0-apps.html)
- LEGO có trang chuyển đổi WeDo → SPIKE Essential (lớp 1–5) — [WeDo to SPIKE Essential](https://education.lego.com/wedo-to-spike-essential)

**Coding Express (DUPLO 45025) – RETIRED, app vẫn tải được**
- Bộ 45025 ghi "Retired" trên store LEGO; nằm trong danh mục retired — [LEGO store 45025](https://lego.com/en-us/product/coding-express-45025); [retired products](https://www.education.lego.com/en-us/downloads/retiredproducts/)
- App miễn phí, dùng để lập trình bộ Coding Express (bán riêng); 4 khu hoạt động: Journeys (biển báo, trình tự, dự đoán), Music (trình tự, lặp, sáng tác giai điệu), Math (đo, ước lượng khoảng cách, nhận số), cảm xúc–xã hội (cảm xúc nhân vật, hệ quả hành động); listing ghi còn tải được tới **31/7/2030**; bản mới nhất 1.3.1 — [App Store: Coding Express](https://apps.apple.com/us/app/id1419604286) (nội dung qua kết quả tìm kiếm; tải trực tiếp bị HTTP 429)
- Tàu Push & Go có đèn, âm thanh, motor, cảm biến màu; 5 gạch hành động màu + 2 ghi đường ray — [Coding Express product page](https://education.lego.com/en-gb/products/coding-express-by-lego-education/45025)

### Inferences
- Với STLab (thiết kế mới cho mẫu giáo), mẫu tham chiếu "sống" nhất là Coding Canvas (icon + chữ, không đăng nhập, lưu cục bộ, 1 máy/4 bé) và SPIKE Essential (cấu trúc bài đầy đủ nhất, còn tài liệu tới 2031).
- Xu hướng LEGO 2025–2026: phần cứng **chạy được không cần màn hình** (connection card ghép motor–controller) + app chỉ dùng khi bài cần code → hợp với cách STLab cho bé chơi thẻ giấy trước, app sau.

### Gaps
- TODO: phần cứng CS&AI K–2 nối Coding Canvas bằng gì (BLE hay USB) – trang 45520 và press release không ghi; chỉ biết motor/controller hệ mới là BLE 4.2.
- TODO: Coding Canvas có app Android/Windows riêng không – các trang chỉ nêu web + iPad (bản web chạy trên Chromebook/Windows là suy luận).
- TODO: LEGO Education Science có app riêng không – không tìm thấy nguồn chính hãng nói rõ.
- TODO: BricQ Motion (Essential/Prime) – không kiểm được trong lần tra này; trong trí nhớ là bộ không có điện/app nhưng **chưa có nguồn**.
- TODO: WeDo 2.0 app trên Google Play/Windows/Chromebook còn không sau 31/7/2026.
- TODO: Coding Express kết nối app–tàu bằng Bluetooth? (không nguồn nào trong lần tra ghi rõ).

## 2. Trong app SPIKE (nhất là Essential): unit và lesson trình bày ra sao, giáo viên thấy gì, hỗ trợ trẻ chưa biết đọc

### Takeaway
SPIKE Essential gói bài thành **unit theo chủ đề có nhân vật/câu chuyện**, mỗi bài = câu chuyện mở → **Challenge 1 (lắp + code theo hướng dẫn)** → **Challenge 2 (sửa code cho tốt hơn)** → thảo luận → dọn dẹp, theo khung 5E; app có gợi ý (hints), palette rút gọn mở rộng bằng "Show full palette", tutorial motor/cảm biến trong menu Start. Giáo án, rubric, checklist nằm trên web, không trong app.

### Cited Findings
- 5 unit chủ đề SPIKE Essential: Great Adventures, Amazing Amusement Park, Happy Traveler, Crazy Carnival Games, Quirky Creations; bài khó dần trong unit, kết thúc bằng 1 dự án mở; mọi bài theo 5E (Engage–Explore–Explain–Elaborate–Evaluate, "constructivist"); 30 hướng dẫn lắp đánh số U1L1… — [SPIKE Essential themed units](https://education.lego.com/en-us/teacher-resources/lego-education-spike-essential/lesson-planning/lego-education-spike-essential-lesson-planning-themed-units/)
- Ví dụ bài **Boat Trip** (Great Adventures, bài 1/7): lớp 1–5, 30–45 phút, mức Beginner; 1 bộ + 1 máy cho mỗi cặp/nhóm (2 bé chung 1 bộ); giáo viên chuẩn bị bằng cách **xem trước bài trong SPIKE app**, dạy trước từ vựng (challenge, change, program, push, robot) — [Boat Trip lesson](https://education.lego.com/lessons/spikeessential-great-adventures/spikeessential-boat-trip)
- Diễn tiến Boat Trip: Engage cả lớp 5 phút (hỏi "làm gì trước, làm gì sau", giới thiệu 2 nhân vật + thử thách) → Explore nhóm nhỏ 30 phút trong app (Challenge 1: lắp và thử chương trình đẩy thuyền; Challenge 2: đổi chương trình cho robot chạy tốt hơn; phát bản đồ để thử khối và vạch lộ trình; dùng **hints trong app** khi kẹt) → Explain 5 phút → phần "Build" 5 phút (bàn về việc làm đúng thứ tự, dọn chỗ) → Evaluate liên tục bằng câu hỏi — [Boat Trip lesson](https://education.lego.com/lessons/spikeessential-great-adventures/spikeessential-boat-trip)
- Hỗ trợ trẻ đọc kém trong bài: giáo viên **đọc to câu chuyện và hướng dẫn trong app**, rút bài chỉ còn Challenge 1; nâng cao: tìm cách khác, bật "Show full palette" để có thêm khối — [Boat Trip lesson](https://education.lego.com/lessons/spikeessential-great-adventures/spikeessential-boat-trip)
- App có tutorial motor & cảm biến ở mục **Start** trên menu cạnh; học sinh dùng app để được dẫn qua thử thách đầu tiên; có bài "sửa chương trình có sẵn bị lỗi" (Spinning Ferris Wheel) — [SPIKE Essential – Start here: play](https://education.lego.com/en-us/teacher-resources/lego-education-spike-essential/start-here/lego-education-spike-essential-start-here-play-student/)
- Hướng dẫn lắp cũng có bản **PDF tải về** theo từng bài (Boat Trip, Arctic Ride, Cave Car, Animal Alarm…) — [SPIKE Essential building instructions](https://education.lego.com/en-us/product-resources/45345-spike-essential-resource-page/downloads/building-instructions)
- Một số bài (FIRST LEGO League Explore, Your School Creation) **không có hướng dẫn lắp** – bé tự thiết kế, xem lại bài trước nếu cần — [Your School Creation](https://education.lego.com/en-us/lessons/spikeessential-quirky-creations/spikeessential-your-school-creation/); [FLL Explore lesson 2](https://education.lego.com/en-us/lessons/spikeessential-first-lego-league-explore/spikeessential-explore-lesson-2)
- Bài dài hơn (vd Protect the Environment, lớp 5, 45–90 phút) chia Part A 45 phút (Engage/Explore/Explain) + Elaborate; bài FLL Explore ghi Evaluate "as needed" — [Protect the Environment](https://education.lego.com/en-us/lessons/spikeessential-science-we-cannot-see/spikeessential-protect-environment); [FLL Explore lesson 2](https://education.lego.com/en-us/lessons/spikeessential-first-lego-league-explore/spikeessential-explore-lesson-2)
- Đánh giá trong bài Boat Trip: checklist quan sát 3 mức (cần hỗ trợ / tự làm / hướng dẫn được bạn); **tự đánh giá bằng chọn gạch màu** (vàng/xanh dương/xanh lá ứng 3 mức "tôi nghĩ tôi làm được… / tôi làm được… / tôi làm được và giúp bạn"); nhận xét bạn bằng câu mẫu; rubric SPIKE Essential chung — [Boat Trip lesson](https://education.lego.com/lessons/spikeessential-great-adventures/spikeessential-boat-trip)
- Mở rộng môn Văn (CCSS W.1.3): viết truyện về chuyến đi; trang có link hướng dẫn lắp in, tiểu sử nhân vật, rubric — [Boat Trip lesson](https://education.lego.com/lessons/spikeessential-great-adventures/spikeessential-boat-trip)

### Inferences
- Mô hình màn bài của SPIKE Essential suy ra từ giáo án: **Câu chuyện (nhân vật + vấn đề) → Lắp → Code theo mẫu → Thử → Sửa/cải tiến → Chia sẻ**; "Challenge 2 = sửa cho tốt hơn" là bước nâng nhẹ, dễ chép cấu trúc cho STLab.
- Tự đánh giá bằng gạch màu là cách hợp với bé chưa biết chữ — STLab có thể dùng 3 mặt cười/3 màu gạch STLab.
- Không thấy "teacher dashboard" lớp học trong SPIKE app: vai trò giáo viên nằm ở giáo án web + đọc to + quan sát.

### Gaps
- TODO: ảnh/mô tả chính thức từng màn trong app SPIKE (màn unit, màn lesson, build step, có audio đọc to không, có hoạt hình không) – trang công khai không chụp màn app; cần mở app thật trên iPad.
- TODO: app SPIKE có chế độ giáo viên/quản lý lớp không – không thấy nguồn.
- TODO: Coding Canvas trình bày bài ra sao trong app (lesson PIN mở bài + bảng khối riêng; chi tiết màn chưa có nguồn).

## 3. Tài liệu giáo viên đi kèm và nơi để

### Takeaway
Hệ cũ (SPIKE/WeDo/Coding Express): giáo án mở trên **education.lego.com/lessons** (5E, thời lượng, checklist, rubric, chuẩn CCSS/NGSS) + PDF lắp. Hệ mới (Science, CS&AI): **Teacher Portal** miễn phí với slide trình chiếu cho học sinh, facilitation notes, getting-started, rubric.

### Cited Findings
- Giáo trình SPIKE ở LEGOeducation.com/lessons và trong app tới 30/6/2031 — [SPIKE update 2026](https://education.lego.com/spike-update-2026)
- Giáo án SPIKE gắn chuẩn (vd CCSS.ELA-LITERACY.W.1.3), có rubric SPIKE Essential, checklist quan sát, PDF lắp, tiểu sử nhân vật — [Boat Trip lesson](https://education.lego.com/lessons/spikeessential-great-adventures/spikeessential-boat-trip)
- Coding Express có bài học mầm non trên thư viện bài (vd "Train Sound") — [Coding Express lesson: Train Sound](https://education.lego.com/en-us/lessons/preschool-coding-express/train-sound/)
- CS&AI: Teacher Portal miễn phí, không giới hạn: getting-started, facilitation notes, slide lớp, bài theo chuẩn; bài 45 phút; **lesson PIN** để học sinh tìm bài + code khởi đầu — [CS&AI landing](https://education.lego.com/en-us/lego-education-computer-science-and-ai); [press release](https://www.lego.com/en-us/aboutus/news/2026/january/lego-education-cs-ai)
- CS&AI K–2: **30 bài / 6 unit (Basics, Hardware, Events, Sequences, Loops, AI & Data), mỗi unit 4 bài + 1 design challenge**; có bài không màn hình; bài dùng app cần 1 máy / nhóm 4 bé; giáo viên cần máy có Internet + máy chiếu — [45520](https://education.lego.com/en-us/products/lego-education-computer-science-and-ai/45520/)
- Science: Teacher Portal có slide trình chiếu cho học sinh, facilitation notes theo 5E, getting-started, thư viện tài nguyên, **evaluation rubrics** — [Science K–2 45620](https://www.education.lego.com/en-us/products/lego-education-science/45620/)

### Inferences
- LEGO chuyển từ "bài nằm trong app" (SPIKE) sang "giáo viên chiếu slide từ portal + học sinh nhập PIN vào app" (CS&AI) — giảm việc trẻ tự đọc trong app; hợp với lớp mẫu giáo STLab (cô điều khiển màn lớn, bé chỉ thao tác khối).

### Gaps
- TODO: nội dung cụ thể Teacher Portal CS&AI (cần tài khoản giáo viên); rubric CS&AI có hay không.
- TODO: bản đồ chuẩn (standards mapping) cho CS&AI K–2 – trang chỉ ghi "standards-aligned" (CSTA?) chưa thấy tài liệu.

## 4. Nguyên tắc thiết kế LEGO nêu cho trẻ nhỏ và tuổi theo sản phẩm

### Takeaway
LEGO lặp lại: **hands-on, cộng tác nhóm (nhóm 2–4), 5E**, khó dần trong unit và kết bằng dự án mở; hệ mới thêm UDL, "screen-free trước", AI literacy. Tuổi/cấp: Coding Express PreK–K/Reception–Year 1; SPIKE Essential lớp 1–5; CS&AI K–2/3–5/6–8; Science K–2 trở lên.

### Cited Findings
- SPIKE Essential: 5E "reflects constructivist theory"; bài khó dần, kết bằng dự án mở để bé thể hiện sáng tạo — [SPIKE Essential themed units](https://education.lego.com/en-us/teacher-resources/lego-education-spike-essential/lesson-planning/lego-education-spike-essential-lesson-planning-themed-units/)
- Boat Trip là lớp 1–5, 30–45 phút — [Boat Trip lesson](https://education.lego.com/lessons/spikeessential-great-adventures/spikeessential-boat-trip); trang chuyển đổi ghi SPIKE Essential "Grades 1-5" — [WeDo to SPIKE Essential](https://education.lego.com/wedo-to-spike-essential)
- CS&AI: hands-on, có giàn giáo (scaffolded), gắn đời sống học sinh, dựa trên hỏi–khám phá; "collaboration at the heart of every experience"; chứng nhận UDL; tiến trình khái niệm Basics → Hardware → Events → Sequences → Loops → Conditionals → Variables → Functions → AI & Data theo cấp — [CS&AI landing](https://education.lego.com/en-us/lego-education-computer-science-and-ai)
- CS&AI: nhóm 4 học sinh; nền tảng "child safety, privacy, and well-being" — [press release](https://www.lego.com/en-us/aboutus/news/2026/january/lego-education-cs-ai)
- Science: bài theo 5E, nhóm tới 4 bé, 45 phút — [Science K–2 45620](https://www.education.lego.com/en-us/products/lego-education-science/45620/)
- Coding Express: trang UK xếp "Reception-Year 1"; app gồm cả khu cảm xúc–xã hội — [Coding Express (UK)](https://education.lego.com/en-gb/products/coding-express-by-lego-education/45025); [App Store: Coding Express](https://apps.apple.com/us/app/id1419604286)
- Coding Canvas App Store ghi tuổi 4+ (xếp hạng store, không phải độ tuổi sư phạm) — [App Store: Coding Canvas](https://apps.apple.com/us/app/id6759788923)

### Inferences
- Khung bài STLab cho bé 5–6 tuổi có thể theo: **Kể chuyện (Engage) → Lắp + chạy mẫu (Explore) → Nói lại (Explain) → Đổi/cải tiến (Elaborate) → Tự đánh giá bằng màu (Evaluate)**, nhóm 2–4 bé, 1 máy tính bảng/nhóm, 30–45 phút; trước đó có bài không màn hình (thẻ giấy).
- LEGO không còn sản phẩm hiện hành riêng cho PreK có app (Coding Express đã retired) → khoảng trống mà bản mẫu giáo STLab nhắm tới.

### Gaps
- TODO: LEGO có tên gọi chính thức "4C" (Connect–Construct–Contemplate–Continue, dùng ở WeDo/Early Simple Machines cũ) cho dòng hiện hành không – lần tra này chỉ thấy 5E; chưa kiểm nguồn 4C.
- TODO: độ tuổi chính thức (năm tuổi) của CS&AI K–2 – trang chỉ ghi cấp lớp.
