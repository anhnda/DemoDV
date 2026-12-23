"""Đọc template .docx, điền dữ liệu, chuyển sang PDF, xóa file tạm."""
import io
import os
import queue
import re
import shutil
import signal
import subprocess
import tempfile
import zipfile
from datetime import date
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docxtpl import DocxTemplate
from jinja2.sandbox import SandboxedEnvironment

import cau_hinh

KIEU = {
    "text": "Một dòng",
    "textarea": "Nhiều dòng",
    "date": "Ngày (23/12/2026)",
    "ngay_chu": "Ngày chữ (23 tháng 12 năm 2026)",
    "cccd": "Số CCCD (12 số)",
}

NHAN = {
    "ho_ten": "Họ và tên", "ngay_sinh": "Ngày, tháng, năm sinh",
    "cccd": "Số Căn cước / CCCD", "ngay_cap": "Ngày cấp", "noi_cap": "Nơi cấp",
    "dia_chi": "Địa chỉ", "noi_cu_tru": "Nơi cư trú", "giay_to": "Giấy tờ tùy thân",
    "noi_dung": "Nội dung", "thu_tuc": "Để thực hiện thủ tục",
    "noi_thuc_hien": "Tại", "ngay_lap": "Ngày lập",
}
NHOM = {"uq_": "Bên ủy quyền", "nuq_": "Bên được ủy quyền"}

DONG_CHAM = "…" * 13
DONG_CHAM_DAI = "…" * 34

_slot = queue.Queue()
for _i in range(cau_hinh.SO_TIEN_TRINH_PDF):
    _slot.put(_i)


def truong_mac_dinh(ten: str) -> dict:
    nhom, goc = "", ten
    for tien_to, ten_nhom in NHOM.items():
        if ten.startswith(tien_to):
            nhom, goc = ten_nhom, ten[len(tien_to):]
    if goc.startswith("ngay_lap"):
        kieu = "ngay_chu"
    elif goc.startswith("ngay"):
        kieu = "date"
    elif "cccd" in goc:
        kieu = "cccd"
    elif goc.startswith("noi_dung"):
        kieu = "textarea"
    else:
        kieu = "text"
    return {"ten": ten, "nhan": NHAN.get(goc, goc.replace("_", " ").capitalize()),
            "kieu": kieu, "bat_buoc": False, "nhom": nhom, "goi_y": "", "so_dong": 5}


def doc_truong(noi_dung: bytes) -> list:
    """Kiểm tra template và trả về tên các trường theo thứ tự xuất hiện."""
    try:
        with zipfile.ZipFile(io.BytesIO(noi_dung)) as z:
            if any("vbaProject" in n for n in z.namelist()):
                raise ValueError("Không nhận file có macro.")
            if sum(i.file_size for i in z.infolist()) > 40 * 1024 * 1024:
                raise ValueError("File giải nén quá lớn.")
            phan = [n for n in z.namelist() if re.match(r"word/.*\.xml$", n)]
            chu = "".join(re.sub(r"<[^>]+>", "", z.read(n).decode("utf-8", "ignore")) for n in phan)
        tai_lieu = Document(io.BytesIO(noi_dung))
    except (zipfile.BadZipFile, KeyError):
        raise ValueError("Đây không phải file .docx hợp lệ.")

    if "{%" in chu or "{#" in chu:
        raise ValueError("Template chỉ được dùng dạng {{ ten_truong }}.")
    for bieu_thuc in re.findall(r"\{\{(.*?)\}\}", chu):
        if not re.fullmatch(r"\s*[A-Za-z_]\w*\s*", bieu_thuc):
            raise ValueError(f"Mã trường không hợp lệ: {{{{{bieu_thuc}}}}}. "
                             "Chỉ dùng chữ không dấu, số và dấu gạch dưới.")

    thu_tu = []
    for p in tai_lieu.element.body.iter(qn("w:p")):
        dong = "".join(t.text or "" for t in p.iter(qn("w:t")))
        thu_tu += re.findall(r"\{\{\s*([A-Za-z_]\w*)\s*\}\}", dong)
    # trường nằm ở đầu trang / chân trang
    thu_tu += re.findall(r"\{\{\s*([A-Za-z_]\w*)\s*\}\}", chu)
    return list(dict.fromkeys(thu_tu))


def _lam_sach(gia_tri: str, toi_da: int) -> str:
    gia_tri = gia_tri.replace("\r\n", "\n").replace("\r", "\n")
    gia_tri = re.sub(r"[\x00-\x08\x0b-\x1f\ud800-\udfff\ufffe\uffff]", "", gia_tri)
    return gia_tri.strip()[:toi_da]


def chuan_hoa(truong: list, du_lieu) -> tuple:
    """du_lieu: dict/MultiDict từ form. Trả về (context, danh sách lỗi)."""
    ctx, loi = {}, []
    for f in truong:
        kieu = f["kieu"]
        v = _lam_sach(du_lieu.get(f["ten"], ""), 3000 if kieu == "textarea" else 200)
        if not v:
            if f["bat_buoc"]:
                loi.append(f"Chưa nhập: {f['nhan']}")
            if kieu == "textarea":
                v = "\n".join([DONG_CHAM_DAI] * int(f.get("so_dong") or 5))
            else:
                v = DONG_CHAM
        elif kieu in ("date", "ngay_chu"):
            try:
                d = date.fromisoformat(v)
                v = (f"{d.day:02d}/{d.month:02d}/{d.year}" if kieu == "date"
                     else f"{d.day:02d} tháng {d.month:02d} năm {d.year}")
            except ValueError:
                loi.append(f"Ngày không hợp lệ: {f['nhan']}")
        elif kieu == "cccd" and not re.fullmatch(r"[0-9]{12}", v):
            loi.append(f"{f['nhan']} phải gồm đúng 12 chữ số")
        ctx[f["ten"]] = v
    return ctx, loi


def _dung_cay_tien_trinh(p: subprocess.Popen):
    """Dừng soffice do chính hàm này khởi chạy, kể cả tiến trình con."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    else:
        # soffice trên Linux là script gọi soffice.bin: phải dừng cả nhóm tiến trình
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    p.wait()


def tao_pdf(duong_dan_mau: Path, ctx: dict) -> bytes:
    """Điền template, chuyển PDF, trả về bytes. Mọi file tạm bị xóa khi hàm kết thúc."""
    so = _slot.get(timeout=cau_hinh.HAN_CHUYEN_PDF)
    try:
        with tempfile.TemporaryDirectory(dir=cau_hinh.THU_MUC_TAM, prefix="yc-") as tam:
            tam = Path(tam)
            docx = tam / "bieu_mau.docx"
            mau = DocxTemplate(duong_dan_mau)
            mau.render(ctx, jinja_env=SandboxedEnvironment(), autoescape=True)
            mau.save(docx)

            ho_so = cau_hinh.THU_MUC_TAM / f"lo-profile-{so}"
            lenh = [cau_hinh.SOFFICE, f"-env:UserInstallation={ho_so.as_uri()}",
                    "--headless", "--norestore", "--nolockcheck",
                    "--convert-to", "pdf", "--outdir", str(tam), str(docx)]
            # Ép file tạm riêng của LibreOffice vào cùng thư mục để xóa chung
            moi_truong = {**os.environ, "TEMP": str(tam), "TMP": str(tam), "TMPDIR": str(tam)}
            p = subprocess.Popen(lenh, env=moi_truong,
                                 start_new_session=os.name != "nt",
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                p.wait(timeout=cau_hinh.HAN_CHUYEN_PDF)
            except subprocess.TimeoutExpired:
                _dung_cay_tien_trinh(p)
                raise RuntimeError("Chuyển PDF quá thời gian.")
            pdf = tam / "bieu_mau.pdf"
            if not pdf.exists():
                raise RuntimeError("LibreOffice không tạo được PDF.")
            return pdf.read_bytes()
    finally:
        _slot.put(so)


def don_file_tam():
    """Gọi khi khởi động máy chủ: xóa mọi thứ còn sót sau sự cố mất điện/treo."""
    shutil.rmtree(cau_hinh.THU_MUC_TAM, ignore_errors=True)
    cau_hinh.THU_MUC_TAM.mkdir(parents=True, exist_ok=True)
