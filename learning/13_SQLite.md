# Nhật ký SQLite

SQLite lưu sự kiện theo bước chuyển trạng thái, không ghi mọi điểm trên đồ thị.

Mở [backend/storage.py](../backend/storage.py) và dùng bốn tình huống sau để tự kiểm tra.

**Vì sao dùng khóa ghép?**

Một bước có thể thay đổi nhiều chính sách và vị trí.

**Reset xóa gì?**

Thay phiên trong bộ nhớ, giữ nhật ký trên đĩa.

**Đọc lịch sử cũ bằng cách nào?**

GET /api/events với run_id cũ, limit và offset.

**Vì sao cần chỉ mục?**

Truy vấn theo phiên và thứ tự đỡ phải quét toàn bộ bảng.

## Thực hành có đối chứng

Thử giải thích ví dụ thứ hai trong 30 giây cho bạn cùng nhóm. Đề xuất một thay đổi, nêu cách kiểm tra trước và sau, cùng một giới hạn vẫn còn.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
