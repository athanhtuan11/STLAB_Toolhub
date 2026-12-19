# missing-lego – in bù chi tiết LEGO bị mất

Dự án nhỏ: in thay các chi tiết LEGO bé làm mất, dùng model cộng đồng, chỉnh khe cho vừa máy A1 + PETG.
Model cộng đồng để ở `source/` (không sửa), bản đã chỉnh ở `print/`. File .3mf chỉ để trên máy (không commit).

## Chi tiết
| Chi tiết | Nguồn | Chỉnh | File in | Cắt lớp |
|---|---|---|---|---|
| Tấm tròn 2×2 lỗ trục (3032a/4032a) | MakerWorld, tác giả kevinhage (Standard Digital File License – chỉ dùng cá nhân, không bán) | lỗ chữ thập **rộng cánh 1,6 → 1,8** (+0,1/bên, Tuan 2026-12-19: in bản gốc trục cắm quá chặt), đầu cánh giữ cung Ø4,8, sâu 1,6 (z −0,8…0,8) | `print/round-plate-2x2-axle-3032a-cross-1.8.3mf` (2 cái) | PASS 0,20 mm, ~14 ph, 1,18 g PETG |

Cách chỉnh: trừ khối chữ thập 1,8 (cắt bởi trụ r 2,4) khỏi lưới gốc bằng manifold3d, ghi lưới mới vào đúng `object_1.model` của .3mf gốc (giữ cài đặt in của tác giả).

## Câu hỏi chờ Tuan
- In bản 1,8 xong: trục chữ thập cắm **vừa / còn chặt / lỏng**? Còn chặt thì tăng tiếp 0,1–0,2.
