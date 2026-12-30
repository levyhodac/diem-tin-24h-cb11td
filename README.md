# Điểm tin 24h

Trang điểm tin hằng ngày dạng báo lật, chữ to, dễ đọc trên điện thoại. Dành cho cô chú anh chị CB11TĐ.

- **Trang chọn báo:** https://levyhodac.github.io/diem-tin-24h-cb11td/
- **Tin soạn sẵn để gửi Zalo:** https://levyhodac.github.io/diem-tin-24h-cb11td/zalo.html
- **Nhật ký lấy tin:** https://levyhodac.github.io/diem-tin-24h-cb11td/trang-thai.txt

## Việc làm mỗi ngày
1. Mở trang tin soạn sẵn, xem đúng ngày hôm nay chưa.
2. Bấm **Sao chép**, dán vào Zalo rồi gửi.

Báo tự tạo khoảng 5:47 sáng (giờ Việt Nam), có hôm trễ. Muốn tạo lại ngay: **Actions → Tao bao hang ngay → Run workflow**.

## Nguồn tin
| Nguồn | Cách lấy | Số tin |
|---|---|---|
| Cổng thông tin điện tử Đảng Cộng sản Việt Nam | Đọc trang danh sách bài, tin trong 7 ngày | 12 |
| Báo Thanh Niên | RSS, tin trong 26 giờ | 16 |
| Báo Tuổi Trẻ | RSS, tin trong 26 giờ | 16 |
| Báo Nhân Dân | RSS, tin trong 26 giờ | 16 |

## Các file
| File | Công dụng |
|---|---|
| `build.py` | Lấy tin, tạo báo và tin Zalo. Phần đầu file là chỗ chỉnh |
| `mau.html` | Mẫu cuốn báo lật và thanh Tùy chỉnh |
| `mau-chon.html` | Mẫu trang chọn báo |
| `mau-zalo.html` | Mẫu trang tin soạn sẵn |
| `be-co.js` | Bé Cò Đưa Tin: hình vẽ, lời chào và các mẹo (dòng `MEO`) |
| `tuy-chinh.js` | Thanh Tùy chỉnh, dùng chung mọi trang |
| `hinh-nen.js` | Danh sách 6 hình nền và phần cho người đọc tự đổi |
| Các file `.webp` | Ảnh nền |
| `page-flip.js` | Thư viện lật trang StPageFlip 2.0.7 (giấy phép MIT) |
| `.github/workflows/hang-ngay.yml` | Hẹn giờ chạy |
| `docs/` | Các số báo đã tạo, đừng xóa |

## Muốn chỉnh
- **Thêm, bớt, đổi thứ tự báo:** sửa mục `BAO` trong `build.py`.
- **Số tin trong tin Zalo:** `SO_TIN_ZALO` trong `build.py`.
- **Giờ chạy:** dòng `cron` trong `hang-ngay.yml`, tính theo giờ quốc tế (giờ Việt Nam trừ 7).
- **Màu, font, cỡ chữ mặc định:** mục `MAC` trong `tuy-chinh.js`.

Sửa xong nhớ chạy lại workflow.

## Khi có lỗi
- **Một báo ghi "Hôm nay chưa lấy được tin":** xem nhật ký lấy tin. Các báo khác không bị ảnh hưởng.
- **Trang vẫn là ngày hôm trước:** đợi thêm, hoặc tự bấm Run workflow.
- **Actions có dấu ✗ đỏ:** bấm vào xem dòng báo lỗi. Số báo cũ vẫn mở được.

## Bản quyền
Tiêu đề và đoạn dẫn thuộc về các báo, mỗi tin đều có link bài gốc. Nhân vật **Cò Đưa Tin CB11TĐ** được tạo riêng cho trang này, vui lòng không sao chép hoặc dùng lại khi chưa được đồng ý.

Đây là bản điểm tin nội bộ, phi thương mại, không phải trang chính thức của các báo.
