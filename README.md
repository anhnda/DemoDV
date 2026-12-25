# Hỗ trợ điền và in biểu mẫu - Trung tâm PVHCC phường Trần Lãm

Người dân tìm biểu mẫu, điền thông tin, xem trước và in mà không cần đăng nhập.
Quản trị viên đăng nhập để thêm và quản lý biểu mẫu Word.
Dữ liệu người dân kê khai không được lưu.

## Cách hoạt động

```
form -> docxtpl điền vào .docx -> LibreOffice chuyển PDF -> gửi về trình duyệt -> xóa file tạm
```

Công nghệ: Python 3.10+, Flask, Waitress, SQLite, docxtpl, LibreOffice.

| File | Nội dung |
| --- | --- |
| `app.py` | Đường dẫn web, đăng nhập, lệnh dòng lệnh |
| `trang.py` | Giao diện |
| `tai_lieu.py` | Đọc template, điền dữ liệu, tạo PDF |
| `chuan_bi_mau.py` | Gắn mã trường vào hai mẫu Word gốc |
| `kho.py` | Cơ sở dữ liệu |
| `cau_hinh.py` | Cấu hình |
| `bieu-mau.service` | Dịch vụ systemd |

## Cài đặt trên Ubuntu

```bash
sudo apt install -y git python3-venv libreoffice-writer-nogui ttf-mscorefonts-installer
sudo useradd --system --no-create-home --shell /usr/sbin/nologin bieumau
sudo git clone https://github.com/anhnda/DemoDV /opt/DemoDV
cd /opt/DemoDV
sudo python3 -m venv .venv
sudo .venv/bin/pip install -r requirements.txt
sudo install -d -o bieumau -g bieumau -m 700 instance
```

Tạo tài khoản admin (mật khẩu ít nhất 10 ký tự):

```bash
sudo -u bieumau .venv/bin/python app.py tao-admin admin
```

Nạp hai mẫu gốc (Giấy ủy quyền, Bản cam đoan):

```bash
sudo mkdir -p mau-goc
sudo cp /đường-dẫn/*.docx mau-goc/
sudo -u bieumau .venv/bin/python app.py nap-mau mau-goc/*.docx
```

Cài dịch vụ:

```bash
sudo cp bieu-mau.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now bieu-mau
curl -I http://127.0.0.1:8989
```

Luôn chạy `app.py` bằng `sudo -u bieumau`. Chạy lẫn user khác sẽ gây lỗi
`attempt to write a readonly database`; sửa bằng `sudo chown -R bieumau: instance`.

## HTTPS qua reverse proxy

`sudo systemctl edit bieu-mau`:

```ini
[Service]
Environment=TRUST_PROXY=1
# Thêm dòng sau nếu proxy nằm cùng máy
Environment=HOST=127.0.0.1
```

Cấu hình Nginx cần có:

```nginx
proxy_set_header Host $host;
proxy_set_header X-Forwarded-For $remote_addr;
proxy_set_header X-Forwarded-Proto $scheme;
client_body_buffer_size 8m;
proxy_max_temp_file_size 0;
```

## Cấu hình (biến môi trường)

| Biến | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | Địa chỉ lắng nghe |
| `PORT` | `8989` | Cổng |
| `ADMIN_IP` | trống (mọi nơi) | Giới hạn IP được vào `/admin`, cách nhau dấu phẩy |
| `TRUST_PROXY` | tắt | Đặt `1` khi chạy sau proxy HTTPS |
| `SOFFICE_PATH` | `soffice` | Đường dẫn LibreOffice |
| `SO_TIEN_TRINH_PDF` | `2` | Số PDF tạo đồng thời |
| `THU_MUC_TAM` | `instance/tam` | Thư mục tạm, **bị xóa sạch khi khởi động** |

## Sử dụng trang quản trị

Bấm **Đăng nhập** ở góc phải. Để thêm biểu mẫu:

1. Ở mục **Thêm loại giấy**, nhập thông tin và chọn file `.docx`.
2. Chỉnh nhãn, kiểu, thứ tự các trường rồi **Lưu trường**.
3. **Xem thử PDF** để kiểm tra bố cục.
4. **Công bố**.

Tải template mới thì biểu mẫu tự ẩn cho đến khi công bố lại.

### Soạn template

Thay chỗ chấm trong Word bằng `{{ ten_truong }}` (chữ không dấu, số, gạch dưới).
Không dùng `{% %}`. File tối đa 5 MB, không macro.

| Tên trường | Ô nhập |
| --- | --- |
| Bắt đầu bằng `ngay` | Chọn ngày |
| Bắt đầu bằng `ngay_lap` | Ngày, in dạng "23 tháng 12 năm 2026" |
| Có `cccd` | Kiểm tra đủ 12 số |
| Bắt đầu bằng `noi_dung` | Nhiều dòng |
| Tiền tố `uq_`, `nuq_` | Nhóm bên ủy quyền, bên được ủy quyền |

## Vận hành

```bash
systemctl status bieu-mau                 # trạng thái
journalctl -u bieu-mau -n 50              # log
cd /opt/DemoDV && sudo git pull && sudo systemctl restart bieu-mau   # cập nhật
```

Sao lưu thư mục `instance/` (cấu hình, template, tài khoản; không có dữ liệu người dân).

## Máy tra cứu tại trụ sở (Windows)

```
msedge.exe --kiosk https://<tên-miền> --edge-kiosk-type=fullscreen --kiosk-printing
```

Cần thử trên máy thật xem nút **In biểu mẫu** có in thẳng ra máy in mặc định không.
Tắt tùy chọn giữ lại tài liệu đã in trong Windows và trên máy in.

## Lưu ý bảo mật

- Luôn dùng HTTPS, đặt mật khẩu admin mạnh.
- Không bật ghi log nội dung request ở proxy.
- Không đưa `instance/`, `.venv/`, `mau-goc/` lên Git. `.gitignore` cần có:

```
instance/
.venv/
__pycache__/
mau-goc/
```
