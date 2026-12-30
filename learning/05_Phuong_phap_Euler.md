# Từ phương trình đến từng bước Euler

Euler tiến xấp xỉ T(t+dt) bằng T(t)+dt×f(T(t)). Hàm euler trong `backend/physics.py` dùng độ dốc ở đầu khoảng. Với tải cố định, sai lệch so với cân bằng được nhân với 1−dt/τ qua mỗi bước, trong đó τ=C/G.

check_step yêu cầu 0 < dt ≤ τ để nghiệm một nút tiến đơn điệu. Bước nhỏ hơn thường chính xác hơn. Tốc độ phát lại trên web không đổi dt.

## Ví dụ

Với τ=120 s và dt=1 s, mỗi giây còn 119/120 phần sai lệch trước đó so với cân bằng. Đây là cấp số nhân.

## Lỗi thường gặp

Ổn định chưa bảo đảm chính xác. Khi dt=τ, Euler đến cân bằng ngay một bước, trong khi nghiệm đúng vẫn còn khoảng 36,8% sai lệch.

## Thực hành và kiểm chứng

Mở test_convergence trong tests/test_engine_physics.py. Giữ tổng thời gian 120 giây, tăng 120 lên 240 rồi 480 bước. So sánh với analytical, sau đó thêm trường hợp 960 bước.

## Khi ban giám khảo hỏi

Chúng em kiểm tra cả điều kiện bước thời gian lẫn sai số đối với nghiệm giải tích khi đầu vào cố định.
