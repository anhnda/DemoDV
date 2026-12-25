# Hướng dẫn cài đặt trên Windows và sử dụng

Cài trên Ubuntu: xem `HUONG_DAN_UBUNTU.md`. Phần Windows **chưa được chạy thử**.

## A. Cài đặt trên Windows

Cần Python 3.10 trở lên và LibreOffice (mặc định ở `C:\Program Files\LibreOffice`,
nơi khác thì đặt biến `SOFFICE_PATH`).

Trong PowerShell, tại thư mục chứa mã nguồn:
```powershell
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python app.py tao-admin admin
.venv\Scripts\python app.py nap-mau "D:\mau\Giấy_ủy_quyền_hải_1.docx" "D:\mau\Bản_cam_đoan_hải_1.docx"
.venv\Scripts\python app.py
```
Mở `http://<IP-máy-chủ>:8989`.

Tự chạy khi bật máy: Task Scheduler → At startup → `.venv\Scripts\python.exe app.py`,
mục "Start in" là thư mục mã nguồn. Bật BitLocker hoặc Device Encryption trên máy chủ.

## B. Sử dụng cho người dân

1. Gõ tên giấy tờ vào ô tìm kiếm (không cần dấu) hoặc bấm vào thẻ biểu mẫu.
2. Điền thông tin. Ô để trống sẽ in thành dòng chấm.
3. Bấm **Xem trước**, kiểm tra rồi bấm **In biểu mẫu**.
4. Bấm **Xong, xóa dữ liệu**.

Giấy cần chứng thực chữ ký: chưa ký sau khi in, ký trước mặt cán bộ tại quầy.
Nếu không thao tác, màn hình nhắc ở giây 90 và tự xóa ở giây 120.

## C. Sử dụng cho quản trị viên

Bấm **Đăng nhập** ở góc phải.

**Thêm biểu mẫu**
1. Mục **Thêm loại giấy**: tên, lĩnh vực, từ khóa, hồ sơ cần mang, file `.docx`.
2. Chỉnh nhãn, kiểu, nhóm, thứ tự các trường rồi bấm **Lưu trường**.
3. Bấm **Xem thử PDF**.
4. Bấm **Công bố**.

**Quản lý**: ẩn hoặc công bố, sửa thông tin, tải bản template mới (biểu mẫu tự ẩn),
dùng lại bản cũ, xóa. Đổi mật khẩu ở cuối trang danh sách.
Phiên đăng nhập hết sau 15 phút không thao tác; sai mật khẩu 5 lần bị khóa 5 phút.

## D. Soạn template Word

Thay dòng chấm bằng `{{ ten_truong }}` (chữ không dấu, số, gạch dưới). Không dùng `{% %}`.
File tối đa 5 MB, không macro.

- Bắt đầu bằng `ngay`: ô chọn ngày; `ngay_lap`: in dạng "23 tháng 12 năm 2026"
- Có `cccd`: kiểm tra đủ 12 số
- Bắt đầu bằng `noi_dung`: ô nhiều dòng
- Tiền tố `uq_`, `nuq_`: nhóm bên ủy quyền, bên được ủy quyền

## E. Máy tra cứu tại trụ sở

```
msedge.exe --kiosk http://<địa-chỉ-hệ-thống> --edge-kiosk-type=fullscreen --kiosk-printing
```
Cần thử trên máy và máy in thật. Tắt tùy chọn giữ lại tài liệu đã in trong Windows và trên máy in.
