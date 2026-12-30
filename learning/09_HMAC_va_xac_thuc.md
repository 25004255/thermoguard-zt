# Xác thực bản tin

HMAC dùng khóa bí mật dùng chung để kiểm tra nguồn và tính toàn vẹn của chuỗi byte.

Mở [backend/monitor.py](../backend/monitor.py) và dùng bốn tình huống sau để tự kiểm tra.

**Vì sao số đo đã ký vẫn sai?**

Cảm biến kẹt vẫn có thể phát dữ liệu hợp lệ.

**Khóa tồn tại bao lâu?**

Bộ mô phỏng sinh khóa trong bộ nhớ cho phiên và không lưu khóa vào Git.

**Vì sao xét tick sau xác thực?**

Một bản tin hợp lệ có thể đã cũ hoặc bị gửi lặp.

**Khi mất gói, có dùng lại dòng cuối không?**

Không. Phần quan sát bị thiếu không thể được suy ra chỉ từ mẫu cuối.

## Thực hành có đối chứng

Vẽ lại luồng đầu vào → xử lý → kết quả. Đổi một điều kiện, dự đoán phần nào bị ảnh hưởng rồi đối chiếu với mã và kết quả kiểm thử.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
