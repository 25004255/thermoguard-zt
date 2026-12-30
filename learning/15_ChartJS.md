# Đọc đồ thị

Chart.js vẽ chuỗi mẫu theo giây. Chú giải bật tắt đường để so sánh.

Mở [web/js/charts.js](../web/js/charts.js) và dùng bốn tình huống sau để tự kiểm tra.

**Nét đứt nhiệt độ thật đến từ đâu?**

Từ nút đầu nối của mô hình hai nút.

**Vùng tô xanh là gì?**

Dải dự kiến theo tham số mô hình.

**Vì sao không nối qua khoảng mất dữ liệu?**

Nối qua sẽ che khuất thời gian không có phép đo.

**Vì sao phải hủy đồ thị khi đổi trang?**

Tránh giữ trình xử lý và canvas không còn dùng.

## Thực hành có đối chứng

Vẽ lại luồng đầu vào → xử lý → kết quả. Đổi một điều kiện, dự đoán phần nào bị ảnh hưởng rồi đối chiếu với mã và kết quả kiểm thử.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
