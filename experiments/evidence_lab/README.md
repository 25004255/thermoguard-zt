# ThermoGuard-ZT 4.0 • Evidence Lab
Bản thí nghiệm độc lập cho nhóm Cosmo Hacks. Mở report.html bằng trình duyệt. Để chạy lại trên Windows với Python 3.12, giải nén rồi mở PowerShell trong thư mục chứa lab.py.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe lab.py
Start-Process report.html
```

## Câu hỏi
Khi hệ thống tản nhiệt khác mô hình danh định, có thể giảm số lần ngắt nhầm mà vẫn giữ được khả năng nhận ra số đo bất hợp lý không?

Mỗi seed chạy cùng một đầu nối ảo với ba chính sách và một quỹ đạo tham chiếu không ngắt. Mỗi chính sách có nhiệt độ riêng sau can thiệp. Nhiễu, tải yêu cầu và lịch lỗi giống nhau. Các lượt dài 900 giây, bước Euler 1 giây. Sự cố bắt đầu ở giây 300. Giá trị ngưỡng 57°C chỉ để mô phỏng, không dùng cho thiết bị thật. Sau quyết định, dòng bằng 0 từ bước tiếp theo đến hết lượt.

- A kiểm tra nhiệt độ đo. Cả ba ngắt khi chạm ngưỡng hoặc mất số đo 8 giây.
- B bổ sung kiểm tra lệch khỏi dự đoán danh định hơn 6°C trong 5 mẫu liên tục cùng phía.
- C bổ sung kiểm tra nằm ngoài dải dự kiến thêm 2°C trong 5 mẫu liên tục cùng phía. Dải thay đổi theo dòng và lịch sử nhiệt. Đây là khoảng mô hình, không phải khoảng tin cậy thống kê.
- Mô hình một nút dự đoán từ dòng và nhiệt độ phòng. Bản C chạy hai biên Euler, dùng R từ 0,09 đến 0,11 Ω, G từ 0,32 đến 0,52 W/K, C từ 39 đến 60 J/K. Với nhiệt độ phòng cố định và đầu nối không lạnh hơn phòng, cận dưới dùng công suất thuần thấp nhất, cận trên dùng cao nhất. Chọn nhiệt dung theo dấu công suất. Mô hình thật giả lập có hai nút nên không được giả định luôn nằm trong dải này.

## Đọc dữ liệu
core.csv gồm 80 bộ điều kiện × 3 chính sách. Lọc A/B để lấy 160 dòng so sánh cơ bản. stress.csv gồm 800 × 3, nhiễu và biến thiên điện trở, tản nhiệt lớn hơn. So sánh theo seed. Mỗi dòng tương ứng một chính sách. Không cộng lượt tham chiếu vào số chính sách.

- stop_s là thời điểm ngắt đầu tiên. Trống nếu không ngắt. post_fault_stop chỉ đếm ngắt sau thời điểm lỗi, không xác minh nguyên nhân. Nếu đã ngắt sớm, xem riêng stop_s ≤ 300. latency_s trống nếu không ngắt sau lỗi.
- hot_s là số giây nhiệt gốc chạm hoặc vượt ngưỡng. reference_hot_s lấy từ quỹ đạo không ngắt. Chỉ nhóm 1–3 với reference_hot_s bằng 0 mới tính ngắt oan. Một lượt nhóm Normal ở bộ stress vượt ngưỡng nên mẫu số là 299. downtime_pct chỉ tính trên lượt bình thường, luôn có nhu cầu sạc.
- Trong bộ stress, B ngắt nhầm 22/299, C 6/299 và A 0/299. Ở nhóm Overheat, tổng thời gian nóng của B là 103 giây, C là 209 giây trên 100 lượt. C có đánh đổi. Không tuyên bố C luôn tốt hơn. Bốn lượt có ngắt sớm ở B trên toàn bộ 800 bộ điều kiện.
- Ca Blind spot giữ số đo ở mức gần nhiệt độ ổn định danh định. Cả ba đều có thể bỏ sót. Không suy diễn khả năng phòng cháy thực tế.
- Các thông số là giả định minh họa. Nhóm đã xem kết quả này nên nếu tinh chỉnh tiếp, cần khóa cấu hình và đánh giá trên seed mới. Hai chính sách dùng biên khác nhau. Cần thí nghiệm đối chứng cùng tỷ lệ ngắt nhầm trước khi quy lợi ích cho riêng cấu trúc mô hình.

## Phạm vi
Lab này không thay thế ứng dụng 3.3. Chưa tích hợp HMAC, máy trạng thái phục hồi, FastAPI hoặc bốn điểm sạc. Không có kết nối tới phần cứng. Không có xác nhận hiện trường. Mã dùng NumPy theo giấy phép BSD, xem thông báo giấy phép trong bản NumPy cài đặt. Khai báo AI hỗ trợ sinh mã và tài liệu khi nộp.
