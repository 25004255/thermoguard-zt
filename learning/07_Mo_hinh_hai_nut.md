# Đầu nối kim loại và vỏ ổ cắm

Plant.advance trong `backend/physics.py` dùng hai nhiệt độ T₁ và T₂. Dòng nhiệt q=G₁₂(T₁−T₂) đi từ kim loại sang vỏ khi T₁>T₂.

- C₁ dT₁/dt = I²R − q
- C₂ dT₂/dt = q − G₂a(T₂−Ta)

Cộng hai phương trình làm q triệt tiêu, phản ánh bảo toàn năng lượng nội bộ. Hàm fastest_tau tính nghịch đảo trị riêng lớn nhất của hệ mất nhiệt. Cảm biến theo nhiệt kim loại với hằng số thời gian 4 giây.

## Ví dụ

T₁=40 °C, T₂=30 °C và G₁₂=1,2 W/K cho q=12 W. Với I=8 A và R=0,1 Ω, kim loại mất ròng 5,6 W dù vẫn có dòng.

## Lỗi thường gặp

Tính lại q sau khi đổi T₁ làm hai nút dùng hai dòng nhiệt khác nhau trong cùng bước.

## Thực hành và kiểm chứng

Chạy test_coupled_plant. Thử Session(42,"normal",vary_capacity=True) để biến thiên nhiệt dung ±3%. So sánh tại cùng tick, giữ hạt và nhiễu cố định.

## Khi ban giám khảo hỏi

Hai nút mô phỏng tích nhiệt và trễ trao đổi nhiệt. Không có dữ liệu thực nghiệm để xác nhận đây là mô hình của một đầu nối cụ thể.
