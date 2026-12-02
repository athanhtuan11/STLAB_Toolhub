# Microduck (Pollen Robotics × Hugging Face): robot vịt 2 chân học tăng cường

Tra cứu web ngày **2026-12-02**. Số sao, license và ngày push lấy từ GitHub API cùng ngày nên có thể đã đổi.
Lúc đầu đề bài ghi "Google Duck", sau đó Tuan sửa thành **microduck**. Mục 9 ghi ngắn phần đã tìm được về "Google Duck".

> Báo cáo chỉ để tham khảo. Không cài, không mua, không sửa gì trong repo.

## 1. Xác định dự án

| Ứng viên | Là gì | Mức khớp |
|---|---|---|
| **Microduck** của Pollen Robotics / Hugging Face | Robot vịt 2 chân cao 25 cm, đi bằng policy RL, giá 399 USD, phần mềm Apache-2.0 | **Chắc chắn cao.** Đúng tên, có repo `pollen-robotics/microduck` và trang chính thức |
| Open Duck Mini (Antoine Pirrone) | Robot vịt 2 chân in 3D, mã nguồn mở, ra trước Microduck, mô phỏng BDX Droid của Disney | Là họ hàng: Antoine Pirrone có tên trong nhóm tác giả Microduck. Không trùng tên |
| XGO Duck (Luwu Dynamics) | Robot vịt in 3D chạy Arduino UNO Q, được báo chí gọi là "bản DIY thay Microduck" | Chỉ có bài báo cấp 2 ([Hackster](https://www.hackster.io/news/the-diy-alternative-to-microduck-1eb833470f6a)), chưa kiểm repo gốc (`TODO`) |

Nguồn xác định: [pollen-robotics.com/microduck](https://pollen-robotics.com/microduck), [blog ra mắt](https://pollen-robotics.com/microduck/blog/introducing-microduck/), [github.com/pollen-robotics/microduck](https://github.com/pollen-robotics/microduck).

## 2. Microduck là gì, ai làm

- Robot 2 chân cao **25 cm**, nặng **dưới 800 g**, có **15 motor**. Nguồn: [blog ra mắt](https://pollen-robotics.com/microduck/blog/introducing-microduck/).
- Do **Pollen Robotics** làm (nhóm đã làm Reachy Mini, bán hơn 10.000 con) cùng Hugging Face. Blog liệt kê 6 tác giả, trong đó có Antoine Pirrone. Nguồn: [blog ra mắt](https://pollen-robotics.com/microduck/blog/introducing-microduck/).
- Robot chạy policy học tăng cường (RL) xuất ra ONNX, vòng điều khiển **50 Hz**. Làm được: đi theo tay cầm, trượt patin khi lắp bánh, cúi mỏ nhặt đồ, tự đứng dậy khi ngã, ngồi, đá bóng, lộn vòng. Robot "kêu quạc" bằng giọng riêng của từng con. Nguồn: [README microduck](https://github.com/pollen-robotics/microduck).
- Mua về có sẵn **7 động tác đã train**. Trong hộp có robot, pin, cáp USB-C và tay cầm game. Nguồn: [trang sản phẩm](https://pollen-robotics.com/microduck).

## 3. Trạng thái

| Mục | Số liệu | Nguồn |
|---|---|---|
| Mở đặt trước | 2026-08-27, giá **399 USD** chưa gồm thuế và phí ship | [blog ra mắt](https://pollen-robotics.com/microduck/blog/introducing-microduck/) |
| Giao hàng | Dự kiến lô đầu **trước Giáng sinh 2026**, chỉ Bắc Mỹ, châu Âu và Anh | [blog ra mắt](https://pollen-robotics.com/microduck/blog/introducing-microduck/) |
| Repo `microduck` (phần mềm robot) | Tạo 2026-07-29, push **2026-12-01**, Apache-2.0, 14.222★, 123 issue mở. Có build `daemon-dev-*` ra hằng ngày | GitHub API |
| Repo `microduck_rl` (train) | Tạo 2025-12-06, push **2026-12-01**, Apache-2.0, 2.989★ | GitHub API |
| Roadmap | Ghi ngày 2026-08-26: bản `0.9.x` đi, lăn, nhìn, nói, hát được. **Còn thiếu:** app điện thoại, SDK, kênh policy, "bộ não" tự hành, truy cập từ ngoài LAN | [roadmap.md](https://github.com/pollen-robotics/microduck/blob/main/docs/project/roadmap.md) |

**Kết luận:** dự án đang phát triển rất mạnh nhưng **chưa giao hàng**. SDK và app chưa xong.

## 4. Phần cứng

| Thành phần | Thông số | Nguồn |
|---|---|---|
| Bo xử lý | **Radxa Zero 3W** (Rockchip RK3566, có NPU) | [README](https://github.com/pollen-robotics/microduck), [faq.md](https://github.com/pollen-robotics/microduck/blob/main/docs/faq.md), [roadmap](https://github.com/pollen-robotics/microduck/blob/main/docs/project/roadmap.md) |
| RAM / bộ nhớ | 1 GB RAM, 32 GB eMMC. Theo CNX, chưa thấy trong tài liệu gốc (`TODO`) | [CNX Software](https://www.cnx-software.com/2026/08/28/microduck-a-duck-like-biped-robot-designed-for-physical-ai-experimentation-and-fun/) |
| Servo | **Dynamixel XL330-M288-T**. Bản bánh răng kim loại ở hông-pitch, gối và cổ-pitch, các khớp còn lại bánh răng nhựa. Cả 15 servo và IMU chung một bus serial | [README microduck_rl](https://github.com/pollen-robotics/microduck_rl), [architecture.md](https://github.com/pollen-robotics/microduck/blob/main/docs/design/architecture.md) |
| Pin | **Pack 2S** (tài liệu thiết kế viết "a charged 2S pack"). CNX ghi pin máy ảnh **NP-F550 2600 mAh, chạy khoảng 1 giờ** (`TODO` đối chiếu spec sheet gốc) | [robotd-design.md](https://github.com/pollen-robotics/microduck/blob/main/docs/design/robotd-design.md), [CNX](https://www.cnx-software.com/2026/08/28/microduck-a-duck-like-biped-robot-designed-for-physical-ai-experimentation-and-fun/) |
| Cảm biến | Camera trước, ToF 8×8 ở đầu (15 Hz), 2 IMU (thân và đầu) | [trang SP](https://pollen-robotics.com/microduck), [roadmap](https://github.com/pollen-robotics/microduck/blob/main/docs/project/roadmap.md) |
| Âm thanh và NFC | Mic và loa. NFC ở đầu, chạm thẻ để đổi chế độ walk/roller/laser/soccer hoặc ghép tay cầm | [roadmap](https://github.com/pollen-robotics/microduck/blob/main/docs/project/roadmap.md), [nfc-tags.md](https://github.com/pollen-robotics/microduck/blob/main/docs/robot/nfc-tags.md) |
| Kết nối | Wi-Fi và BLE: `configd` qua NetworkManager, `btd` qua BLE GATT | [architecture.md](https://github.com/pollen-robotics/microduck/blob/main/docs/design/architecture.md) |

`TODO`: README ghi "fifteen servos", nhưng phần backlash trong `microduck_rl` nói "14 servo joints". Có thể mỏ không nằm trong policy. Chưa xác minh.

## 5. Phần mềm và cách dùng

- **Trên robot:** viết bằng Rust, gồm nhiều daemon (`robotd` lo vòng 50 Hz, `updaterd` cập nhật OTA có ký số và tự quay lại bản cũ khi lỗi, `mediad` phát camera qua WebRTC, `tofd`, `padd`, `autod`…). Các daemon nói chuyện bằng JSON-RPC qua Unix socket. Dùng lệnh `robotctl` qua SSH, hoặc `duckctl` từ laptop qua Bluetooth. Nguồn: [README](https://github.com/pollen-robotics/microduck), [cheatsheet](https://github.com/pollen-robotics/microduck/blob/main/docs/robot/cheatsheet.md).
- **Mô phỏng không cần robot:** `scripts/duck-sim` chạy chính các daemon thật với thân robot trong MuJoCo. Nguồn: [simulation.md](https://github.com/pollen-robotics/microduck/blob/main/docs/robot/simulation.md).
- **Train policy:** dùng `microduck_rl` trên nền [mjlab](https://github.com/mujocolab/mjlab) (MuJoCo Warp) với PPO. **Bắt buộc có GPU CUDA**. Theo README, chạy 4096 môi trường mất khoảng 1–2 giờ để có dáng đi dùng được. Máy không có GPU thì thêm `--hf-jobs` để thuê Hugging Face Jobs (trả phí). Có khoảng 13 bài: đi, đứng dậy, ngồi, nhặt, đá bóng 70 mm/15 g, lộn, patin… Lệnh cơ bản lấy từ [README microduck_rl](https://github.com/pollen-robotics/microduck_rl):

  ```bash
  uv run train Mjlab-Velocity-Flat-MicroDuck --env.scene.num-envs 4096
  uv run scripts/export.py Mjlab-Velocity-Flat-MicroDuck --wandb-run-path <...>
  uv run scripts/infer_policy.py --walking output.onnx   # chạy thử bằng CPU, điều khiển bàn phím
  ```
- **Model nặng:** NPU trên bo chỉ chạy được bộ nhận diện nhỏ. Model lớn hơn phải chạy ngoài robot (ví dụ một Hugging Face Space nhận camera qua WebRTC). Nguồn: [faq.md](https://github.com/pollen-robotics/microduck/blob/main/docs/faq.md).
- **Telemetry:** robot gửi dữ liệu sử dụng ẩn danh, có cách tắt. Nguồn: [telemetry.md](https://github.com/pollen-robotics/microduck/blob/main/docs/robot/telemetry.md).

## 6. License

| Phần | License | Nguồn |
|---|---|---|
| Phần mềm robot, công cụ train, MJCF | Apache-2.0 | [LICENSE](https://github.com/pollen-robotics/microduck/blob/main/LICENSE), [microduck_rl](https://github.com/pollen-robotics/microduck_rl) |
| Lưới 3D `.stl` (dùng cho mô phỏng) | **CC BY-NC-SA 4.0**, không dùng thương mại | [LICENSE-MODELS.md](https://github.com/pollen-robotics/microduck_rl/blob/develop/LICENSE-MODELS.md) |
| CAD và mạch điện | **Không công bố.** Pollen dặn báo chí đừng gọi đây là "phần cứng mở" | [CNX](https://www.cnx-software.com/2026/08/28/microduck-a-duck-like-biped-robot-designed-for-physical-ai-experimentation-and-fun/) (nguồn cấp 2, `TODO` chưa thấy câu này ở trang gốc) |

Theo chính sách license phi thương mại của STLab, các điểm trên không chặn việc dùng. Ghi lại để **xem lại khi làm thương mại**: lưới STL là NC-SA, và không được in clone để bán.

## 7. Liên quan tới STLab

| Tiêu chí | Đánh giá |
|---|---|
| ESP32 | **Không dùng.** Bo là RK3566 chạy Linux và ONNX 50 Hz. Không có tài liệu nào nói chạy được trên ESP32 (`TODO`, đừng giả định) |
| In 3D | Thân robot không mở. Không tự in Microduck được. Chỉ in được phụ kiện như đế, bánh patin, sân chơi |
| Lớp học trẻ em | Hợp làm **demo do giáo viên điều khiển**: tay cầm, thẻ NFC đổi chế độ, robot tự đứng dậy và kêu quạc gây chú ý. Cách dùng thẻ NFC giống ý tưởng hộp kể chuyện NFC. Hãng **không ghi độ tuổi** (`TODO`) |
| Quy tắc "không train model" | Robot có sẵn 7 policy. Dùng model có sẵn thì hợp quy tắc. Train lại cần GPU CUDA, máy STLab không có |
| Mua được không | 399 USD, hiện chỉ ship Bắc Mỹ, EU, UK. Chưa rõ có ship về Việt Nam không và phí thuế bao nhiêu (`TODO`) |
| An toàn | Pack Li-ion **2S** (khoảng 8,4 V khi đầy). Sạc có người trông, không để trẻ tự sạc hoặc tháo pin. Servo kẹp tay được, nhất là khi robot tự đứng dậy. Bo RK3566 có thể nóng tới mức throttle (tài liệu nhắc ngưỡng 95 °C ở SoC); chưa có số nhiệt độ vỏ (`TODO`) |

**Phương án tự in: Open Duck Mini** ([repo](https://github.com/apirrone/Open_Duck_Mini), Apache-2.0, 4.825★)
- Cao khoảng 42 cm khi duỗi chân. STL nằm trong thư mục `print/`, in PLA 15 % infill, riêng đế chân in TPU 40 %. Nguồn: [print_guide.md](https://github.com/apirrone/Open_Duck_Mini/blob/v2/docs/print_guide.md).
- [BOM](https://docs.google.com/spreadsheets/d/1gq4iWWHEJVgAA_eemkTEsshXqrYlFxXAPwO515KpCJc/edit?usp=sharing) tổng khoảng **398 €**. Trong đó 14 servo Feetech STS3215 7,4 V hết 196 €, cộng Raspberry Pi Zero 2W, IMU BNO055 và 2 cell 18650 dùng mạch BMS 2S.
- Repo hub push lần cuối 2026-01-31. Repo runtime vẫn hoạt động (push 2026-11-29) và có image cộng đồng "Supercharged". Hướng dẫn lắp ráp **chưa xong**. Nguồn: [Runtime](https://github.com/apirrone/Open_Duck_Mini_Runtime).
- Hợp với thế mạnh in 3D của STLab. Đổi lại: lắp ráp khó, servo bus đắt, cũng không dùng ESP32.

## 8. Đánh đổi và đề xuất

**Khuyến nghị: chưa mua, chỉ theo dõi.** Chờ ba điều: hãng giao lô đầu, có kênh mua về Việt Nam, SDK hoặc app ra bản chính thức (roadmap đang ghi thiếu).

| Lựa chọn | Lợi | Hại |
|---|---|---|
| Mua Microduck (khi ship được về VN) | Có sẵn, đi ổn định, nhiều trò, phần mềm cập nhật OTA, demo đẹp | 399 USD cộng ship và thuế. Không tự sửa hay in thân được. Chưa có SDK cho học sinh lập trình |
| Tự in Open Duck Mini | Mở hoàn toàn, in được, hợp mảng in 3D | Khoảng 398 € linh kiện, hướng dẫn lắp dở dang, chỉnh offset servo khó. Hợp làm dự án của STLab hơn là bài cho trẻ |
| Không làm | Không tốn tiền | Bỏ lỡ một demo "robot học bằng AI" hấp dẫn |

**Bước tiếp theo đề xuất:**
1. Hỏi Pollen hoặc đại lý (OpenELAB, Seeed?) xem có ship về Việt Nam không (`TODO`).
2. Muốn thử mà chưa tốn tiền: chạy `scripts/duck-sim` hoặc `infer_policy.py` bằng CPU trên máy STLab để xem robot trong MuJoCo. Cần thử xem máy yếu có chạy nổi không (`TODO`).
3. Nếu Tuan muốn một robot 2 chân tự in thì mở dự án riêng dựa trên Open Duck Mini. Bước 0 là duyệt dáng, sau đó tra servo STS3215 trong fit-library.

## 9. Ghi chú: "Google Duck" (đề cũ)

Không tìm thấy dự án nào của Google tên "Duck" (không có `github.com/google/*duck*`, cũng không có trong Google Labs). Thứ gần nhất là video **"Gemma Playground: Robot Duck"** trên kênh Google for Developers ([YouTube](https://www.youtube.com/watch?v=pLwB_63yUBY)): Google cho Open Duck Mini chạy Gemma 4 E2B ngay trên robot. Theo bài cấp 2 [CircuitDigest](https://circuitdigest.com/news/google-gemma-4-e2b-runs-locally-on-robot-duck), demo chạy trên Raspberry Pi 5 và Jetson Orin Nano, dùng Parakeet để nhận giọng nói và Kokoro để đọc. Ngoài ra Paul Ruiz (Google AI) có viết bài nối Open Duck Mini với Gemini Live ([DEV](https://dev.to/googleai/coding-a-robots-personality-hri-with-the-open-duck-mini-animations-vibe-coding-and-gemini-live-1hh9), repo [Open_Duck_Mini_Animator](https://github.com/PaulTR/Open_Duck_Mini_Animator)).

## 10. Câu hỏi chờ Tuan

- Tuan cần Microduck để làm gì: mua về làm demo lớp học, hay tự làm robot vịt in 3D?
- Có chấp nhận khoảng 399 USD cộng ship và thuế không?

## Bảng nguồn

| # | Nguồn | Loại |
|---|---|---|
| 1 | https://pollen-robotics.com/microduck | Trang chính thức |
| 2 | https://pollen-robotics.com/microduck/blog/introducing-microduck/ | Blog chính thức |
| 3 | https://github.com/pollen-robotics/microduck | Repo gốc |
| 4 | https://github.com/pollen-robotics/microduck/blob/main/docs/design/architecture.md | Docs gốc |
| 5 | https://github.com/pollen-robotics/microduck/blob/main/docs/design/robotd-design.md | Docs gốc |
| 6 | https://github.com/pollen-robotics/microduck/blob/main/docs/project/roadmap.md | Docs gốc |
| 7 | https://github.com/pollen-robotics/microduck/blob/main/docs/faq.md | Docs gốc |
| 8 | https://github.com/pollen-robotics/microduck_rl | Repo gốc |
| 9 | https://github.com/pollen-robotics/microduck_rl/blob/develop/LICENSE-MODELS.md | License gốc |
| 10 | https://www.cnx-software.com/2026/08/28/microduck-a-duck-like-biped-robot-designed-for-physical-ai-experimentation-and-fun/ | Báo cấp 2 (spec pin, RAM, phần cứng không mở) |
| 11 | https://github.com/apirrone/Open_Duck_Mini | Repo gốc (phương án tự in) |
| 12 | https://docs.google.com/spreadsheets/d/1gq4iWWHEJVgAA_eemkTEsshXqrYlFxXAPwO515KpCJc | BOM gốc Open Duck Mini |
| 13 | https://github.com/apirrone/Open_Duck_Mini_Runtime | Repo gốc |
| 14 | https://www.youtube.com/watch?v=pLwB_63yUBY | Video Google for Developers |
| 15 | https://circuitdigest.com/news/google-gemma-4-e2b-runs-locally-on-robot-duck | Báo cấp 2 |
| 16 | https://dev.to/googleai/coding-a-robots-personality-hri-with-the-open-duck-mini-animations-vibe-coding-and-gemini-live-1hh9 | Bài của nhân viên Google |
| 17 | https://www.hackster.io/news/the-diy-alternative-to-microduck-1eb833470f6a | Báo cấp 2 (XGO Duck) |
