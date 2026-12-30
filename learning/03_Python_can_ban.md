# Đọc Python bằng một phiên mô phỏng

Lớp mô tả cách tạo đối tượng. Thuộc tính lưu trạng thái, phương thức thực hiện hành động. Trong `backend/engine.py`, mỗi lần gọi step làm đồng hồ tăng một giây. Kết quả là dict, tức bảng ánh xạ khóa đến giá trị.

Chạy `.\.venv\Scripts\python.exe` rồi nhập đoạn sau.

## Ví dụ

```python
from backend.engine import Session
run = Session(42, "normal")
frame = run.step()
row = frame["policies"]["B"]
if row["sensor_c"] is not None:
    print(round(row["sensor_c"], 2))
```

None biểu thị vắng số đo. Pydantic trong models.py kiểm tra kiểu khi tạo bản tin.

## Lỗi thường gặp

Dùng if value để kiểm tra vắng dữ liệu sẽ bỏ qua cả 0. Gọi step trong từng lần đọc hàng lại chuyển thời gian.

## Thực hành và kiểm chứng

Đổi kịch bản thành missing_sensor. Lặp 301 lần từ một phiên mới, kiểm tra tick cuối bằng 301 và sensor_c là None. Đọc điều kiện dừng trong step.

## Khi ban giám khảo hỏi

Bốn đối tượng Session giữ trạng thái riêng. Khóa A, B, C giúp so sánh đúng các hàng cùng giây.
