# Cài đặt trên Windows

Mã nguồn này **chưa được chạy thử**. Làm theo thứ tự dưới đây và kiểm tra từng bước.

## 1. Cần có
- Python 3.10 trở lên
- LibreOffice (cài mặc định vào `C:\Program Files\LibreOffice`; nơi khác thì đặt biến `SOFFICE_PATH`)

## 2. Cài và chạy
Chép mọi file vào cùng một thư mục, ví dụ `C:\bieu-mau`, rồi mở PowerShell tại đó:

```powershell
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python app.py tao-admin admin
.venv\Scripts\python app.py nap-mau "D:\mau\Giấy_ủy_quyền_hải_1.docx" "D:\mau\Bản_cam_đoan_hải_1.docx"
.venv\Scripts\python app.py
```

- Người dân: `http://<IP-máy-chủ>:8080`
- Admin (mặc định chỉ mở được ngay trên máy chủ): `http://127.0.0.1:8080/admin`

## 3. Kiểm tra sau khi chạy
1. Gõ `uy quyen` ở ô tìm kiếm, thấy gợi ý "Giấy ủy quyền".
2. Điền đầy đủ, xem trước, so bản PDF với file Word gốc (lề, font, bảng chữ ký, số trang).
3. Để trống hết, xem trước: các chỗ trống phải ra dòng chấm.
4. Nhập nội dung thật dài: xem có nhảy trang xấu không.
5. Sau khi tạo PDF, thư mục `instance\tam` chỉ còn các thư mục `lo-profile-*`, không còn `yc-*`.

## 4. Tạo template mới
Trong Word, thay dòng chấm bằng `{{ ten_truong }}` (chữ không dấu, số, gạch dưới).
- `uq_...`, `nuq_...`: tự xếp vào nhóm bên ủy quyền / bên được ủy quyền
- `ngay_...`: ô chọn ngày; `ngay_lap`: in dạng "23 tháng 12 năm 2026"
- `...cccd...`: kiểm tra đủ 12 số; `noi_dung...`: ô nhiều dòng

## 5. Máy tra cứu
Chạy Edge toàn màn hình, in thẳng ra máy in mặc định:

```
msedge.exe --kiosk http://<IP-máy-chủ>:8080 --edge-kiosk-type=fullscreen --kiosk-printing
```

Cần thử trên máy thật: nút In có in thẳng từ khung xem trước PDF hay không.
Trong Windows, bỏ tùy chọn giữ lại tài liệu đã in (Printer properties → Advanced).

## 6. Trước khi dùng thật
- **HTTPS:** Waitress chỉ chạy HTTP, dữ liệu đi trong mạng nội bộ chưa được mã hóa.
  Đặt Caddy hoặc IIS phía trước, rồi đặt `HOST=127.0.0.1` và `TRUST_PROXY=1`.
  Proxy phải ghi đè header `X-Forwarded-For` (Caddy làm sẵn), nếu không trang admin bị mở sai.
  Không bật ghi log nội dung request ở proxy.
- **Ổ đĩa:** bật BitLocker (hoặc Device Encryption) vì file đã xóa vẫn có thể khôi phục được.
- **Tự khởi động:** Task Scheduler → At startup → chạy `.venv\Scripts\python.exe app.py`,
  mục "Start in" là thư mục cài đặt. Dùng một tài khoản Windows riêng, không có quyền quản trị.
- **Tường lửa:** chỉ mở cổng cho mạng nội bộ.
- **Sao lưu:** thư mục `instance` (không chứa dữ liệu người dân).

## Khác với bản kế hoạch
Để gọn cho bản đầu: dùng `sqlite3` có sẵn thay SQLAlchemy; đăng nhập bằng session thay
Flask-Login/Limiter; lĩnh vực và checklist là thuộc tính của biểu mẫu, chưa tách bảng thủ tục riêng.
