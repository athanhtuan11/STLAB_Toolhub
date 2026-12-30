# camera-install – dịch vụ lắp camera cho khách

Có trên GitHub (Tuan quyết 2026-12-30, biết repo công khai và file có giá mua, mức lãi). Báo giá là **đơn riêng**, không gộp với tủ bơm.

## Công thức (Tuan chốt 2026-12-30)
```
Wi-Fi:   vật tư × 1,3 + công 250.000 đ/camera (trong nhà 150.000 đ)
Có dây:  phụ kiện, dây × 1,3
         + camera, đầu ghi, bộ chia mạng, ổ cứng × 1,1
         + công 350.000 đ/camera + 200.000 đ cài đầu ghi
```
Làm tròn 50.000 đ, chưa VAT, chưa tính đi lại. Bảo hành công lắp 12 tháng. **Có dây: chỉ báo khách khi đã có giá đại lý.**

## Thư mục
| Chỗ | Nội dung |
|---|---|
| `camera-quote.xlsx` | `Nhap` (số lượng) · `Don gia` (giá mua) · `Bao gia khach` · `Lich su gia` |
| `images/` | Ảnh vật tư, tên `<mã>.jpg` theo cột Mã trong `Don gia`, vd. `ezviz-h3c-2k.jpg` |
| `quotes/` | PDF đã gửi khách, **không lên git** vì có tên khách; tên `<YYYYMMDD>-<ten-khach>.pdf` |
| `backup/` | Bản cũ, không xóa, chỉ trên máy |

## Cập nhật giá
1. Sheet `Don gia`: sửa Giá mua, Ngày giá, Nơi mua (ô vàng).
2. Sheet `Lich su gia`: thêm 1 dòng (giá cũ → giá mới), không xóa dòng cũ.

## Thêm ảnh
Lưu đúng tên mã vào `images/`, đuôi `.jpg` (ảnh chỉ để trên máy, git bỏ qua theo quy ước `maker/`); ô "mở ảnh" trong `Don gia` tự mở được.

## Báo khách
Nhập số lượng ở `Nhap`, ô Kiểm tra phải "OK", rồi **chỉ xuất PDF sheet `Bao gia khach`**. Không gửi file Excel.

## Mốc thị trường (tra 2026-12-30)
| Gói | Công thức mình (đ) | Nơi khác (đ) |
|---|---|---|
| 1 Wi-Fi ngoài trời + thẻ 64 GB | 1.700.000 | 1.400.000–2.000.000 |
| 4 Wi-Fi ngoài trời | 6.900.000 | 5.900.000–6.600.000 |
| 4 có dây + đầu ghi, 40 m cáp | 12.050.000 | 7.600.000–7.900.000 (Hoàng Long dùng ổ 500 GB) |

## An toàn
Cắt aptomat, thử không còn điện trước khi đấu nguồn 220 V. Hộp nối ngoài trời phải kín nước.

## Câu hỏi chờ Tuan
- Giá đại lý của camera có dây, đầu ghi, bộ chia mạng, ổ cứng?
- Khách đầu tiên lấy mấy camera Wi-Fi?
