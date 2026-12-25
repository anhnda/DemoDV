# Hướng dẫn cài đặt và vận hành trên Ubuntu Server

Áp dụng cho Ubuntu 22.04 trở lên. Ứng dụng đặt tại `/opt/DemoDV`, cổng `8989`.

## 1. Cài gói hệ thống
```bash
sudo apt update
sudo apt install -y git python3-venv libreoffice-writer-nogui
sudo apt install -y ttf-mscorefonts-installer    # font Times New Roman
fc-match "Times New Roman"                       # phải ra Times_New_Roman.ttf
```

## 2. Chạy thử nhanh (không cần service, không cần user riêng)
```bash
git clone https://github.com/anhnda/DemoDV ~/DemoDV && cd ~/DemoDV
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py tao-admin admin
.venv/bin/python app.py
```
Đủ để dùng thử. Các bước sau dành cho chạy lâu dài.

## 3. Cài chạy lâu dài
```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin bieumau
sudo git clone https://github.com/anhnda/DemoDV /opt/DemoDV
cd /opt/DemoDV
sudo python3 -m venv .venv
sudo .venv/bin/pip install -r requirements.txt
sudo install -d -o bieumau -g bieumau -m 700 instance
```

## 4. Tạo admin và nạp mẫu
Mật khẩu ít nhất 10 ký tự; khi gõ màn hình không hiện gì.
```bash
sudo -u bieumau .venv/bin/python app.py tao-admin admin
sudo mkdir -p mau-goc
sudo cp /đường-dẫn/*.docx mau-goc/        # hai file Word gốc
sudo -u bieumau .venv/bin/python app.py nap-mau mau-goc/*.docx
```

## 5. Đăng ký dịch vụ
```bash
sudo cp bieu-mau.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now bieu-mau
systemctl status bieu-mau        # bấm q để thoát
curl -I http://127.0.0.1:8989    # mong đợi 200 OK
```

## 6. Truy cập
- Người dân: `http://<IP-máy-chủ>:8989` hoặc tên miền của bạn.
- Quản trị: bấm **Đăng nhập** ở góc phải, dùng tài khoản đã tạo ở bước 4.

## 7. HTTPS qua reverse proxy
`sudo systemctl edit bieu-mau`, thêm:
```ini
[Service]
Environment=TRUST_PROXY=1
# Chỉ thêm nếu proxy nằm cùng máy
Environment=HOST=127.0.0.1
```
Rồi `sudo systemctl restart bieu-mau`.

Với Nginx:
```nginx
proxy_set_header Host $host;
proxy_set_header X-Forwarded-For $remote_addr;
proxy_set_header X-Forwarded-Proto $scheme;
client_body_buffer_size 8m;
proxy_max_temp_file_size 0;
```

## 8. Tường lửa (nếu dùng ufw)
```bash
sudo ufw allow OpenSSH                 # làm trước, tránh tự khóa mình
sudo ufw allow 80,443/tcp              # khi có proxy HTTPS
# Không có proxy, chỉ mở cho mạng nội bộ:
# sudo ufw allow from 192.168.1.0/24 to any port 8989 proto tcp
sudo ufw enable
```

## 9. Cập nhật và sao lưu
```bash
cd /opt/DemoDV
sudo git pull
sudo .venv/bin/pip install -r requirements.txt
sudo systemctl restart bieu-mau
sudo tar czf ~/sao-luu-bieu-mau.tar.gz instance
```
Nếu file `bieu-mau.service` thay đổi thì chép lại và chạy `daemon-reload` (bước 5).

## 10. Lỗi thường gặp
| Hiện tượng | Cách xử lý |
| --- | --- |
| `attempt to write a readonly database` | `sudo chown -R bieumau: /opt/DemoDV/instance` |
| `Mật khẩu quá ngắn hoặc không khớp` | Nhập ít nhất 10 ký tự, hai lần giống nhau |
| `Unit bieu-mau.service not found` | Làm bước 5 |
| Không tạo được PDF | `journalctl -u bieu-mau -n 50`; kiểm tra `which soffice` |
| Bản PDF lệch trang | Kiểm tra font ở bước 1 |
| Quên mật khẩu | Chạy lại lệnh `tao-admin` ở bước 4 |
