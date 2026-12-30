# Thuật ngữ cốt lõi

Seed là giá trị khởi tạo. Tick là bước thời gian. Latch là chốt nhớ. Replay là chạy lại dữ liệu từ cấu hình.

Mở [docs/benchmark_methodology.md](../docs/benchmark_methodology.md) và dùng bốn tình huống sau để tự kiểm tra.

**Latency là gì?**

Thời gian từ mốc sự cố tới phản ứng đủ điều kiện.

**Downtime là gì?**

Tỷ lệ thời gian mất sạc dù còn nhu cầu theo quy ước báo cáo.

**Counterfactual có vai trò gì?**

Quỹ đạo thụ động cho biết điều gì xảy ra nếu không ngắt.

**False isolation là gì?**

Ngắt không cần thiết trong lịch được phân loại lành theo đối chứng.

## Thực hành có đối chứng

Vẽ lại luồng đầu vào → xử lý → kết quả. Đổi một điều kiện, dự đoán phần nào bị ảnh hưởng rồi đối chiếu với mã và kết quả kiểm thử.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
