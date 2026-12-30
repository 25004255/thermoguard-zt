# Giao tiếp trình duyệt

GET đọc dữ liệu. POST yêu cầu thay đổi trạng thái của phiên mô phỏng dùng chung.

Mở [backend/main.py](../backend/main.py) và dùng bốn tình huống sau để tự kiểm tra.

**GET nào xem tiến trình?**

GET /api/state trả lịch sử và mã phiên.

**Làm sao tránh tải lại mọi mẫu?**

Gửi since và run_id để nhận phần mới.

**Mã 422 nghĩa gì?**

Dữ liệu gửi vào không phù hợp hợp đồng.

**Vì sao chạy một worker?**

Mỗi tiến trình có bộ nhớ riêng và có thể tạo đồng hồ khác.

## Thực hành có đối chứng

Vẽ lại luồng đầu vào → xử lý → kết quả. Đổi một điều kiện, dự đoán phần nào bị ảnh hưởng rồi đối chiếu với mã và kết quả kiểm thử.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
