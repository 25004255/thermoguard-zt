# Bắt đầu từ một lần chạy

Mục tiêu đầu tiên là giải thích được một lần ngắt dòng mô phỏng. Trên Windows có Python 3.12, mở PowerShell ở thư mục chứa README, chạy từng lệnh sau. Cần mạng cho lần cài thư viện đầu.

```powershell
.\setup.bat
.\test.bat
.\run.bat
```

Mở http://127.0.0.1:8000 trong trình duyệt. Giữ cửa sổ máy chủ mở. Dùng Ctrl+C khi xong. Đọc bài 01–03 rồi chia nhóm theo bài 28–30. Đổi vai sau mỗi lượt để người khác có thể tái lập thao tác.

## Ví dụ

Chạy demo, chọn EV-03 và so sánh A với C sau giây 300. Ghi lại thời điểm quyết định và mẫu đầu có dòng bằng 0 sau đó.

## Lỗi thường gặp

Đóng máy chủ làm giao diện mất dữ liệu. Ảnh giao diện không thay thế được tệp cấu hình hay mã nguồn.

## Thực hành và kiểm chứng

Đổi tốc độ hiển thị rồi chạy lại với cùng hạt số ngẫu nhiên. Đối chiếu tick của quyết định trong hai bản xuất. Nếu khác, kiểm tra kịch bản, can thiệp thủ công và phiên bản mã.

## Khi ban giám khảo hỏi

Bản mẫu chạy cục bộ trên dữ liệu tổng hợp. Mọi hành động điều khiển chỉ tác động lên biến trong chương trình.
