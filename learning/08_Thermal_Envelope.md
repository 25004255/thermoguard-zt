# Dải nhiệt khả dĩ

ThermalEnvelope.advance trong `backend/physics.py` lan truyền cận dưới và trên của mô hình một nút. Giả sử R∈[0,09; 0,11], G∈[0,32; 0,52], C∈[39; 60]. Hệ số của nhiệt độ cũ là 1−dtG/C ≥ 0. Vì vậy chỉ cần tìm cực tiểu ở đầu thấp và cực đại ở đầu cao.

Chọn G tùy dấu T−Ta, rồi chọn C theo dấu công suất ròng. Monitor mở rộng hai phía thêm 2 °C trước khi so với số đo. Dung sai này không cộng dồn qua các bước.

## Ví dụ

Khi T thấp hơn Ta, G lớn làm T tăng nhanh. Để tính cận dưới lúc đó phải dùng G nhỏ. Với công suất âm, C nhỏ cho độ giảm lớn hơn.

## Lỗi thường gặp

Gọi dải này là khoảng tin cậy 95%. Phép tính không dùng phân phối xác suất hay tần suất bao phủ.

## Thực hành và kiểm chứng

Đọc test_interval_enclosure_under_changing_ambient. Tăng số lần đổi nhiệt môi trường và kiểm tra low ≤ T ≤ high cho từng bước. Nếu đổi miền tham số phải kiểm tra lại dt.

## Khi ban giám khảo hỏi

Dải có cơ sở toán học cho mô hình danh định rời rạc. Vật thể hai nút và cảm biến trễ có thể nằm ngoài dải.
