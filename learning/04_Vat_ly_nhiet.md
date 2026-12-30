# Cân bằng năng lượng ở đầu nối

Trong `backend/physics.py`, công suất phát nhiệt do điện trở là I²R. Nhiệt truyền ra theo G(T−Ta). Lấy công suất ròng chia nhiệt dung C để được tốc độ thay đổi nhiệt độ.

| Đại lượng | Đơn vị | Ý nghĩa |
|---|---|---|
| I, R | A, Ω | Dòng điện, điện trở |
| G | W/K | Khả năng truyền nhiệt |
| C | J/K | Năng lượng để tăng một kelvin |
| T−Ta | K | Độ chênh nhiệt với môi trường |

Chênh lệch 1 °C bằng 1 K. Tham số trong Model chỉ có tính minh họa.

## Ví dụ

8 A qua 0,1 Ω sinh 6,4 W. Với T cao hơn Ta 10 K và G bằng 0,4 W/K, công suất ròng còn 2,4 W. Nhiệt dung 48 J/K cho tốc độ 0,05 K/s.

## Lỗi thường gặp

Nhầm nhiệt dung với độ dẫn nhiệt. Nhiệt dung ảnh hưởng tốc độ, còn dẫn nhiệt ảnh hưởng cả mức cân bằng.

## Thực hành và kiểm chứng

Thay 8 A bằng 4 A trong phép tính, sau đó gọi euler(40,4,30,1,Model()). Nhiệt phải giảm 0,05 °C sau một bước.

## Khi ban giám khảo hỏi

Khi dòng giảm một nửa, công suất I²R chỉ còn một phần tư nếu điện trở giữ nguyên.
