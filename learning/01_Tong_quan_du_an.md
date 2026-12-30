# Nhiệt độ nào đáng tin?

Đầu nối có thể nóng trong khi số đo vẫn thấp. Mục tiêu nghiên cứu là xem dòng điện và nhiệt độ môi trường có giúp phát hiện sự bất nhất ấy không. Xem `backend/engine.py` tạo quan sát và `backend/monitor.py` ra quyết định.

| Chính sách | Bằng chứng bổ sung ngoài ngưỡng nóng chung |
|---|---|
| A | Không có |
| B | Sai lệch khỏi dự báo danh định |
| C | Khoảng nhiệt khả dĩ có thêm dung sai đo |

Cả ba cùng xử lý mất dữ liệu. Hiệu quả phải xét cả thời gian nóng và việc ngắt nhầm.

## Ví dụ

Ở S06, dòng tăng nhưng số đo kẹt gần môi trường. Dự báo tăng dần. B hoặc C có thể thấy mâu thuẫn trước khi A có căn cứ phản ứng.

## Lỗi thường gặp

Kết luận cảm biến chắc chắn hỏng chỉ vì mô hình dự đoán khác. Sai số tham số cũng có thể gây chênh lệch.

## Thực hành và kiểm chứng

Đổi từ S06 sang S08 rồi bật nhiệt thật mô phỏng. Chỉ ra bằng chứng mà người đánh giá thấy nhưng bộ phát hiện không có.

## Khi ban giám khảo hỏi

Đây là thí nghiệm so sánh cách giám sát. Hiệu quả ngoài đời vẫn chưa được đo.
