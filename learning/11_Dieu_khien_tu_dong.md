# Điều khiển theo trạng thái

Máy trạng thái ghi nhớ việc ngắt dù nhiệt độ đã giảm.

Mở [backend/monitor.py](../backend/monitor.py) và dùng bốn tình huống sau để tự kiểm tra.

**Tại sao cảnh báo trước ngắt?**

Cần thêm bằng chứng khi lệch chưa đủ năm mẫu.

**Ngắt tại tick 327 có tác dụng lúc nào?**

Dòng về 0 ở bước 328.

**Vì sao RECOVERY chưa sạc?**

Đang đợi xác minh bảo trì bằng tay.

**Nếu cảm biến mất liên tục thì sao?**

Không có đủ mẫu mới để cho phép xác nhận.

## Thực hành có đối chứng

Chọn một trường hợp trong bài. Ghi lại giá trị đầu vào, kết quả dự đoán và kết quả quan sát. Giải thích mọi chênh lệch trước khi thay một tham số trên nhánh thử nghiệm.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
