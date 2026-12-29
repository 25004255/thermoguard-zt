# 100 câu hỏi phản biện và gợi ý trả lời

### 1. Vì sao số đo đã ký vẫn sai?

Cảm biến kẹt vẫn có thể phát dữ liệu hợp lệ.

### 2. Khóa tồn tại bao lâu?

Bộ mô phỏng sinh khóa trong bộ nhớ cho phiên và không lưu khóa vào Git.

### 3. Vì sao xét tick sau xác thực?

Một bản tin hợp lệ có thể đã cũ hoặc bị gửi lặp.

### 4. Khi mất gói, có dùng lại dòng cuối không?

Không. Phần quan sát bị thiếu không thể được suy ra chỉ từ mẫu cuối.

### 5. Đo 31, dự kiến 40 thì r bằng bao nhiêu?

−9 °C, thấp hơn dự kiến.

### 6. Vì sao phải giữ dấu?

Hai hướng sai lệch liên tiếp không củng cố cùng một giả thuyết.

### 7. B có ngắt khi r đúng 6 không?

Không theo độ lệch, điều kiện là vượt biên.

### 8. Năm mẫu âm chứng minh hỏng cảm biến không?

Không, sai tham số tản nhiệt cũng có thể gây lệch.

### 9. Tại sao cảnh báo trước ngắt?

Cần thêm bằng chứng khi lệch chưa đủ năm mẫu.

### 10. Ngắt tại tick 327 có tác dụng lúc nào?

Dòng về 0 ở bước 328.

### 11. Vì sao RECOVERY chưa sạc?

Đang đợi xác minh bảo trì bằng tay.

### 12. Nếu cảm biến mất liên tục thì sao?

Không có đủ mẫu mới để cho phép xác nhận.

### 13. GET nào xem tiến trình?

GET /api/state trả lịch sử và mã phiên.

### 14. Làm sao tránh tải lại mọi mẫu?

Gửi since và run_id để nhận phần mới.

### 15. Mã 422 nghĩa gì?

Dữ liệu gửi vào không phù hợp hợp đồng.

### 16. Vì sao chạy một worker?

Mỗi tiến trình có bộ nhớ riêng và có thể tạo đồng hồ khác.

### 17. Vì sao dùng khóa ghép?

Một bước có thể thay đổi nhiều chính sách và vị trí.

### 18. Reset xóa gì?

Thay phiên trong bộ nhớ, giữ nhật ký trên đĩa.

### 19. Đọc lịch sử cũ bằng cách nào?

GET /api/events với run_id cũ, limit và offset.

### 20. Vì sao cần chỉ mục?

Truy vấn theo phiên và thứ tự đỡ phải quét toàn bộ bảng.

### 21. Vì sao không vẽ xe ở EV-04?

Bộ điều phối đặt nhu cầu tại đó bằng 0 và dành làm ô trống.

### 22. Chọn xe có thay đổi dòng không?

Không, thao tác chỉ chọn vị trí theo dõi.

### 23. Màu có đủ báo lỗi không?

Không, cần chữ, trạng thái và chỉ dẫn tiếp theo.

### 24. Làm sao thử trên điện thoại?

Đặt khung 390 × 844 rồi kiểm tra cả hai ngôn ngữ.

### 25. Nét đứt nhiệt độ thật đến từ đâu?

Từ nút đầu nối của mô hình hai nút.

### 26. Vùng tô xanh là gì?

Dải dự kiến theo tham số mô hình.

### 27. Vì sao không nối qua khoảng mất dữ liệu?

Nối qua sẽ che khuất thời gian không có phép đo.

### 28. Vì sao phải hủy đồ thị khi đổi trang?

Tránh giữ trình xử lý và canvas không còn dùng.

### 29. Ngôn ngữ đầu là gì?

Tiếng Anh khi chưa lưu lựa chọn.

### 30. Vì sao tải lại vẫn ra tiếng Việt?

Trình duyệt lưu tg-lang trong localStorage.

### 31. Đổi ngôn ngữ có thay seed không?

Không, chỉ thay cách hiển thị.

### 32. Bằng số khóa có đủ kiểm chứng không?

Không, phải kiểm tra nghĩa, dấu và bố cục thực tế.

### 33. Tại sao ghép theo seed?

Các chính sách nhận cùng lịch đầu vào.

### 34. Có bao nhiêu lịch đối chứng?

80 cơ bản cộng 800 stress.

### 35. Vì sao 2.640 dòng không là 2.640 thí nghiệm độc lập?

Mỗi lịch có ba dòng phụ thuộc nhau.

### 36. Khi nào cần seed mới?

Sau khi dùng dữ liệu cũ để điều chỉnh mô hình.

### 37. Vì sao trung vị chênh lệch bằng 0?

Nhiều lịch không tạo khác biệt về thời gian nóng.

### 38. Trung bình stress B trừ C là bao nhiêu?

4,656 giây mỗi lịch.

### 39. Khoảng 95% của trung bình ghép cặp?

Từ 4,479 tới 4,845 giây theo giao thức đã chạy.

### 40. Có thể suy rộng ra bãi xe thật không?

Không, khoảng này chỉ phản ánh phân bố mô phỏng.

### 41. Vì sao thay nhiễu?

Đo khả năng chịu dao động cảm biến.

### 42. Tăng số mẫu xác nhận luôn tốt hơn không?

Có thể giảm cảnh báo thoáng qua nhưng làm tăng trễ.

### 43. Tăng hệ số tải ảnh hưởng thế nào?

Nhiệt Joule tăng theo bình phương dòng khi R cố định.

### 44. Quét từng biến bỏ sót gì?

Tương tác giữa nhiều biến cùng thay đổi.

### 45. Tại sao B ±2 và C cộng 2 không tương đương?

C có thêm độ rộng dải vật lý.

### 46. B ±8 và C cộng 2 cùng ngắt nhầm bao nhiêu?

1 trên 120 lịch lành ở tập phát triển.

### 47. Độ trễ trung vị tương ứng?

49,5 và 22 giây.

### 48. Vì sao chưa thể kết luận C thắng?

Điểm so sánh chọn sau khi xem kết quả và chưa kiểm định ngoài mẫu.

### 49. Nhánh tích hợp là gì?

develop.

### 50. Lệnh kiểm tra thay đổi chưa ghi?

git status và git diff.

### 51. Vì sao không đưa .venv vào Git?

Thư viện có thể tái tạo và phụ thuộc máy.

### 52. Kiểm thử cục bộ có chứng minh Actions xanh không?

Không, phải xem kết quả trên GitHub.

### 53. Vì sao cần cơ sở dữ liệu tạm?

Không làm bẩn lịch sử thật của người chạy.

### 54. Làm sao thử lệnh bắt đầu trùng?

Gọi đồng thời và so run_id.

### 55. Tại sao cần kiểm thử tích hợp?

Hàm đúng riêng lẻ vẫn có thể ghép sai kiểu dữ liệu.

### 56. Làm gì khi test báo lỗi?

Tái hiện, tìm nguyên nhân và sửa trước khi chạy lại.

### 57. Tại sao tạo trước nhiễu?

Để thứ tự thực thi không đổi tín hiệu ngoại sinh.

### 58. Dòng yêu cầu có phải dòng thực không?

Sau ngắt, nhu cầu còn nhưng dòng thực bằng 0.

### 59. Khi nào ghép ground_truth_c?

Sau khi bộ giám sát và điều khiển ra quyết định.

### 60. Vì sao phải lưu ảnh chụp quyết định?

Mẫu hiện tại sau nguội khác bằng chứng ban đầu.

### 61. Đơn vị nhiệt dung là gì?

J/K.

### 62. Vì sao sensor_c cho phép null?

Mất đo khác với nhiệt độ bằng 0.

### 63. NaN có hợp lệ không?

Không, hợp đồng loại số không hữu hạn.

### 64. Bản tin có nhãn kịch bản không?

Không, trường ngoài hợp đồng bị từ chối.

### 65. Bao nhiêu lịch điểm mù bị bỏ sót?

Cả 110 lịch ở mỗi chính sách.

### 66. Ngưỡng 57 °C có dùng thật được không?

Đây chỉ là giả định minh họa.

### 67. Dữ liệu nào có thể giúp phân biệt hai trường hợp?

Một phép đo độc lập đã hiệu chuẩn là hướng cần nghiên cứu.

### 68. Hệ thống đã ngăn cháy chưa?

Không có bằng chứng thực địa hoặc kết nối thiết bị.

### 69. Tính nhiệt Joule với 8 A và 0,10 Ω.

6,4 W.

### 70. Tính hằng số thời gian với C bằng 48 và G bằng 0,4.

120 giây.

### 71. Nhiệt độ cân bằng danh định nếu phòng 30 °C?

46 °C ở 8 A.

### 72. Nếu tắt dòng khi đang ở 46 °C, bước Euler kế tiếp bằng bao nhiêu?

Khoảng 45,867 °C với bước 1 s.

### 73. Tại cân bằng công suất thuần ra sao?

Bằng 0.

### 74. Tại sao chọn nhiệt dung theo dấu?

Chia cho nhiệt dung nhỏ khuếch đại độ lớn của cả hai hướng.

### 75. Nhiệt độ dưới môi trường ảnh hưởng biên G thế nào?

Dấu trao đổi nhiệt đảo nên lựa chọn cực trị phải đổi.

### 76. Biên một nút có bao trùm hai nút không?

Không có bảo đảm như vậy.

### 77. Khi mở tab khác có thêm mô phỏng không?

Không, các tab dùng chung phiên.

### 78. Lý do gắn run_id vào truy vấn gia tăng?

Để nhận lại lịch sử mới khi tab khác reset.

### 79. Một trang ngoại tuyến cần gì?

Máy chủ cục bộ, thư viện đã cài và tài nguyên đóng gói.

### 80. Thông báo có được gửi khi đóng trang không?

Không, chỉ hiện trong ứng dụng.

### 81. Hai nút trao đổi công suất nào?

1,2 lần chênh lệch nhiệt độ theo W.

### 82. Vì sao phải dùng cùng công suất liên nút?

Để nhiệt rời nút này đúng bằng nhiệt vào nút kia.

### 83. Hằng số thời gian cảm biến giả định?

4 giây.

### 84. Gia tốc trình diễn đổi dt không?

Không, chỉ tăng số bước xử lý mỗi giây thật.

### 85. Latency là gì?

Thời gian từ mốc sự cố tới phản ứng đủ điều kiện.

### 86. Downtime là gì?

Tỷ lệ thời gian mất sạc dù còn nhu cầu theo quy ước báo cáo.

### 87. Counterfactual có vai trò gì?

Quỹ đạo thụ động cho biết điều gì xảy ra nếu không ngắt.

### 88. False isolation là gì?

Ngắt không cần thiết trong lịch được phân loại lành theo đối chứng.

### 89. AI tham gia thế nào?

AI hỗ trợ tạo mã, tài liệu và kiểm thử. Nhóm phải mô tả đúng phần đã tự làm.

### 90. Đã phỏng vấn ai chưa?

Chưa có bằng chứng phỏng vấn trong gói này.

### 91. Đánh đổi của C ở nhóm quá nhiệt stress?

C tích lũy 209 giây nóng so với 103 của B.

### 92. Vì sao còn cần người quản lý?

Hạ nhiệt chưa chứng minh lỗi đã được khắc phục.

### 93. Mẫu số 299 đến từ đâu?

Trong 300 lịch stress thuộc ba nhóm đầu, seed 2055 vẫn nóng trên quỹ đạo không can thiệp nên bị loại khỏi nhóm lành.

### 94. Tại sao không gán độ trễ bằng 0 cho lượt bỏ sót?

Không có thời điểm can thiệp. Số 0 lại mang nghĩa phản ứng ngay lập tức.

### 95. Xem lại seed có thay đổi phiên lớp học không?

Không. API dựng một Session riêng cho lượt phát lại.

### 96. Dùng biểu đồ nào để tìm trường hợp cảm biến kẹt?

So đường số đo với dải dự kiến khi dòng khác 0, sau đó bật nhiệt độ gốc để đánh giá.

### 97. Tại sao không chạy demo bằng seed đánh giá?

Để tránh lựa chọn ca minh họa sau khi xem hiệu năng trên bộ đánh giá.

### 98. Hạ nhiệt sau ngắt có chứng minh mô hình dự đoán đúng không?

Không. Can thiệp thay đổi đầu vào nên phải xem cả thời điểm trước ngắt.

### 99. Vì sao báo cả tổng và trung vị thời gian nóng?

Trung vị ít bị ảnh hưởng bởi các ca kéo dài, còn tổng thể hiện toàn bộ gánh nặng trong bộ lịch.

### 100. Giám khảo có thể tự kiểm tra nguồn kết quả như thế nào?

Đọc manifest.json, đối chiếu cấu hình, chạy benchmark.bat rồi so bản ghi CSV theo seed và chính sách.
