# Luồng dữ liệu

Mỗi mẫu có phiên, điểm sạc, chính sách, tick và các đại lượng có đơn vị.

Mở [backend/models.py](../backend/models.py) và dùng bốn tình huống sau để tự kiểm tra.

**Đơn vị nhiệt dung là gì?**

J/K.

**Vì sao sensor_c cho phép null?**

Mất đo khác với nhiệt độ bằng 0.

**NaN có hợp lệ không?**

Không, hợp đồng loại số không hữu hạn.

**Bản tin có nhãn kịch bản không?**

Không, trường ngoài hợp đồng bị từ chối.

## Thực hành có đối chứng

Vẽ lại luồng đầu vào → xử lý → kết quả. Đổi một điều kiện, dự đoán phần nào bị ảnh hưởng rồi đối chiếu với mã và kết quả kiểm thử.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
