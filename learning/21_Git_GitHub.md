# Làm việc theo nhánh

Commit lưu mốc cục bộ. Push đưa mốc lên máy chủ. PR cho phép nhóm xem xét trước khi hợp nhất.

Mở [.github/workflows/tests.yml](../.github/workflows/tests.yml) và dùng bốn tình huống sau để tự kiểm tra.

**Nhánh tích hợp là gì?**

develop.

**Lệnh kiểm tra thay đổi chưa ghi?**

git status và git diff.

**Vì sao không đưa .venv vào Git?**

Thư viện có thể tái tạo và phụ thuộc máy.

**Kiểm thử cục bộ có chứng minh Actions xanh không?**

Không, phải xem kết quả trên GitHub.

## Thực hành có đối chứng

Vẽ lại luồng đầu vào → xử lý → kết quả. Đổi một điều kiện, dự đoán phần nào bị ảnh hưởng rồi đối chiếu với mã và kết quả kiểm thử.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
