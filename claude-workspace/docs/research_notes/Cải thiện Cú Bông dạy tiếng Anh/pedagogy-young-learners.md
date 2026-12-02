# Sư phạm và thiết kế tương tác cho gia sư AI/robot dạy tiếng Anh trẻ 2–5 tuổi (EFL, gia đình Việt) – ghi chú nghiên cứu 2026-12-02

Phạm vi: bổ sung cho `maker/english-teacher/reports/improvement-research-2026-11-30.md` (mục 2.4). Những gì báo cáo đó đã có (Kuhl 2003, Roseberry 2014, Xu 2021/2022, Vogt 2019, AAP 2016, WHO 2019, Cambridge Starters) chỉ nhắc lại ngắn khi cần. Hiện trạng Cú Bông đối chiếu: Gemini Live, giáo trình Seed (`session_minutes: 30` trong `stlab/english-curriculum/seed/units.yaml`), cô nói mẫu, bé nói theo, không vận động, phụ huynh luôn ngồi cạnh, màn 2,8" hiện mắt + thẻ chữ.

Lưu ý phương pháp: nhiều bài chính chỉ đọc được tóm tắt/snippet (PDF bị 403). Chỗ nào chỉ dựa vào tóm tắt thì ghi rõ. Không có số liệu thì ghi ở mục Gaps, không đoán.

## 1. Trẻ nhỏ học ngoại ngữ từ robot / trợ lý giọng nói / màn hình: hiệu quả, thời lượng, lặp lại, tính đáp ứng (contingency)

### Takeaway
Robot/tác tử dạy được từ vựng ngoại ngữ cho trẻ mẫu giáo, hiệu quả trung bình dương nhưng thường **kém người dạy thật** và **không hơn tablet**; hiệu quả lớn nhất khi máy **hỗ trợ (đồng dạy)** chứ không thay người. Yếu tố then chốt là phản hồi đúng lúc, bám theo trẻ, và trình bày **giãn cách** (spaced) thay vì dồn một lúc. Hứng thú giảm sau vài buổi (hiệu ứng mới lạ), nên nội dung phải tự tạo động lực.

### Cited Findings
- Tổng quan Kanero và cộng sự 2018 (Child Development Perspectives 12(3):146–151, doi 10.1111/cdep.12277): phần lớn trẻ hứng thú học ngôn ngữ với robot nhưng chưa rõ hứng thú có bền không; robot dạy ngôn ngữ được nhưng bằng chứng cho thấy **kém hiệu quả hơn giáo viên người**; tác giả lưu ý kết luận chưa chắc chắn vì robot gia sư chưa được đánh giá chặt chẽ — [MPI record](https://forms.mpi.nl/node/48539); [KU repository](https://research.hub.ku.edu.tr/entities/publication/ee474b50-ffe5-4ab4-9db7-5e5984d6eea7/full) (chỉ đọc tóm tắt qua kết quả tìm kiếm)
- Tổng quan van den Berghe và cộng sự 2019 (Review of Educational Research 89(2):259–295): 33 nghiên cứu RALL (từ vựng, đọc, nói, ngữ pháp, ký hiệu); nêu vấn đề động lực và hành vi xã hội của robot — [UvA DARE](https://dare.uva.nl/id/4c4ae7f2-b3f0-493f-8e3f-9e4b1f9a981d) (chưa đọc được toàn văn)
- Meta-analysis Wu & Li 2024 (Journal of Educational Computing Research), người học EFL nói chung (không riêng trẻ nhỏ): g = 0,69, 95% CI [0,49; 0,90], RALL hơn điều kiện không robot — theo snippet tìm kiếm, [ERIC EJ1426693](https://searchworks.jioinstitute.edu.in/articles/eric__EJ1426693) (chưa xác minh toàn văn)
- Meta-analysis chatbot hội thoại cho L2 (Wang và cộng sự, trình bày EUROCALL 2026, gồm cả robot): theo độ tuổi, thiếu niên g = 1,05, người lớn g = 0,54, **trẻ em g = 0,49**; từ vựng là đầu ra mạnh nhất (g = 0,92, mọi lứa tuổi) — [UCLouvain DIAL](https://research.dial.uclouvain.be/entities/publication/29791a54-111b-40eb-bacb-346494980619) (chỉ tóm tắt; là bài hội nghị)
- Meta-analysis de Winter và cộng sự 2026 (Frontiers in Robotics and AI), robot xã hội cho kỹ năng nhận thức (không riêng ngôn ngữ): robot **đồng dạy** d = 0,88; robot **thay giáo viên** d = −0,06 (không có lợi) — theo tóm tắt của kết quả tìm kiếm; TODO mở toàn văn để lấy link DOI chính xác
- Vogt và cộng sự 2019 (HRI): 194 trẻ, 7 buổi học từ tiếng Anh như ngoại ngữ, thiết kế đăng ký trước; trẻ học và nhớ từ dạy bởi robot (kèm tablet) **tương đương** tablet đơn thuần; cử chỉ minh họa của robot **không** tăng kết quả — [Utrecht research portal](https://research-portal.uu.nl/en/publications/second-language-tutoring-using-social-robots-a-large-scale-study/) (trang tóm tắt không ghi tuổi/L1/số từ; TODO đọc PDF)
- de Haas và cộng sự 2022 (International Journal of Child-Computer Interaction), 7 buổi robot bạn học với trẻ Hà Lan 5 tuổi học tiếng Anh: **mức tập trung vào nhiệm vụ giảm dần qua các buổi ở cả 3 điều kiện** (phù hợp hiệu ứng mới lạ); cả tập trung vào nhiệm vụ và vào robot đều **tương quan dương với khả năng nhớ từ**; cử chỉ làm trẻ chú ý robot hơn nhưng (theo Vogt 2019) không làm học tốt hơn — [Tilburg portal](https://research.tilburguniversity.edu/en/publications/engagement-in-longitudinal-child-robot-language-learning-interact/); [PDF UU](https://dspace.library.uu.nl/bitstream/handle/1874/422491/1_s2.0_S2212868922000332_main.pdf?sequence=1)
- Nghiên cứu robot đồng hành đọc sách tại nhà 4 tuần: phụ huynh mô tả sự mới lạ giảm làm trẻ kém tự giác, **phụ huynh phải nhắc nhiều hơn**; chuyến đi xa, gián đoạn ảnh hưởng mức tham gia — [arXiv 2205.09052](https://arxiv.org/pdf/2205.09052)
- Breazeal và cộng sự 2016 (Topics in Cognitive Science 8(2):481–491): trẻ 3–5 tuổi coi robot là nguồn thông tin (hỏi, chia sẻ, ghi nhớ thông tin robot nói); trẻ chú ý nhiều nhất và **sẵn lòng học hơn từ robot có hành vi phi ngôn ngữ đáp ứng (contingent)** hơn — [PubMed 26945492](https://pubmed.ncbi.nlm.nih.gov/26945492/); [MIT Media Lab](https://www.media.mit.edu/publications/young-children-treat-robots-as-informants)
- Đã có trong báo cáo 2026-11-30: Kuhl 2003 (trẻ 9 tháng học âm qua người thật, không học qua video/audio); Roseberry 2014 (trẻ 24–30 tháng học từ qua video call có tương tác qua lại); Xu 2021/2022 (tác tử hỏi kiểu dialogic reading cho trẻ 3–6 hiểu truyện tương đương người lớn, nhưng trẻ nói với người lớn phong phú hơn) — xem `maker/english-teacher/reports/improvement-research-2026-11-30.md` mục 2.4
- Giãn cách: Vlach, Sandhofer & Kornell 2008 — trình bày ví dụ **giãn cách** cho trẻ học nhiều hơn dồn liền (massed), dù giãn cách khó hơn vì trẻ quên một phần trong khoảng nghỉ — [PDF UCLA](https://babytalk.psych.ucla.edu/wp-content/uploads/sites/271/2021/03/Vlach_Sandhofer_Kornell_2008.pdf); giãn cách còn giúp trẻ **mở rộng nhãn từ sang vật mới** — [Vlach, Ankowski, Sandhofer 2012](https://sites.lifesci.ucla.edu/psych-babytalk/wp-content/uploads/sites/271/2021/03/Vlach_Ankowski_Sandhofer-2012.pdf)
- Haebig và cộng sự 2021 (JSLHR): trẻ mẫu giáo (phát triển điển hình và có DLD) nhớ nhãn từ mới chính xác hơn khi học theo lịch **truy hồi lặp lại giãn cách** (repeated spaced retrieval); hiệu quả lớn nhất với nhớ nhãn từ — [PDF Purdue](https://learninglab.psych.purdue.edu/downloads/2021/2021_Haebig_et_al_JSLHR.pdf)
- Ngược lại: Knabe, Bredemann & Vlach 2023 không thấy hiệu ứng luyện truy hồi với từ mới khi đọc truyện tranh — [Frontiers in Developmental Psychology](https://www.frontiersin.org/journals/developmental-psychology/articles/10.3389/fdpys.2023.1270938/pdf)

### Inferences
- Định vị Cú Bông là **công cụ đồng dạy cho phụ huynh**, không phải "cô giáo thay người" (de Winter: thay giáo viên d ≈ 0). Prompt nên giao cho phụ huynh vai trò rõ trong mỗi buổi (xem mục 3).
- Không kỳ vọng màn mắt/biểu cảm làm tăng kết quả học; dùng biểu cảm để **giữ chú ý và báo lượt** (đến lượt bé nói), không đầu tư thêm hoạt cảnh. Đầu tư vào phản hồi đúng lúc (Breazeal 2016: tính đáp ứng mới là yếu tố quyết định).
- **Giãn cách thay vì lặp dồn:** thay "nói 5 lần liền một từ", rải 1 từ xuất hiện 3–4 lần cách quãng trong buổi (sau 2–3 từ khác) và ôn lại ở buổi sau/ngày sau. Giáo trình 8 buổi/chủ đề đã có cấu trúc để làm việc này: mỗi buổi mở đầu bằng 1–2 phút "đố lại" từ của buổi trước (truy hồi), không chỉ nhắc lại.
- Truy hồi kiểu "cái này là gì?" (bé tự gọi tên) có bằng chứng ở mức nhãn từ (Haebig); khi đọc truyện thì hiệu ứng không rõ (Knabe 2023) → dùng truy hồi trong phần từ vựng, còn phần truyện ưu tiên hỏi đáp tự nhiên.
- Hứng thú sẽ giảm sau vài buổi (de Haas 2022, nghiên cứu tại nhà): cần thay đổi hoạt động giữa các buổi trong cùng chủ đề (trò đoán, bài hát, câu chuyện), và chuẩn bị cho phụ huynh lời nhắc khi bé chán.
- Thời lượng: Thông tư 50 cho trẻ 3–6 tuổi dùng 25–35 phút/hoạt động **ở lớp có giáo viên, nhiều hoạt động chơi** (mục 5). Với máy + màn hình, 30 phút liên tục cho trẻ 2–3 tuổi là dài; đề xuất chia buổi Seed thành khối 5–8 phút có điểm dừng tự nhiên, cho phép kết thúc sớm (đây là suy luận, không có nghiên cứu cho con số cụ thể).

### Gaps
- Chưa tìm được meta-analysis riêng cho **trẻ 2–5 tuổi + robot/voice + EFL** với effect size; con số g = 0,49 (trẻ em) gộp nhiều loại bot và độ tuổi.
- Không tìm được nghiên cứu xác định **độ dài phiên tối ưu** cho trẻ 2–5 học với robot/voice; các nghiên cứu L2TOR dùng buổi ngắn (tuổi 5–6) nhưng chưa xác minh số phút trong toàn văn.
- Rất ít nghiên cứu cho trẻ **2–3 tuổi** với robot dạy ngoại ngữ; phần lớn mẫu là 3–6 tuổi.
- Toàn văn Kanero 2018, van den Berghe 2019 bị chặn (403) → chưa trích được chi tiết từng nghiên cứu.

## 2. Cách gợi ý và phản hồi cho trẻ nhỏ: recast vs sửa trực tiếp, thời gian chờ, khen, tỉ lệ tiếng Việt/tiếng Anh, TPR không vận động, bài hát, kể chuyện

### Takeaway
Bằng chứng về kiểu sửa lỗi cho trẻ **mẫu giáo** EFL gần như không có; nghiên cứu ở trẻ lớn hơn cho thấy có phản hồi tốt hơn không phản hồi, và **gợi để trẻ tự nói lại (prompt)** thường tạo nhiều "uptake" hơn chỉ nhắc lại đúng (recast). Về dùng tiếng mẹ đẻ, bằng chứng trái chiều. Chuẩn quốc gia VN (Thông tư 50) chấp nhận trẻ 3–5 tuổi đáp bằng **cử chỉ hoặc 1–3 từ**, nên máy không nên đòi câu hoàn chỉnh.

### Cited Findings
- Kourtali & Révész: 60 trẻ học EFL, nghiên cứu ảnh hưởng của độ phức tạp nhiệm vụ lên hiệu quả recast; tác giả nhận xét trẻ học EFL **ít được nghiên cứu** trong lĩnh vực phản hồi sửa lỗi — [UCL Discovery PDF](https://discovery-pp.ucl.ac.uk/10091191/1/The%20Roles%20of%20Recasts%20Task%20Complexity%20and%20Aptitude%20in%20Child%20Second%20Language%20Development_Kourtali%20and%20Revesz.pdf) (chỉ đọc snippet, chưa có kết quả định lượng)
- Maolida (Indonesian EFL Journal 2017), nghiên cứu trường hợp với trẻ nhỏ học EFL: chiến lược phản hồi **gợi trẻ tự sửa (output prompting)** tạo uptake tốt hơn chiến lược đưa sẵn đáp án (recast) — [DOAJ](https://doaj.org/article/d3dccc2ff6704ab0adf59350e8a68ee6) (nghiên cứu trường hợp, mẫu nhỏ)
- Nghiên cứu lớp tiểu học (focus-on-form): nhóm có phản hồi miệng hơn nhóm không phản hồi; **sửa trực tiếp (explicit)** cho kết quả tức thời và trì hoãn tốt nhất nhưng tùy bài kiểm — nguồn chỉ là bài đăng LinkedIn của tác giả, **chưa xác minh tạp chí** — [LinkedIn](https://nl.linkedin.com/in/belgin-gul)
- Meta-analysis nói chung: phản hồi sửa lỗi giúp phát triển ngôn ngữ trung gian, nhưng loại nào tốt hơn và trong điều kiện nào **vẫn còn tranh cãi** (theo tổng hợp ở kết quả tìm kiếm; ví dụ luận án về explicit vs recast) — [UVic dspace](https://dspace.library.uvic.ca/bitstreams/89b0fafc-55ab-48d9-9cb8-48583c34efdc/download)
- Thông tư 50/2020/TT-BGDĐT, yêu cầu cần đạt: **3–4 tuổi** phản hồi bằng cử chỉ hoặc **1–2 từ** khi chào, tạm biệt, được hỏi tên, nhắc lại số đếm 1–3, hát/nhắc lại câu vần đơn giản; **4–5 tuổi** trả lời bằng cử chỉ, hành động hoặc **1–3 từ**, nhắc lại số đếm 1–5; **5–6 tuổi** đếm 1–10, làm 2–3 yêu cầu liên tiếp, trả lời về tình tiết truyện — [Hoatieu (bản Thông tư 50)](https://hoatieu.vn/phap-luat/thong-tu-50-2020-tt-bgddt-chuong-trinh-lam-quen-voi-tieng-anh-danh-cho-tre-em-mau-giao-207329)
- Thông tư 50, phương châm "**chơi mà học, học bằng chơi**", lấy trẻ làm trung tâm; nội dung gồm nghe, nói, bài hát, vần, thơ, truyện tranh rất đơn giản; **khoảng 100 từ/cụm từ** cho cả chương trình mẫu giáo — cùng nguồn trên
- Tiếng mẹ đẻ: thử nghiệm ngẫu nhiên theo cụm ở Na Uy (~464 trẻ song ngữ 3–5 tuổi, 123 lớp): chương trình đọc sách cải thiện từ vựng và ngữ pháp L2; tác giả cho rằng hỗ trợ L1 góp phần học L2 — [Child Development 91(6):2192](https://academic.oup.com/chidev/article/91/6/2192/8258174); ngược lại, pilot 2022 (14 trẻ nói tiếng Ba Lan học tiếng Na Uy): đọc trước bằng L1 **không** giúp học từ L2 — [Frontiers in Education qua DOAJ](https://doaj.org/article/2041041ba30c4067b2593a81515a5478). Lưu ý: cả hai là bối cảnh **trẻ song ngữ sống trong môi trường L2**, không phải EFL như ở VN.
- Dialogic reading với tác tử (Xu 2021/2022, đã có trong báo cáo 2026-11-30): câu hỏi mở ngắn trong khi kể truyện giúp hiểu truyện tương đương người lớn hỏi.

### Inferences
- **Chuẩn chấm "đạt" theo tuổi:** máy coi 1 từ đúng (hoặc gần đúng) là đạt với bé 2–4 tuổi; không bắt nói câu. Với bé 2–3 tuổi (dưới phạm vi Thông tư 50), chấp nhận cả việc bé chỉ vào thẻ/màn hình hoặc gật đầu — phụ huynh xác nhận thay.
- **Phản hồi đề xuất (suy luận từ bằng chứng chung, chưa có nghiên cứu riêng cho 2–5 tuổi):** khen cụ thể ngay → nếu sai/thiếu thì **nhắc lại đúng một lần, vui vẻ** (recast, kiểu "Yes! A *dog*!") → mời nói lại **tối đa 1 lần** (prompt nhẹ) → rồi chuyển tiếp, không ép lần thứ 3. Không dùng câu "sai rồi". Mức này cân bằng giữa bằng chứng prompt > recast (Maolida) và nguy cơ bé mất hứng.
- **Tỉ lệ Việt/Anh:** bằng chứng không cho con số. Đề xuất thực dụng: tiếng Việt chỉ cho **hướng dẫn và giải nghĩa ngắn** ("con nói theo cô nhé"), còn mục tiêu từ và câu mẫu luôn bằng tiếng Anh; giảm dần tiếng Việt theo Seed 1 → Seed 3. Đây là quyết định thiết kế, cần Tuan chốt.
- **TPR không vận động:** Thông tư 50 coi "làm theo yêu cầu đơn giản" và "phản hồi bằng cử chỉ" là mục tiêu. Vì máy không có vận động, có thể giao lệnh nhỏ tại chỗ cho bé (chạm vào màn/thẻ, vỗ tay, chỉ vào mũi) — bé là người vận động, máy không cần. Lưu ý: dự án đang "không động tác" theo quyết định cũ; đây là đề xuất mở lại để Tuan quyết.
- **Bài hát, vần, truyện:** có trong chuẩn Thông tư 50 cho cả 3–4 tuổi → giáo trình Seed nên có ít nhất 1 vần/bài hát ngắn lặp lại qua 8 buổi của chủ đề (lặp giãn cách tự nhiên).

### Gaps
- **Không tìm được** nghiên cứu bình duyệt về recast vs sửa trực tiếp cho trẻ **2–5 tuổi** học EFL (với người hay với máy).
- **Không tìm được** số liệu về **thời gian chờ (wait time)** tối ưu cho trẻ 2–5 khi nói với máy; cũng chưa có nguồn về hiệu quả **lời khen** (khen chung vs khen cụ thể) cho nhóm này trong bối cảnh EFL.
- **Không tìm được** nghiên cứu có đối chứng về bài hát/chant hay TPR cho trẻ 2–5 tuổi học với robot/voice.
- Chưa có nghiên cứu về tỉ lệ L1/L2 tối ưu trong EFL mẫu giáo ở châu Á/VN.

## 3. Thiết kế có phụ huynh cùng tham gia (co-use) và báo cáo tiến bộ

### Takeaway
Nghiên cứu HCI gần đây cho thấy phụ huynh muốn robot/AI là **người cộng tác**, không thay họ; hệ thống gợi ý cho phụ huynh ngay trong lúc chơi làm tăng lượt trao đổi cha mẹ–con. Cú Bông đã có điều kiện thuận lợi (phụ huynh luôn ngồi cạnh) nhưng prompt chưa khai thác vai trò này.

### Cited Findings
- Ho, Hubbard & Mutlu (CHI 2024), nghiên cứu thực địa với gia đình dùng robot đồng hành học đọc và toán: phụ huynh muốn **làm việc cùng robot như người cộng tác** để tăng cường hoạt động của chính họ — [arXiv 2403.14041](https://arxiv.org/html/2403.14041v1); nghiên cứu tiếp: phụ huynh **tự điều chỉnh việc chia vai** với robot trong buổi đọc — [arXiv 2502.17623](https://arxiv.org/html/2502.17623v1)
- PAPEL (Wang và cộng sự, CSCW 2026, arXiv 2606.11896): hệ thống AI hỗ trợ phụ huynh dạy **tiếng Anh như ngoại ngữ** qua chơi tại nhà cho trẻ mẫu giáo. Phỏng vấn + Wizard-of-Oz tìm ra 4 khó khăn của phụ huynh: **chọn nội dung, diễn đạt bằng tiếng Anh, cân bằng dạy và chơi, xử lý tình huống**. Thử nghiệm nội nhóm 16 cặp cha mẹ–con: so với chatbot đơn giản, PAPEL tạo nhiều câu phụ huynh **kết hợp chơi + dạy** hơn và **nhiều lượt trao đổi cha mẹ–con hơn** (trang tóm tắt không có effect size, không ghi tuổi trẻ) — [arXiv 2606.11896](https://arxiv.org/abs/2606.11896)
- Jang (luận văn MIT), đọc truyện ba bên cha mẹ–con–robot, Wizard-of-Oz với 4 gia đình: trải nghiệm ba bên nhìn chung có ảnh hưởng tích cực đến hành vi đọc của gia đình; mỗi chiến lược robot có tác động riêng — [DSpace MIT 1721.1/139380](https://dspace.mit.edu/handle/1721.1/139380) (mẫu rất nhỏ)
- Nghiên cứu đọc sách cùng tác tử ảo (thỏ "Floppy") với 18 cặp cha mẹ–con 4–6 tuổi, tác tử làm mẫu chiến lược dialogic reading cho phụ huynh — doi 10.1145/3501712.3529734 (chưa đọc được kết quả; TODO)
- Robot đọc sách tại nhà 4 tuần: khi hết mới lạ, phụ huynh phải nhắc trẻ nhiều hơn — [arXiv 2205.09052](https://arxiv.org/pdf/2205.09052)
- Meta-analysis de Winter 2026: robot đồng dạy d = 0,88 vs thay giáo viên d = −0,06 (xem mục 1; chưa xác minh toàn văn)
- Đã có trong báo cáo 2026-11-30: AAP 2016 khuyên người lớn **cùng xem/cùng dùng** với trẻ 2–5 tuổi; Xu 2021: trẻ nói với người lớn phong phú hơn với tác tử.

### Inferences
- **Gợi ý cho phụ huynh ngay trong buổi** (theo mô hình PAPEL): sau mỗi khối từ, cô nói 1 câu tiếng Việt ngắn hướng vào phụ huynh, vd. "Ba mẹ hỏi bé: *What's this?* chỉ vào con chó nhé" → bé trả lời phụ huynh, cô khen. Cách này giải quyết đúng 2 khó khăn PAPEL nêu (chọn nội dung, diễn đạt tiếng Anh) và đẩy tương tác người–người (mạnh hơn máy theo Kuhl/Roseberry/Xu).
- **Phiếu "mang về sau buổi"** trên trang `/curriculum` hoặc tin nhắn: 3–5 từ hôm nay + 1 câu mẫu cho phụ huynh dùng trong ngày (bữa ăn, đi chơi) + từ nào bé đã nói được/chưa (theo ghi nhận của máy, kèm lưu ý độ tin cậy ASR, xem mục 4). Khớp với gợi ý "báo cáo phụ huynh" (đề xuất #6) của báo cáo 2026-11-30.
- Báo cáo nên tránh điểm số/xếp hạng (ASR với giọng trẻ không đủ tin cậy để chấm); dùng mô tả "bé đã thử nói: dog, cat" và "nên ôn: bird".
- Chuẩn bị sẵn kịch bản cho phụ huynh khi bé chán (tuần 2–3 trở đi): đổi sang bài hát, kết thúc sớm, hoặc để bé "dạy lại" phụ huynh.

### Gaps
- Chưa có nghiên cứu đo **kết quả học từ** (không chỉ hành vi tương tác) khi phụ huynh được máy gợi ý, cho trẻ 2–5 EFL.
- Chưa tìm được nghiên cứu về **hình thức báo cáo tiến bộ** cho phụ huynh hiệu quả nhất (tần suất, nội dung) với ứng dụng học ngôn ngữ trẻ nhỏ.
- Bối cảnh văn hóa phụ huynh VN (trình độ tiếng Anh, phát âm của phụ huynh) chưa có nghiên cứu.

## 4. Giới hạn nhận dạng giọng trẻ em và cách xử lý câu trả lời không nghe rõ

### Takeaway
ASR cho giọng trẻ đã tốt hơn nhiều so với 2017 nhưng **vẫn kém xa người lớn**: mô hình tốt nhất 2024 chỉ đúng khoảng 60% câu của trẻ ~5 tuổi; ở lớp mẫu giáo tự nhiên WER có thể > 50%. Câu rất ngắn (1 từ, đúng kiểu Cú Bông yêu cầu) còn khó hơn. Vì vậy máy **không được coi "không nghe được" là "bé sai"**, nên dùng bối cảnh bài (từ mong đợi) để chấm rộng tay.

### Cited Findings
- Janssens, Verhelst và cộng sự 2024 (Ghent, arXiv 2404.17394): ghi âm của **11 trẻ, tuổi trung bình 4,9**, nói tiếng Anh (kể truyện tranh, đếm 1–10, nhắc lại câu người lớn). Mô hình tốt nhất (Whisper) nhận đúng **60,3% câu** (bỏ qua sai ngữ pháp nhỏ); so với 2017 lỗi giảm hơn 60%. WER 49,0% (Google), 30,3% (Azure) ở một cấu hình; Whisper hơn rõ dịch vụ đám mây. Kết luận: hiệu năng **giảm khi câu ngắn hơn nhiều hoặc dài hơn nhiều so với một câu**; **mồi (priming) mô hình bằng cụm từ mong đợi** cải thiện nhiều trong tương tác có cấu trúc; lỗi nhỏ có thể được LLM trong khâu quản lý hội thoại "bắt" lại nên độ chính xác nhiệm vụ cao hơn độ chính xác ASR; **mic ngoài tốt hơn mic gắn trong robot** bất kể chất lượng mic vì tiếng ồn của robot ảnh hưởng mạnh hơn; mô hình chạy tại chỗ phản hồi nhanh hơn đám mây (dưới 1 s). Không có tùy chọn ép ngôn ngữ thì Whisper Large-v3 chỉ nhận đúng là tiếng Anh 84% — [arXiv 2404.17394](https://arxiv.org/pdf/2404.17394)
- Tổng quan 2025 về ghi âm tự nhiên trẻ nhỏ: một nghiên cứu ở lớp học trẻ 3–5 tuổi có **WER tốt nhất 57,8%**; ghi âm tại nhà khó hơn lớp học — [arXiv 2509.18235](https://arxiv.org/pdf/2509.18235)
- Phân tích nhân quả lỗi ASR cho trẻ (2025): hiệu quả ASR cho trẻ **vẫn kém xa** mô hình cho người lớn — [arXiv 2502.08587](https://arxiv.org/pdf/2502.08587)
- Nghiên cứu trợ lý giọng nói với trẻ (Kim và cộng sự 2022, theo snippet): trong hội thoại do trẻ dẫn, độ chính xác phiên âm thấp nhưng trẻ vẫn nhận được câu trả lời đúng chủ đề — nguồn chỉ thấy qua snippet tìm kiếm; TODO xác minh link bài gốc
- Báo cáo 2026-11-30: Gemini Live `custom_vocabulary` khuyên khoảng 100 mục cho kết quả tốt nhất; bridge đang gửi tới 1000 — xem `maker/english-teacher/reports/improvement-research-2026-11-30.md` mục 2.2

### Inferences
- **Mồi từ mong đợi:** mỗi lượt "bé nói theo", truyền cho mô hình (custom_vocabulary + system instruction) đúng từ đang dạy và vài biến thể phát âm trẻ (vd. "dog/dɔ/gâu"); rút danh sách xuống ~100 mục của buổi hiện tại (khớp Janssens: priming giúp nhiều nhất trong tương tác có cấu trúc).
- **Chính sách chấm rộng:** nếu bản phiên âm gần đúng hoặc rỗng nhưng có tiếng nói (VAD bắt được) → coi là "bé đã thử", khen nỗ lực + nhắc lại từ đúng một lần, **không** nói "cô không nghe rõ" nhiều lần liên tiếp. Tối đa 1 lần "con nói to hơn chút nhé", sau đó chuyển tiếp.
- **Nhờ phụ huynh làm "tai thứ hai":** khi không nghe rõ 2 lần, hỏi phụ huynh "Ba mẹ nghe bé nói đúng chưa?" (phụ huynh xác nhận bằng lời hoặc chạm màn). Đồng thời là dữ liệu để báo cáo tiến bộ đáng tin hơn.
- **Không dùng kết quả ASR để chấm điểm/hiển thị "sai"** trên thẻ chữ hay báo cáo; chỉ ghi "đã thử nói".
- **Phần cứng:** Janssens cho thấy tiếng ồn của chính robot ảnh hưởng ASR mạnh hơn chất lượng mic → khớp với các đề xuất AEC/mic (#4, #7) của báo cáo 2026-11-30; khoảng cách mic–miệng bé quan trọng (bé nên nói gần mic hơn, có thể làm dấu "nói vào đây" trên vỏ).
- Câu 1 từ là kiểu khó nhất cho ASR (Janssens: câu ngắn hơn một câu thì tụt) → cho phép bé nói khung câu ngắn "It's a dog" khi bé đã lớn (Seed 2–3) vừa đúng sư phạm vừa dễ nhận dạng hơn.

### Gaps
- Không có số liệu ASR riêng cho **trẻ 2–3 tuổi**, cho **trẻ Việt nói tiếng Anh (giọng L1 Việt)**, hay cho **Gemini Live native audio** với giọng trẻ.
- Không tìm được nghiên cứu đối chứng về chiến lược xử lý "không nghe rõ" (hỏi lại vs bỏ qua vs nhờ người lớn) với trẻ nhỏ.

## 5. Bối cảnh Việt Nam: hướng dẫn của Bộ GD&ĐT về tiếng Anh mầm non, chuẩn theo tuổi

### Takeaway
Văn bản chính là **Thông tư 50/2020/TT-BGDĐT** (Chương trình làm quen với tiếng Anh cho trẻ mẫu giáo, hiệu lực 31/3/2021): chỉ áp dụng cho **trẻ mẫu giáo (3–6 tuổi)**, tự nguyện, "chơi mà học", ~100 từ, 2 hoạt động/tuần × 25–35 phút. **Không có quy định cho trẻ dưới 3 tuổi** → nhóm 2–3 tuổi của Cú Bông nằm ngoài khung chính thức.

### Cited Findings
- Thông tư 50/2020/TT-BGDĐT ban hành 31/12/2020, hiệu lực 31/3/2021; theo một cơ sở dữ liệu pháp luật, văn bản đã được **sửa đổi, bổ sung bởi Thông tư 09/2025/TT-BGDĐT** (TODO kiểm nội dung sửa đổi) — [Thư viện pháp luật](https://thuvienphapluat.vn/van-ban/Giao-duc/Thong-tu-50-2020-TT-BGDDT-Chuong-trinh-lam-quen-voi-tieng-Anh-danh-cho-tre-em-mau-giao-468715.aspx) (trang trả 403 khi tải trực tiếp; thông tin từ snippet tìm kiếm); [LuatVietnam](https://luatvietnam.vn/giao-duc/thong-tu-50-2020-tt-bgddt-chuong-trinh-lam-quen-voi-tieng-anh-danh-cho-tre-em-mau-giao-200155-d1.html)
- Đối tượng: **trẻ em mẫu giáo**; áp dụng ở cơ sở đủ điều kiện và khi **gia đình tự nguyện**; quan điểm lấy trẻ làm trung tâm, "chơi mà học, học bằng chơi", phát triển năng lực giao tiếp, từ dễ đến khó, gắn với cuộc sống của trẻ — [Hoatieu](https://hoatieu.vn/phap-luat/thong-tu-50-2020-tt-bgddt-chuong-trinh-lam-quen-voi-tieng-anh-danh-cho-tre-em-mau-giao-207329)
- Mục tiêu khi hoàn thành: nghe hiểu từ, cụm từ, câu quen thuộc; làm theo yêu cầu đơn giản; phản hồi bằng cử chỉ hoặc lời ngắn; nhắc lại, đọc theo vần, thơ, hát; tô màu ký hiệu, chữ cái; hứng thú, tự tin giao tiếp — cùng nguồn
- Yêu cầu theo tuổi (3–4 / 4–5 / 5–6) như đã trích ở mục 2; nội dung: nghe, nói, làm quen đọc (theo tranh), làm quen viết (tô màu); **khoảng 100 từ, cụm từ**; mẫu câu chào hỏi, câu khiến, câu hỏi, cảm thán, câu kể — cùng nguồn
- Thời lượng: **35 tuần/năm, tối thiểu 2 hoạt động/tuần, mỗi hoạt động 25–35 phút**, thời điểm linh hoạt — cùng nguồn; [LuatVietnam tin](https://luatvietnam.vn/tin-van-ban-moi/to-chuc-cho-tre-mau-giao-lam-quen-voi-tieng-anh-35-tuan-nam-186-29560-article.html)
- Giáo viên: người Việt cần trình độ cao đẳng ngành liên quan tiếng Anh + bồi dưỡng sư phạm mầm non hoặc phương pháp dạy tiếng Anh trẻ nhỏ; giáo viên bản ngữ cần chứng chỉ dạy tiếng Anh được công nhận (theo snippet tìm kiếm) — [Thư viện pháp luật](https://thuvienphapluat.vn/van-ban/Giao-duc/Thong-tu-50-2020-TT-BGDDT-Chuong-trinh-lam-quen-voi-tieng-Anh-danh-cho-tre-em-mau-giao-468715.aspx)
- Hướng dẫn thực hiện: **Công văn 4749/BGDĐT-GDMN (23/9/2022)** — [LuatVietnam](https://luatvietnam.vn/giao-duc/cong-van-4749-bgddt-gdmn-2022-huong-dan-chuong-trinh-lam-quen-voi-tieng-anh-danh-cho-tre-mau-giao-314845-d6.html); tài liệu được duyệt theo Quyết định 2272/QĐ-BGDĐT — [LuatVietnam](https://luatvietnam.vn/giao-duc/quyet-dinh-2272-qd-bgddt-228371-d1.html)
- TP.HCM có kế hoạch 5418/KH-SGDĐT tổ chức cho trẻ mẫu giáo làm quen tiếng Anh 2025–2028 theo hướng ứng dụng công nghệ, tích hợp — [LuatVietnam](https://luatvietnam.vn/giao-duc/ke-hoach-5418-kh-sgddt-tp-hcm-to-chuc-tre-mau-giao-lam-quen-tieng-anh-2025-2028-420884-d2.html) (chỉ thấy tiêu đề/snippet)
- Khảo sát giáo viên mầm non về thực trạng tổ chức cho trẻ 3–6 tuổi làm quen tiếng Anh — [Tạp chí Giáo dục](https://tcgd.tapchigiaoduc.edu.vn/index.php/tapchi/article/view/1517) (chưa đọc nội dung)

### Inferences
- **Dùng yêu cầu cần đạt của Thông tư 50 làm "mục tiêu đầu ra" cho Seed** thay cho chuẩn Cambridge (dành 7–12 tuổi): Seed 1 ≈ dưới mức 3–4 tuổi; Seed 2 ≈ 3–4/4–5 tuổi; Seed 3 ≈ 5–6 tuổi. Ví dụ đếm số: 3–4 tuổi chỉ cần 1–3, 4–5 tuổi 1–5 → giáo án "đếm từ one" nên dừng ở 3 hoặc 5 tùy tuổi, không đếm tới 10 với bé nhỏ.
- **Quy mô từ vựng:** chuẩn quốc gia ~100 từ cho cả 3 năm mẫu giáo; Seed có 36 chủ đề → cần kiểm tổng số từ mục tiêu có quá nhiều so với mức này không (nhiều từ = ít lần gặp lại mỗi từ, đi ngược nguyên tắc lặp giãn cách). TODO đếm trong `units.yaml`.
- **Nhịp:** Thông tư 50 là 2 buổi/tuần ở lớp; ở nhà với máy, gợi ý **buổi ngắn hơn nhưng thường xuyên hơn** (ví dụ 10–15 phút, 3–5 lần/tuần) phù hợp nguyên tắc giãn cách và trần màn hình AAP. Con số là đề xuất, cần Tuan chốt.
- **Bé 2–3 tuổi:** không có khung chính thức; nên coi Seed 1 cho nhóm này là "tắm ngôn ngữ" (nghe, bài hát, gọi tên vài vật), không đặt yêu cầu nói.
- Có thể dùng chính Thông tư 50 làm luận điểm khi giới thiệu Cú Bông cho phụ huynh/trường mầm non ("bám theo yêu cầu cần đạt của Bộ").

### Gaps
- Chưa đọc được **toàn văn PDF** Thông tư 50 (phần nội dung cụ thể theo tuổi, phương pháp, đánh giá) và nội dung sửa đổi của **Thông tư 09/2025/TT-BGDĐT**.
- Chưa đọc Công văn 4749/2022 (hướng dẫn phương pháp, đánh giá).
- Chưa tìm được văn bản của Bộ về **dùng thiết bị/AI/robot** trong làm quen tiếng Anh mầm non, hay về trẻ dưới 3 tuổi học ngoại ngữ.
- Câu hỏi về **Đề án ngoại ngữ quốc gia** (QĐ 1400/QĐ-TTg, 2008 và các đề án tiếp theo) liên quan mầm non: chưa tra trong lượt nghiên cứu này.
