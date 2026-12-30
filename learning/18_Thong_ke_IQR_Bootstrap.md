# Phân vị và lấy mẫu lại

IQR là Q3 − Q1. Bootstrap lấy mẫu lại có hoàn lại từ các cặp, trong từng nhóm kịch bản.

Mở [benchmarks/metrics.py](../benchmarks/metrics.py) và dùng bốn tình huống sau để tự kiểm tra.

**Vì sao trung vị chênh lệch bằng 0?**

Nhiều lịch không tạo khác biệt về thời gian nóng.

**Trung bình stress B trừ C là bao nhiêu?**

4,656 giây mỗi lịch.

**Khoảng 95% của trung bình ghép cặp?**

Từ 4,479 tới 4,845 giây theo giao thức đã chạy.

**Có thể suy rộng ra bãi xe thật không?**

Không, khoảng này chỉ phản ánh phân bố mô phỏng.

## Thực hành có đối chứng

Vẽ lại luồng đầu vào → xử lý → kết quả. Đổi một điều kiện, dự đoán phần nào bị ảnh hưởng rồi đối chiếu với mã và kết quả kiểm thử.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
