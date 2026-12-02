# Phân tích và thiết kế: nhật ký quẹt thẻ Viettel Tower

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 | k (int > 0) | min(k, n) lượt mới nhất: <i>. <HH:MM> \| <mã thẻ> (k > n in hết) | k sai/không dương: Lỗi: Số lượt phải là số nguyên dương |
| 2 | card (str, VT + 4 số), time_text (str, HH:MM) | Đã ghi lượt <MÃ> lúc <HH:MM>. Tổng <n> lượt. | Sai thẻ: Lỗi: Mã thẻ phải gồm VT và 4 chữ số<br>Sai giờ: Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59<br>Giờ lùi: Lỗi: Giờ quẹt không được sớm hơn lượt trước |
| 3 (2 tra cứu) | 1: card (str)<br>2: không nhập | 1: Thẻ <MÃ> quẹt <số> lượt.<br>2: Giờ đông nhất: <HH>:00-<HH>:59 với <số> lượt. | Sai mã thẻ: Lỗi: Mã thẻ phải gồm VT và 4 chữ số<br>Nhật ký rỗng: Nhật ký hiện đang trống |
| 4 | Không nhập (n = 20k, 40k, 80k) | Bảng thời gian (ms) và tỉ lệ (x...) so với n trước | Đo lặp 10 lần bằng timeit để giảm nhiễu |
| Menu chính, menu phụ | Lựa chọn (str) | Menu chính 5: Đã lưu nhật ký. Tạm biệt! và thoát | Menu chính sai: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.<br>Menu phụ sai: Lựa chọn không hợp lệ |

## 2. Luồng chương trình

1. Khởi tạo logs = make_logs().
2. Lặp vô hạn: in menu chính, đọc lựa chọn 1–5.
   - 1: nhập k → kiểm tra số nguyên dương → gọi latest(logs, k) và in.
   - 2: nhập thẻ, giờ → gọi add_swipe(logs, card, time_text); bắt ValueError để in Lỗi: ....
   - 3: in menu phụ; 1 gọi count_card, 2 gọi busiest_hour, khác thì báo sai.
   - 4: gọi benchmark(SIZES) và in bảng kèm tỉ lệ tăng.
   - 5: in Đã lưu nhật ký. Tạm biệt! và thoát.
   - Khác: báo lựa chọn không hợp lệ, hỏi lại.

## 3. Big-O

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| Xem k lượt (latest) | O(min(n, k)) | O(min(n, k)) | Duyệt ngược tối đa k phần tử cuối và sao chép sang list mới. |
| Ghi lượt (add_swipe) | O(1) | O(1) | Kiểm tra chuỗi cố định, so với logs[-1] và append cuối list. |
| Đếm theo thẻ (count_card) | O(n) | O(1) | Duyệt tuần tự n lượt để so sánh mã thẻ, chỉ dùng 1 biến đếm. |
| Giờ đông nhất (busiest_hour) | O(n) | O(1) | Duyệt n lượt cộng vào list cố định 24 giờ, rồi tìm max trên 24 phần tử. |

## 4. Số đo trên máy của bạn

| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---|---|---|
| 20.000 | 1.55 | 1.88 |
| 40.000 | 2.61 (x1.7) | 3.52 (x1.9) |
| 80.000 | 6.42 (x2.5) | 7.72 (x2.2) |

Nhận xét:
- Khi n gấp đôi, thời gian tăng xấp xỉ **2 lần** (từ 20.000 lên 80.000 tăng ~4.1 lần), khớp với độ phức tạp tuyến tính O(n).
- Không kết luận từ một lần chạy vì kết quả đơn lẻ dễ bị nhiễu bởi tiến trình nền của hệ điều hành, cache và bộ thu gom rác Python; cần đo lặp nhiều lần bằng timeit.
