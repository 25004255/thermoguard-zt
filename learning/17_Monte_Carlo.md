# Lấy mẫu ngẫu nhiên

Monte Carlo chạy nhiều lịch điều kiện có seed để đo mức biến thiên trong giả định đã chọn.

Mở [benchmarks/experiment.py](../benchmarks/experiment.py) và dùng bốn tình huống sau để tự kiểm tra.

**Tại sao ghép theo seed?**

Các chính sách nhận cùng lịch đầu vào.

**Có bao nhiêu lịch đối chứng?**

80 cơ bản cộng 800 stress.

**Vì sao 2.640 dòng không là 2.640 thí nghiệm độc lập?**

Mỗi lịch có ba dòng phụ thuộc nhau.

**Khi nào cần seed mới?**

Sau khi dùng dữ liệu cũ để điều chỉnh mô hình.

## Thực hành có đối chứng

Chọn một trường hợp trong bài. Ghi lại giá trị đầu vào, kết quả dự đoán và kết quả quan sát. Giải thích mọi chênh lệch trước khi thay một tham số trên nhánh thử nghiệm.

[Ôn tập phản biện](27_100_cau_hoi_phan_bien.md)
