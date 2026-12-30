# Kiến trúc và ranh giới dữ liệu

Kiến trúc là cách chia trách nhiệm giữa các phần mềm. Mỗi điểm sạc có một Session với ba nhánh vật lý độc lập. Một Lab trong `backend/main.py` đồng bộ bốn điểm sạc trên một đồng hồ.

```text
web → FastAPI → Lab → Session → Plant
                      ↓           ↓
                Controller ← Monitor ← Telemetry
                    ↓                 (đã xác thực)
              Audit → SQLite
```

`backend/models.py` quy định các trường được phép truyền. Giá trị nhiệt thật chỉ được ghép vào kết quả sau khi ra quyết định.

## Ví dụ

Một lần Lab.advance tạo 4 × 3 = 12 hàng dữ liệu cùng tick. Số sự kiện có thể bằng 0 nếu trạng thái không đổi.

## Lỗi thường gặp

Dùng chung một Plant cho cả ba chính sách khiến việc ngắt của C làm sai cả đối chứng A.

## Thực hành và kiểm chứng

Vẽ lại đường đi của sensor_c. Nếu thêm đồ thị, đọc từ kết quả API và chạy test_engine.py để chắc chắn logic vật lý giữ nguyên.

## Khi ban giám khảo hỏi

Ranh giới quan trọng là đầu vào của Monitor. Nó không chứa mã kịch bản hay nhiệt thật.
