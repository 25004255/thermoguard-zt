# ThermoGuard-ZT · Hướng dẫn tiếng Việt
[English](README.md) · 4.0 International Edition · Cosmo Hacks, bảng College+

Sinh viên đi học trong khi xe đang sạc. Đầu nối nóng dần nhưng cảm biến vẫn báo nhiệt độ phòng. Trang cộng đồng cho biết điểm nào đã ngắt, lý do và cách báo người trực. Đây là mô phỏng giáo dục, không điều khiển thiết bị hoặc chứng nhận an toàn.

![Sơ đồ bãi sạc](submission/screenshots/campus-vi1440.png)

## Chạy trên Windows 10 hoặc 11
Cài Python 3.12 kèm launcher. Giải nén dự án. Nhấp **setup.bat** khi có Internet, sau đó **run.bat**. Mở [bản đồ](http://127.0.0.1:8000). Sau cài đặt có thể dùng ngoại tuyến. Dừng bằng Ctrl+C. Xem [xử lý lỗi](docs/troubleshooting.md).

1. Nhấn **VI** để đổi ngôn ngữ. Chọn xe trên bản đồ. EV-04 là vị trí dự phòng.
2. Nhấn **Xem trình diễn**. Theo dõi EV-03 đến lúc có thông báo. Mở hướng dẫn liên hệ, không có tin nhắn thật được gửi. Khi đủ điều kiện, người trực có thể xác minh sửa chữa trong mô phỏng.
3. Mở **Góc kỹ thuật**, bật **Hiện nhiệt độ gốc**, so sánh A/B/C và kiểm tra bằng chứng lúc ngắt. Trong mục ca thất bại, lọc điểm mù và chọn chạy lại.
4. Chạy **test.bat** để kiểm tra mã và **benchmark.bat** để tái lập thí nghiệm. Kết quả trong [benchmarks/results](benchmarks/results/report.md). Hướng dẫn [kiểm thử trình duyệt](docs/testing.md).

![Góc kỹ thuật](submission/screenshots/engineering-vi1440.png)

## Cách đọc
A xét ngưỡng đo, B thêm sai lệch ±6 °C, C thêm dải tham số một nút và biên 2 °C. B và C cần 5 mẫu lệch liên tục cùng phía. Cả ba xử lý mất đo. Mỗi chính sách điều khiển một mô hình hai nút riêng. Nhiệt độ gốc chỉ dùng để đánh giá.

```mermaid
flowchart LR
  P[Plant] --> S[Sensor] --> H[HMAC] --> D[A / B / C] --> C[Controller]
  C -->|I| P
  C --> DB[SQLite]
  P -. T1 .-> E[Evaluation]
  DB --> Web[FastAPI + Chart.js]
  E --> Web
```

**C dT/dt = I²R − G(T − Tₐ)**

| Stress · 800 | A | B | C |
|---|---:|---:|---:|
| 🟠 / 299 | 0 | 22 | 6 |
| ⏱ / 500 | 200 | 398 | 400 |
| S04 · ≥ 57 °C (s) | 568 | 103 | 209 |

🟠 là số lần ngắt nhầm trên lịch lành. ⏱ là số phản ứng sau mốc sự cố, chưa xác nhận đúng nguyên nhân. Dòng cuối so B và C riêng ở nhóm quá nhiệt. C có ít ngắt nhầm hơn B nhưng tổng thời gian nóng ở nhóm này lớn hơn. Cả ba bỏ sót cả 110 lịch điểm mù. Xem [phương pháp](docs/benchmark_methodology.md), [kiến trúc](ARCHITECTURE.md) và [giới hạn](KNOWN_LIMITATIONS.md).

## Tài liệu nhóm
[Giáo trình](learning/00_Bat_dau_tu_dau.md) · [Hồ sơ](submission/SUBMISSION_CHECKLIST.md) · [Phân công cần xác nhận](submission/TEAM_CONTRIBUTIONS.md) · [Đánh giá](FINAL_AUDIT.md)

Nhóm cung cấp tài liệu ban đầu. OpenAI Codex hỗ trợ đáng kể về lập trình, kiểm thử, SVG và tài liệu. Sinh viên phải tự kiểm chứng, ghi phần việc thật và kiểm tra điều kiện dự thi. [Khai báo AI](submission/AI_DISCLOSURE.md) · [Ghi công](docs/third_party_credits.md) · [Giấy phép MIT](LICENSE)
