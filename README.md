# Mô phỏng Nhà hàng Thủy Tạ (Hồ Gươm) – Đa luồng Python

Chương trình mô phỏng hoạt động chế biến món ăn của nhiều đầu bếp song song sử dụng lập trình đa luồng (`threading.Thread`), hàng đợi FIFO an toàn luồng (`queue.Queue`), và đồng bộ dữ liệu (`threading.Lock`).

## Chức năng chính
- Khởi tạo danh sách món ăn (mã tên, thời gian chế biến ngẫu nhiên 1–5 giây) vào hàng đợi FIFO.
- Tùy chỉnh số lượng đầu bếp và số lượng món ăn có kiểm tra dữ liệu đầu vào (hoạt động an toàn cả khi số đầu bếp lớn hơn số món ăn).
- Các đầu bếp hoạt động song song, tự động lấy món tiếp theo khi rảnh và kết thúc an toàn khi hết món.
- Ghi nhật ký chế biến chi tiết ra tệp `restaurant_log.txt`.
- Bảo vệ dữ liệu thống kê dùng chung bằng `threading.Lock()` (không giữ khóa trong quá trình `time.sleep()`) và in bảng thống kê kết quả cuối cùng.

## Cách chạy
```bash
python nhahangg.py
```
