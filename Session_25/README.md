# Online Assignment Submission API

API nộp bài tập trực tuyến được xây dựng bằng FastAPI.

## 1. Chức năng

API hỗ trợ sinh viên:

- Nộp bài tập trực tuyến.
- Kiểm tra thông tin sinh viên.
- Kiểm tra bài tập và deadline.
- Giới hạn tối đa 3 lần nộp.
- Kiểm tra phần mở rộng file.
- Kiểm tra kích thước file.
- Tự động đổi tên file để tránh trùng.
- Lưu file theo cấu trúc thư mục riêng.
- Xóa file nếu quá trình lưu thất bại.
- Chỉ ghi nhận submission vào database sau khi lưu file thành công.

## 2. Công nghệ sử dụng

- Python
- FastAPI
- SQLAlchemy
- MySQL
- PyMySQL
- Uvicorn

## 3. Cài đặt

Cài đặt các thư viện:

```bash
pip install -r requirements.txt