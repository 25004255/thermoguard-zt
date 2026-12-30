# Đọc một bước mô phỏng

Theo Session.step từ nhu cầu, cập nhật nhiệt, đo, ký, đánh giá tới trạng thái mới.

Mở [backend/engine.py](../backend/engine.py) và dùng bốn tình huống sau để tự kiểm tra.

**Tại sao tạo trước nhiễu?**

Để thứ tự thực thi không đổi tín hiệu ngoại sinh.

**Dòng yêu cầu có phải dòng thực không?**

Sau ngắt, nhu cầu còn nhưng dòng thực bằng 0.

**Khi nào ghép ground_truth_c?**

Sau khi bộ giám sát và điều khiển ra quyết định.

**Vì sao phải lưu ảnh chụp quyết định?**

Mẫu hiện tại sau nguội khác bằng chứng ban đầu.

## Thực hành có đối chứng

Chọn một trường hợp trong bài. Ghi lại giá trị đầu vào, kết quả dự đoán và kết quả quan sát. Giải thích mọi chênh lệch trước khi thay một tham số trên nhánh thử nghiệm.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
