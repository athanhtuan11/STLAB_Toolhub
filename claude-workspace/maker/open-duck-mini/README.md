# open-duck-mini – robot vịt 2 chân tự in 3D

**Trạng thái: TẠM DỪNG (Tuan 2026-12-02) – servo khá đắt so với lab, chờ Tuan báo làm tiếp.** Tuan chọn tự in theo Open Duck Mini thay vì mua Microduck (399 USD). GĐ0 – chuẩn bị nguồn,
chưa in, chưa mua linh kiện.

Nguồn gốc: [apirrone/Open_Duck_Mini](https://github.com/apirrone/Open_Duck_Mini) (Apache-2.0, nhánh `v2`),
runtime [Open_Duck_Mini_Runtime](https://github.com/apirrone/Open_Duck_Mini_Runtime). Nghiên cứu nền:
`docs/reports/microduck-research.md` mục phương án tự in.

## Thông tin từ nguồn gốc (chưa đối chiếu lại file gốc – TODO kiểm khi ghim repo)
- Cao ~42 cm khi duỗi chân. STL trong `print/` của repo; thân in PLA 15 % infill, đế chân TPU 40 % (print_guide.md).
- BOM gốc ~398 €: 14 servo bus Feetech STS3215 7,4 V (~196 €), Raspberry Pi Zero 2W, IMU BNO055, 2 cell 18650 + mạch BMS 2S.
- Hướng dẫn lắp ráp của tác giả **chưa xong**; dáng đi dùng policy đã train sẵn của tác giả (không tự train – đúng quy tắc STLab).

## An toàn
- **Pin 2S Li-ion 18650 (~7,4 V danh định, 8,4 V sạc đầy):** chỉ dùng cell có nguồn gốc rõ + BMS 2S; sạc bằng sạc cân bằng,
  có người trông, không sạc qua đêm; cách điện kỹ chỗ hàn; pin phồng/móp thì bỏ. Robot ngã nhiều → hộp pin phải chịu va đập.
- 14 servo STS3215 kéo dòng đỉnh lớn khi đứng dậy/ngã (TODO số A theo datasheet) → dây nguồn + công tắc đủ tải, có cầu chì.
- Servo kẹp ngón tay: học sinh chỉ thao tác khi tắt nguồn.

## Bước tiếp
1. Ghim repo gốc vào `community/` (đọc mã, ghi license `docs/COMMUNITY.md`), đối chiếu BOM + print guide.
2. Bước 0 "Giao diện": ảnh render dáng gốc + đề xuất màu/CMF STLab cho Tuan duyệt.
3. Tra STS3215 trong fit-library; thử in 1 khớp chân (mẫu thử nhỏ) bằng vật liệu Tuan chốt.
4. BOM giá Việt Nam (servo, Pi Zero 2W, BNO055, pin) – TODO.

## Câu hỏi chờ Tuan
- (Để sau, khi Tuan làm tiếp) Mua đủ 14 servo STS3215 ngay hay in + ráp 1 chân thử trước? (196 € là cho **cả 14 servo**, ~14 €/con theo BOM gốc;
  giá Việt Nam TODO.)

## Đã chốt (Tuan 2026-12-02)
- **Vật liệu: PETG**, 2 profile: Bambu PETG Basic (mặc định) + Generic PETG (cuộn hãng khác). Không in PLA theo tác giả →
  lỗ khớp/ổ servo phải **in mẫu thử lại** với PETG (co ngót khác PLA), +0,2 mm theo `maker/CLAUDE.md`; đế chân vẫn TPU.
- **Mục đích: bài học cho các cấp** (mầm non → THPT, mỗi cấp một mức) – giao `edu-researcher` khung bài theo cấp khi có robot chạy.
