# Cài đặt trên Ubuntu Server (22.04 trở lên)

Mã nguồn **chưa được chạy thử**.

## 1. Gói hệ thống
```bash
sudo apt update
sudo apt install -y python3-venv libreoffice-writer-nogui unzip
sudo apt install -y ttf-mscorefonts-installer   # Times New Roman; cần đồng ý giấy phép và có Internet
fc-match "Times New Roman"                      # phải ra Times_New_Roman.ttf
```

## 2. Cài ứng dụng
Chạy tại thư mục đang chứa `bieu-mau.zip`:
```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin bieumau
sudo unzip bieu-mau.zip -d /opt
sudo python3 -m venv /opt/bieu-mau/.venv
sudo /opt/bieu-mau/.venv/bin/pip install -r /opt/bieu-mau/requirements.txt
sudo install -d -o bieumau -g bieumau -m 700 /opt/bieu-mau/instance
```

## 3. Tạo admin và nạp mẫu
Chép hai file Word gốc vào `/opt/bieu-mau/mau-goc/`, rồi:
```bash
cd /opt/bieu-mau
sudo -u bieumau .venv/bin/python app.py tao-admin admin
sudo -u bieumau .venv/bin/python app.py nap-mau mau-goc/*.docx
```

## 4. Chạy như dịch vụ
```bash
sudo cp /opt/bieu-mau/bieu-mau.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now bieu-mau
systemctl status bieu-mau
journalctl -u bieu-mau -f
```

## 5. Truy cập
- Người dân: `http://<IP-máy-chủ>:8080`
- Admin: server không có màn hình nên mở đường hầm SSH từ máy của bạn:
  ```bash
  ssh -L 8080:127.0.0.1:8080 <user>@<IP-máy-chủ>
  ```
  rồi mở `http://127.0.0.1:8080/admin`.

## 6. Tường lửa (đổi dải mạng cho đúng)
```bash
sudo ufw allow OpenSSH          # làm trước, tránh tự khóa mình
sudo ufw allow from 192.168.1.0/24 to any port 8080 proto tcp
sudo ufw enable
```

## 7. Trước khi dùng thật
Đặt Caddy hoặc Nginx làm HTTPS phía trước, thêm vào file dịch vụ
`Environment=HOST=127.0.0.1` và `Environment=TRUST_PROXY=1`.
Proxy phải ghi đè `X-Forwarded-For`; với Nginx dùng
`proxy_set_header X-Forwarded-For $remote_addr;`, đồng thời đặt `client_body_buffer_size 8m;`
và `proxy_max_temp_file_size 0;` để dữ liệu không tràn ra đĩa.

Cấu hình máy tra cứu: xem mục 5 trong `HUONG_DAN.md`.
