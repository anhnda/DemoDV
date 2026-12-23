"""Cấu hình chung. Đổi bằng biến môi trường, không cần sửa code."""
import os
from pathlib import Path

GOC = Path(__file__).resolve().parent
DU_LIEU = GOC / "instance"          # CSDL, template, khóa bí mật
THU_MUC_MAU = DU_LIEU / "mau"
# File tạm khi tạo PDF, xóa ngay sau dùng. CHÚ Ý: thư mục này bị xóa sạch khi khởi động.
# Ubuntu: file dịch vụ trỏ vào /run (nằm trong RAM).
THU_MUC_TAM = Path(os.environ.get("THU_MUC_TAM") or DU_LIEU / "tam").resolve()
CSDL = DU_LIEU / "he_thong.db"

SOFFICE = os.environ.get("SOFFICE_PATH") or (
    r"C:\Program Files\LibreOffice\program\soffice.com" if os.name == "nt" else "soffice"
)
SO_TIEN_TRINH_PDF = int(os.environ.get("SO_TIEN_TRINH_PDF", "2"))
HAN_CHUYEN_PDF = 60                 # giây

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8989"))

# Địa chỉ IP được vào trang admin. Mặc định: chỉ ngay trên máy chủ.
ADMIN_IP = {ip.strip() for ip in os.environ.get("ADMIN_IP", "127.0.0.1,::1").split(",")}
# Đặt TRUST_PROXY=1 khi có reverse proxy (Caddy, IIS) đứng trước để làm HTTPS.
TRUST_PROXY = os.environ.get("TRUST_PROXY") == "1"

GIOI_HAN_UPLOAD = 5 * 1024 * 1024   # template tối đa 5 MB
GIOI_HAN_FORM = 64 * 1024           # form người dân tối đa 64 KB
