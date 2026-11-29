# Nguyên tắc UI cảm ứng cho trẻ 2–5 tuổi (áp dụng màn 2,8" 320×240 điện trở, Cú Bông)

Ghi chú nghiên cứu, 2026-11-29. Nguồn ưu tiên: bài bình duyệt (IJHCS, IDC, CHI) và guideline chính thức (Sesame Workshop, Google, Apple, NN/g). Chỗ nào chỉ là trích dẫn thứ cấp hoặc suy luận đều ghi rõ.

## 1. Kích thước nút tối thiểu, khoảng cách, cử chỉ theo tuổi (2–3 so với 4–5)

### Takeaway
Con số có nguồn rõ nhất là **≥ 20 × 20 mm** cho trẻ nhỏ (NN/g), gấp 4 lần mức 10 × 10 mm cho người lớn. Trẻ 2–3 tuổi làm **tap và kéo (drag)** được khoảng 90 % số lần thử. **Double-tap và long-press** chỉ đạt khoảng 40–60 %, vì vậy không dùng hai cử chỉ này cho hành động của bé.

### Cited Findings
- NN/g khuyến nghị nút "at least 2cm × 2cm touch targets for young children", tức 4 lần mức 1 × 1 cm cho người lớn. Trẻ dưới 5 tuổi cần "very simple physical interactions". Nút đóng quảng cáo rộng 5 mm làm trẻ thất bại và bỏ app. Bài không đưa con số khoảng cách giữa các nút. — [NN/g, Physical Development and UX for children](https://www.nngroup.com/articles/children-ux-physical-development/)
- Mức nền cho người lớn: Apple ≥ 44 × 44 pt ([Apple design tips](https://developer.apple.com/design/tips)). Android ≥ 48 × 48 dp (khoảng 9 mm) và cách nhau ≥ 8 dp ([Google Accessibility – Touch target size](https://support.google.com/accessibility/android/answer/7101858?authuser=0)). Google Building for Kids chỉ nói nút phải "big enough so kids still developing their motor skills can easily interact", không cho số. — [Google, Designing engaging apps](https://developers.google.com/building-for-kids/designing-engaging-apps)
- Nacher et al. 2015 (IJHCS 73:37–51) thử 32 trẻ 24–38 tháng trên tablet 10". Tap, drag, phóng to/thu nhỏ hai ngón và xoay một ngón đều đạt **khoảng 90 %**. Double-tap, long-press và xoay hai ngón khó nhất, đạt **40–60 %**. Ngưỡng hệ thống dùng trong thí nghiệm: double-tap là 2 lần chạm **< 300 ms**, long-press là giữ **≥ 500 ms** (mặc định Android). — [Nacher et al., Multi-touch gestures for pre-kindergarten children, IJHCS 2015 (bản tác giả)](https://riunet.upv.es/bitstream/handle/10251/64752/IJHCS-Nacher.pdf?sequence=2)
- Cùng nghiên cứu, phần quan sát định tính:
  - Khi long-press, trẻ không giữ ngón yên mà "performed a drag around the entry point". Hệ thống hiểu nhầm thành drag nên không bao giờ nhận ra long-press.
  - Khi double-tap, trẻ không chạm lần 2 đủ nhanh. Có trẻ tap liên tục không dừng ở 2 lần rồi bực vì không được thưởng, do không biết đếm hoặc không kìm được động tác.
  - Thời gian hoàn thành phụ thuộc tuổi: nhóm 31–38 tháng nhanh hơn nhóm 24–30 tháng ở double-tap và drag. Tỷ lệ thành công không khác biệt có ý nghĩa giữa hai nhóm tuổi.
  - Hướng dẫn thiết kế rút ra: DG1 vùng đích rộng ở pha kết thúc, DG2 lọc sự kiện nhiễu ở pha bắt đầu, DG3 ngưỡng thời gian thích nghi theo tốc độ chậm nhất của trẻ.
  — [Nacher et al. 2015](https://riunet.upv.es/bitstream/handle/10251/64752/IJHCS-Nacher.pdf?sequence=2)
- Sesame Workshop 2012, tổng hợp từ hơn 50 nghiên cứu nội bộ, không phải bài bình duyệt:
  - Tap là "most intuitive and foundational".
  - Swipe và drag dùng được nhưng trẻ khó giữ ngón trên màn liên tục, nên chấp nhận hoàn thành một phần.
  - Slider ít quen.
  - Pinch, multi-touch, flick và double-tap nằm trong nhóm "least intuitive".
  - Double-tap: trẻ tưởng app không phản hồi. Chỉ nên dùng double-tap để **chặn bé vô tình rời hoạt động hoặc vào phần phụ huynh**.
  — [Sesame Workshop, Best Practices: Designing Touch Tablet Experiences for Preschoolers (PDF)](https://joanganzcooneycenter.org/wp-content/uploads/2020/02/SesameWorkshop-2012.pdf)
- Google Building for Kids: tránh "multi-finger, double-tap, pinch gestures" trừ khi app dành cho trẻ lớn hơn hoặc cử chỉ đó là bắt buộc. — [Google](https://developers.google.com/building-for-kids/designing-engaging-apps)
- NN/g: trẻ khó kéo, nhất là kéo xa và kéo chính xác qua "đường hầm". Nên cho phép 2 cách làm cùng một việc, ví dụ kéo hoặc tap vào đích. — [NN/g](https://www.nngroup.com/articles/children-ux-physical-development/)
- Nghiên cứu MTAGIC (Anthony et al., ĐH Florida/UMBC), **trẻ lớn hơn, không phải mầm non**, trích qua slide:
  - Tỷ lệ chạm trượt tăng gấp đôi với nút sát mép có viền đệm. 99 % lần trượt rơi vào khe quanh nút.
  - "Holdover" là lần chạm bị bỏ qua vì rơi vào vùng của nút vừa bấm trước đó. 96 % holdover đến từ trẻ em, 81 % xảy ra ở nút nhỏ nhất.
  — [Anthony et al. ITS 2012 talk (slideshare)](https://fr.slideshare.net/umbcinfosystems/anthony-etalits2012talk). Tổng quan 5 năm, 120 trẻ: [Anthony et al. IJHCS 2019 preprint](https://init.cise.ufl.edu/wp-content/uploads/sites/378/2019/03/anthony-et-al-IJHCS2019-MTAGIC-final-preprint.pdf) (không tải được toàn văn).
- Vatavu et al. 2015 (IJHCS 74:54–76), trẻ 3–6 tuổi, theo trích dẫn thứ cấp: trẻ làm tốt tap, double-tap và kéo-thả một tay, và tiến bộ theo tuổi. Người lớn vẫn thành công hơn khoảng 30 %. Mâu thuẫn một phần với Nacher về double-tap; có thể do nhóm tuổi lớn hơn (3–6 so với 2–3). **Chưa đọc được toàn văn.** — [trích qua Springer chapter](https://rd.springer.com/chapter/10.1007/978-3-319-22668-2_42)

### Inferences
- Quy đổi ra pixel: màn 2,8" tỷ lệ 4:3 có vùng hiển thị danh nghĩa khoảng 56,9 × 42,7 mm, tức **khoảng 5,6 px/mm**.
  - 20 mm ≈ 112 px, 15 mm ≈ 84 px, 10 mm ≈ 56 px.
  - Ở mức 20 mm, màn 320×240 chỉ chứa khoảng **2 hàng × 2–3 cột** nút, tức tối đa 4–6 nút nếu khe giữa các nút rất nhỏ.
  - TODO: đo vùng active thật của module (datasheet ILI9341 2,8" thường ghi khoảng 57,6 × 43,2 mm) và vùng cảm ứng XPT2046 sau calibrate.
- Khuyến nghị cho Cú Bông:
  - Nút của bé **≥ 20 mm** (khoảng 110 px), tối đa **4 nút/màn**.
  - Khe giữa các nút ≥ 3–5 mm. Đây là ước lượng; không tìm được con số có nguồn cho trẻ.
  - Vùng nhận chạm có thể rộng hơn hình vẽ để bù trượt (bài học từ "gutter" của MTAGIC).
- Cử chỉ của bé: **chỉ dùng tap**. Có thể thêm swipe hoặc drag ngắn, nhưng phải có nút tap thay thế. Không dùng double-tap hay long-press cho hành động của bé. Chính vì bé làm long-press kém, "giữ 2 s" lại phù hợp làm **cổng phụ huynh**.

### Gaps
- Không tìm được nghiên cứu nào đưa khoảng cách tối thiểu giữa nút (mm) cho trẻ 2–5 tuổi.
- Chưa đọc toàn văn Vatavu 2015 và Anthony 2019 nên thiếu bảng tỷ lệ trượt theo kích thước nút (mm) và theo tuổi.
- Mọi nghiên cứu đều làm trên tablet 7–10" cầm tay hoặc đặt bàn. Không có dữ liệu cho màn khoảng 3" gắn trên đồ chơi.

## 2. Phản hồi (thời điểm, đúng/sai), chống tap lặp, chạm lòng bàn tay

### Takeaway
Ghi nhận chạm **ngay khi chạm xuống (touch-down)**, không đợi nhấc ngón. Phản hồi bằng âm thanh kèm hình ngay lập tức. Khi bé trả lời sai, gợi ý tăng dần qua 3 mức. Trẻ hay bấm mạnh, giữ lâu và bấm liên tiếp cho đến khi thấy phản hồi, nên cần chống lặp và lọc chạm nhiều điểm.

### Cited Findings
- Sesame Workshop, các điểm về phản hồi:
  - "Children tend to tap the screen too hard, long, or multiple times … until they see evidence that their interaction has registered. We recommend programming input registration upon touch rather than on lift."
  - "Children expect immediate feedback from their touch. Sound effects are an effective way to communicate input registration."
  - Trẻ chạm nhiều điểm ngoài ý muốn, và độ khéo tay khác nhau rất nhiều giữa 2, 3 và 4 tuổi.
  - Thao tác có hậu quả lớn (ví dụ xóa) cần một lớp xác nhận có mã màu: dấu tick xanh và X đỏ.
  — [Sesame Workshop 2012](https://joanganzcooneycenter.org/wp-content/uploads/2020/02/SesameWorkshop-2012.pdf)
- Sesame Workshop, xử lý câu trả lời sai qua 3 mức:
  - Lần 1: báo sai và động viên ("That's not it. Try again!").
  - Lần 2: nhắc lại mục tiêu và gợi ý.
  - Lần 3: gợi ý và **highlight đáp án đúng**, lặp lại cho tới khi bé chọn đúng. Nếu bé loay hoay quá lâu có thể cho đi tiếp.
  - Khi đúng: thưởng bằng âm thanh (ding-ding) kèm animation, có nhắc nội dung ("Nice job choosing the letter A!").
  — [Sesame 2012](https://joanganzcooneycenter.org/wp-content/uploads/2020/02/SesameWorkshop-2012.pdf)
- Google Building for Kids: phản hồi kết hợp âm thanh, hình và chữ. Khi sai, dùng gợi ý hình mạnh (mũi tên, highlight, nhấp nháy) thay vì chữ. Không chỉ dựa vào âm thanh, vì trẻ có thể không biết bật tiếng. — [Google](https://developers.google.com/building-for-kids/designing-engaging-apps)
- NN/g: một game làm rau "biến mất" khi kéo lệch chút xíu, bắt chơi lại từ đầu. Trẻ 5 tuổi thấy game "unforgiving". — [NN/g](https://www.nngroup.com/articles/children-ux-physical-development/)
- Độ trễ cảm nhận được, **nghiên cứu trên người lớn**: Jota et al. (CHI 2013, GI 2014) cho thấy độ trễ khi tap bắt đầu cảm nhận được từ khoảng **24 ms**. Ở pha "land-on", người dùng không phân biệt được 1 ms với 64 ms. Hiệu suất kéo giảm khi trễ trên khoảng 25 ms. Các con số này lấy qua trích dẫn thứ cấp, chưa đọc bài gốc. — [GI 2014 latency paper (U. Alberta)](https://webdocs.cs.ualberta.ca/%7Ewfb/publications/C-2014-GI-Latency.pdf)
- Nacher DG2: cần lọc các sự kiện nhiễu ở pha bắt đầu chạm, vì trẻ hay rê ngón lúc mới chạm xuống. — [Nacher 2015](https://riunet.upv.es/bitstream/handle/10251/64752/IJHCS-Nacher.pdf?sequence=2)

### Inferences
- Firmware:
  - Bắt sự kiện khi áp lực vượt ngưỡng (touch-down) **và** sau khi tọa độ ổn định, ví dụ trung bình 3–5 mẫu XPT2046. Ước lượng khoảng 20–40 ms, cần đo.
  - Trong khoảng **100 ms** phải có phản hồi hình (nút lún hoặc đổi màu) và tiếng "bíp" ngắn. Mốc 100 ms là mức "tức thì" kinh điển của HCI cho người lớn. Chưa tìm thấy số riêng cho trẻ, ghi TODO.
- Chống lặp: sau một lần tap hợp lệ, khóa riêng nút đó khoảng 300–500 ms, và bỏ qua lần chạm kế tiếp rơi vào vùng nút vừa bấm. Đây là ước lượng, vì nguồn chỉ mô tả hiện tượng (holdover, tap liên tục) chứ không cho số.
- Chạm lòng bàn tay: màn điện trở 4 dây **không hỗ trợ đa điểm**. Khi chạm 2 điểm, XPT2046 trả về tọa độ "trung bình" nằm giữa hai điểm, gây chạm ma. Nên loại các lần chạm có áp lực Z bất thường, hoặc có tọa độ nhảy lớn giữa các mẫu. Đây là suy luận từ nguyên lý màn điện trở; cần kiểm bằng log thật.
- Cú Bông chủ yếu điều khiển bằng giọng, nên tap của bé nên được xác nhận **bằng giọng cô** (ví dụ "Next song!") chứ không chỉ tiếng bíp. Cách này hợp với khuyến nghị Sesame về phản hồi gắn với nội dung.

### Gaps
- Không có số đo độ trễ phản hồi tối đa chấp nhận được cho trẻ 2–5 tuổi.
- Không tìm được nguồn bình duyệt cho thời gian debounce theo tuổi.

## 3. Ổn định màn hình, timeout, điều hướng cố định, nút phụ huynh

### Takeaway
Sesame Workshop khuyến nghị:
- Menu luôn hiện.
- Hình chỉ trông "bấm được" khi thật sự bấm được.
- Nút không đặt ở mép dưới, nơi trẻ tì cổ tay.
- Nhắc lại sau **3–5 s** không thao tác (truyện) hoặc **6–8 s** (game).

Lớp phụ huynh nên tách bằng cổng mà trẻ khó vượt qua: double-tap, giữ lâu, hoặc câu hỏi người lớn.

### Cited Findings
- Sesame Workshop, các điểm về bố cục và nhắc nhở:
  - "Time-Outs: … should occur after 3–5 seconds of inactivity for stories and 6–8 seconds for games". Ở đây time-out nghĩa là **lời nhắc việc nên làm tiếp**, không phải tắt màn.
  - "design for having a menu accessible at all times".
  - Trẻ cầm tablet ngang và tì cổ tay ở mép dưới, nên nút đặt ở mép dưới dễ bị chạm nhầm và "bump" bé ra khỏi hoạt động.
  - "Objects should only look touchable when they are touchable". Nên có highlight (thường màu vàng) sau nút đang hoạt động.
  - Dùng icon nhất quán, theo quy ước chuẩn.
  - Lời nhắc không thiết yếu nên cho phép ngắt ngang, vì trẻ sốt ruột với audio không ngắt được.
  - Câu lệnh đặt ở **cuối** câu ("To give Elmo a crayon, tap on the X!").
  - Thông tin cho người lớn đặt trong mục "Parents".
  — [Sesame 2012](https://joanganzcooneycenter.org/wp-content/uploads/2020/02/SesameWorkshop-2012.pdf)
- Hiniker et al. 2015 (IDC), 34 trẻ 2–5 tuổi:
  - Trẻ **dưới 3 tuổi chỉ làm theo hướng dẫn khi có người lớn làm mẫu**.
  - Từ 3 đến 3,5 tuổi trẻ tiến bộ nhanh, làm theo được audio trong app và demo trên màn.
  - Dùng **thay đổi trạng thái hình** (visual state change) để gợi cử chỉ **không hiệu quả** ở mọi độ tuổi trong khoảng này.
  — [sciweavers abstract](https://www.sciweavers.org/node/356413); [UW CHiLL Lab project page](https://depts.washington.edu/chilllab/?p=186)
- Theo trích dẫn thứ cấp, **không phải Hiniker**: một nghiên cứu năm 2020 trên trẻ 2–8 tuổi thấy trẻ 2–3 tuổi không theo được kỹ thuật gợi ý nào, và chỉ 27 % tap trúng chỗ định chạm. Chưa xác minh bài gốc. — [qua kết quả tìm kiếm, Frontiers in Psychology 2021](https://www.frontiersin.org/articles/10.3389/fpsyg.2021.564479)
- Google Building for Kids: điều hướng luôn hiện, dùng icon quen (home, back) và tránh nút chỉ có chữ. Phần cài đặt phụ huynh đặt sau một thử thách hoặc câu hỏi mà chỉ người lớn biết. — [Google](https://developers.google.com/building-for-kids/designing-engaging-apps)
- Apple App Store Kids category bắt buộc có parental gate: một nhiệm vụ mức người lớn (ví dụ bài toán) trước khi mua hàng hoặc mở link ra ngoài. — [Apple, Design safe and age-appropriate experiences](https://developer.apple.com/kids/)
- NN/g: gợi ý nội dung liên quan ngay tại chỗ (như Nick Jr.) tốt hơn bắt trẻ quay về trang chủ; trẻ 3–5 tuổi dùng ngay. Đặt nút nhỏ (đóng, X) cách xa vùng gây chuyển trang. — [NN/g](https://www.nngroup.com/articles/children-ux-physical-development/)

### Inferences
- Cú Bông cần **một bố cục cố định**: các nút luôn ở cùng vị trí, kể cả khi màn đổi nội dung (thẻ chữ, mắt cú). Lý do: trẻ dưới 3 tuổi học qua người lớn làm mẫu, nên vị trí cố định giúp phụ huynh dạy một lần là đủ. Hiniker cũng cho thấy hiệu ứng đổi trạng thái hình không đủ để dạy bé.
- Không để màn tự chuyển cảnh trong lúc bé đang nhìn hoặc đang chạm. Lời nhắc sau 6–8 s không thao tác nên do **giọng cô** đảm nhận; màn chỉ highlight nút cần bấm.
- Thiết bị đứng (con cú đặt bàn) ít bị tì cổ tay như tablet. Dù vậy nên tránh nút sát mép dưới, vì bé hay cầm hoặc ôm thân cú, và giữ khoảng 3–5 mm viền trống quanh màn. Đây là suy luận.
- Nút phụ huynh (ngủ hoặc tắt, cài đặt) **giữ 2 s ở góc**. Lựa chọn này nhất quán với dữ liệu: bé 2–3 tuổi chỉ làm long-press khoảng 40–60 % ngay cả với ngưỡng 500 ms, và hay rê ngón khi giữ. Ngưỡng 2 s kết hợp **yêu cầu ngón không rời vùng** sẽ chặn được phần lớn lần bấm nhầm.
  - Rủi ro: bé ấn giữ lì một chỗ vẫn có thể vượt cổng. Thêm vòng tiến trình hiện rõ thì bé có thể tò mò học được cách này.
  - Đánh đổi: bỏ vòng tiến trình thì phụ huynh khó biết đang giữ đúng chưa. Khuyến nghị dùng vòng tiến trình nhỏ, chỉ xuất hiện sau khoảng 0,5 s giữ.
  - Đây là suy luận; không có nguồn đo hiệu quả của cổng giữ 2 s.

### Gaps
- Không có nghiên cứu đo cổng "giữ N giây" so với bài toán hay double-tap ở trẻ 2–5 tuổi.
- Không tìm được nguồn về thời gian tự tắt màn (screen-off timeout) phù hợp cho thiết bị của trẻ. Con số 3–8 s của Sesame là thời điểm **nhắc**, không phải tắt màn.

## 4. Màn điện trở và lực ấn của trẻ

### Takeaway
Màn điện trở analog cần khoảng **50–100 g** lực kích hoạt (theo tài liệu sáng chế, không phải datasheet). Không tìm thấy số đo lực ấn ngón tay trẻ 2–5 tuổi. Sesame ghi nhận trẻ có xu hướng **ấn quá mạnh và quá lâu**, nên chạm quá nhẹ có lẽ ít là vấn đề hơn chạm ma và chạm nhiều điểm.

### Cited Findings
- Màn điện trở analog: "activation pressure … on the order of 50-100 grams". Cho ngón tay, lực kích hoạt nên < 80 g, tốt nhất < 55 g. Khoảng 30–55 g tránh được phần lớn chạm nhầm. Đây là tài liệu sáng chế, đối tượng người lớn. — [USPTO 8542196](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8542196); [USPTO 8790025](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8790025)
- Theo nghiên cứu IBM trích lại: lực trỏ ổn định của người lớn từ khoảng 2 g đến 225 g. — [Futek, Tactile force measurement](https://media.futek.com/docs/support/TACTILE_FORCE_MEASUREMENT.PDF)
- Trẻ "tap the screen too hard, long, or multiple times". — [Sesame 2012](https://joanganzcooneycenter.org/wp-content/uploads/2020/02/SesameWorkshop-2012.pdf)

### Inferences
- Ưu điểm của màn điện trở cho trẻ: không nhận chạm do lòng bàn tay ẩm hoặc lướt nhẹ, nên ít chạm nhầm hơn màn điện dung. Nhược điểm:
  - Không đa điểm, hai điểm chạm cho ra tọa độ sai.
  - Bề mặt film dễ trầy khi bé dùng móng tay hoặc vật cứng.
  - Bé gầy yếu hoặc 2 tuổi có thể ấn không đủ lực.
  - Cần đặt ngưỡng áp lực Z của XPT2046 thấp vừa đủ, rồi thử với bé thật. TODO: đo lực bằng cân bếp với vài bé.
- Không dùng bút stylus, vì dễ nuốt hoặc chọc mắt.

### Gaps
- Không có dữ liệu bình duyệt về lực ấn ngón tay trẻ 2–5 tuổi trên màn cảm ứng.
- Chưa có datasheet lực kích hoạt của film cảm ứng trên module 2,8" đang dùng (TODO).

## 5. Số nút/lựa chọn mỗi màn; icon hay chữ

### Takeaway
Không tìm được nghiên cứu cho con số "N nút/màn" ở tuổi 2–5. Các guideline thống nhất ba điểm: mục tiêu của mỗi màn phải hiển nhiên, dùng icon quen thay vì chữ (trẻ chưa biết đọc), và hướng dẫn bằng lời kèm hình.

### Cited Findings
- Sesame: "The necessary steps to achieve the gameplay goal should be immediately and intuitively obvious on each screen. The more fundamental the action, the more eye-catching". Trẻ mầm non chưa đọc được, nên phần Help dạng chữ vô ích; thay bằng lời thoại theo ngữ cảnh kèm hình. Icon phải nhất quán, mang tính đại diện và theo quy ước chuẩn. — [Sesame 2012](https://joanganzcooneycenter.org/wp-content/uploads/2020/02/SesameWorkshop-2012.pdf)
- Google: dùng icon quen (home, back arrow), tránh nút chỉ có chữ; trẻ dưới 5 tuổi phần lớn chưa đọc được. — [Google](https://developers.google.com/building-for-kids/designing-engaging-apps)
- Hiniker et al. (Hidden symbols): 44 % trong 94 app mầm non dùng ký hiệu tượng trưng để gợi ý; nghiên cứu xem trẻ 3–5 tuổi hiểu ký hiệu đến đâu. Chưa đọc toàn văn. — [Hiniker et al., Hidden Symbols (PDF)](https://faculty.washington.edu/alexisr/HiddenSymbols.pdf)
- Nghiên cứu "interface complexity" của Anthony et al. về ảnh hưởng của độ phức tạp giao diện tới thao tác chạm của trẻ. Chỉ thấy tiêu đề, chưa đọc nội dung. — [Characterizing How Interface Complexity Affects Children's Touchscreen Interactions](https://www.academia.edu/57068346/Characterizing_How_Interface_Complexity_Affects_Childrens_Touchscreen_Interactions)

### Inferences
- Với màn 2,8" và nút ≥ 20 mm, giới hạn vật lý là khoảng 4 nút. Khuyến nghị:
  - **2–3 nút cho bé** trên màn thường, và 1 vùng phụ huynh ẩn ở góc trên.
  - Màn chọn chủ đề tối đa 2–4 hình lớn mỗi trang.
  - Phần còn lại giao cho giọng nói, vì thiết bị chủ yếu điều khiển bằng giọng.
- Icon dùng hình cụ thể (bài hát là nốt nhạc, âm lượng là cái loa có sóng), không dùng chữ. Mỗi lần tap, giọng cô nói tên hành động để bé học từ cùng lúc.

### Gaps
- Không có con số bình duyệt về số lựa chọn tối ưu mỗi màn cho trẻ 2–5 tuổi; số 2–4 ở trên là suy luận từ kích thước nút và guideline định tính.
- Chưa tìm được nguồn PBS Kids có số liệu cụ thể (chưa tra).
