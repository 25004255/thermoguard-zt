# Ước lượng một nút

Một nút coi toàn bộ đối tượng có nhiệt độ T duy nhất. Monitor sử dụng dòng thực áp dụng và nhiệt môi trường từ Telemetry để cập nhật estimate, độc lập với điện trở ẩn của Plant. Xem Model trong `backend/models.py` và analytical trong `backend/physics.py`.

Với tham số cố định và G>0, T_eq=Ta+I²R/G. Khi đó T(t)=T_eq+(T₀−T_eq)exp(−tG/C).

## Ví dụ

Ta=30 °C, I=8 A, R=0,1 Ω và G=0,4 W/K cho T_eq=46 °C. Nếu bắt đầu ở 30 °C, sau 120 s với C=48 J/K, nghiệm đúng xấp xỉ 40,11 °C.

## Lỗi thường gặp

Đặt lại dự báo bằng số đo sau mỗi giây sẽ che mất sai lệch cần phát hiện. Việc đồng bộ lại chỉ xảy ra sau gián đoạn bản tin.

## Thực hành và kiểm chứng

Tạo Model(capacity_j_k=60.0), so sánh analytical sau 120 giây và mức cân bằng với cấu hình cũ. Kết quả phải nóng chậm hơn và có cùng cân bằng.

## Khi ban giám khảo hỏi

Một nút tạo dự báo dễ kiểm tra. Đối tượng mô phỏng có hai nút để đánh giá sai lệch cấu trúc.
