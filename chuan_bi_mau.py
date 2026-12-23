"""Gắn mã trường {{ ... }} vào hai file Word gốc (ủy quyền, cam đoan).

Chỉ thay các đoạn dấu chấm, giữ nguyên định dạng. File gốc không bị sửa.
"""
import io
import re
import unicodedata

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

CHAM = re.compile(r"(?:…|\.{2,})(?:[ \t]*(?:…|\.))*")


def _chu(p):
    return "".join(r.text for r in p.runs)


def _thay_doan(p, bat_dau, ket_thuc, moi):
    """Thay ký tự [bat_dau, ket_thuc) của đoạn văn, dù nằm trên nhiều run."""
    vi_tri = 0
    for r in p.runs:
        chu = r.text
        dau, cuoi = vi_tri, vi_tri + len(chu)
        vi_tri = cuoi
        if cuoi <= bat_dau or dau >= ket_thuc:
            continue
        truoc = chu[: max(bat_dau - dau, 0)]
        sau = chu[ket_thuc - dau:] if ket_thuc < cuoi else ""
        giua = moi if dau <= bat_dau < cuoi else ""
        r.text = truoc + giua + sau


def _dien(p, *ten):
    """Thay lần lượt các chỗ chấm trong đoạn bằng các trường."""
    cho = list(CHAM.finditer(_chu(p)))[: len(ten)]
    if len(cho) < len(ten):
        return []
    for m, t in reversed(list(zip(cho, ten))):
        _thay_doan(p, m.start(), m.end(), "{{ %s }}" % t)
    return list(ten)


def _xoa(p):
    p._element.getparent().remove(p._element)


def _chi_co_cham(chu):
    return bool(chu) and not chu.strip(" .…\t")


def chuan_bi(duong_dan):
    """Trả về (loại, bytes .docx đã gắn trường). loại: 'uy_quyen' | 'cam_doan'."""
    d = Document(duong_dan)
    for p in d.paragraphs:
        for r in p.runs:
            chuan = unicodedata.normalize("NFC", r.text)
            if chuan != r.text:
                r.text = chuan

    toan_van = "\n".join(_chu(p) for p in d.paragraphs)
    if "GIẤY ỦY QUYỀN" in toan_van:
        loai = "uy_quyen"
    elif "BẢN CAM ĐOAN" in toan_van:
        loai = "cam_doan"
    else:
        raise ValueError(f"Không nhận ra loại mẫu: {duong_dan}")

    da_gan, ben, trong_noi_dung, trong_chu_thich = [], None, False, False
    for p in list(d.paragraphs):
        chu = _chu(p).strip()
        if chu.startswith("Chú thích"):
            trong_chu_thich = True
        if trong_chu_thich:          # chú thích (1) thừa trong bản cam đoan
            _xoa(p)
            continue
        if chu.startswith("BÊN ỦY QUYỀN"):
            ben = "uq_"
        elif chu.startswith("BÊN ĐƯỢC ỦY QUYỀN"):
            ben = "nuq_"
        elif chu.startswith(("NỘI DUNG ỦY QUYỀN", "Tôi xin cam đoan nội dung")):
            trong_noi_dung = True
        elif chu.startswith(("CAM KẾT", "Để thực hiện")):
            trong_noi_dung = False

        if trong_noi_dung and _chi_co_cham(chu):
            if "noi_dung" in da_gan:
                _xoa(p)              # gộp các dòng chấm thành một trường
            else:
                _thay_doan(p, 0, len(_chu(p)), "{{ noi_dung }}")
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                da_gan.append("noi_dung")
            continue

        if loai == "uy_quyen":
            if chu.startswith("Phù Liễn"):
                da_gan += _dien(p, "ngay_lap")
                i = _chu(p).find("Phù Liễn")
                _thay_doan(p, i, i + len("Phù Liễn"), "Trần Lãm")
            elif ben and chu.startswith("Họ tên"):
                da_gan += _dien(p, ben + "ho_ten")
            elif ben and chu.startswith("Ngày, tháng, năm sinh"):
                da_gan += _dien(p, ben + "ngay_sinh")
            elif ben and chu.startswith("Số Căn cước"):
                da_gan += _dien(p, ben + "cccd")
            elif ben and chu.startswith("Cấp ngày"):
                da_gan += _dien(p, ben + "ngay_cap", ben + "noi_cap")
            elif ben and chu.startswith("Địa chỉ"):
                da_gan += _dien(p, ben + "dia_chi")
        else:
            for nhan, ten in (("Họ, chữ đệm", "ho_ten"), ("Ngày, tháng, năm sinh", "ngay_sinh"),
                              ("Nơi cư trú", "noi_cu_tru"), ("Giấy tờ tùy thân", "giay_to"),
                              ("Để thực hiện", "thu_tuc"), ("Tại:", "noi_thuc_hien"),
                              ("Làm tại", "ngay_lap")):
                if chu.startswith(nhan):
                    da_gan += _dien(p, ten)

    if loai == "uy_quyen":
        can = {"ngay_lap", "noi_dung"} | {
            b + t for b in ("uq_", "nuq_")
            for t in ("ho_ten", "ngay_sinh", "cccd", "ngay_cap", "noi_cap", "dia_chi")}
    else:
        can = {"ho_ten", "ngay_sinh", "noi_cu_tru", "giay_to", "noi_dung",
               "thu_tuc", "noi_thuc_hien", "ngay_lap"}
    thieu = can - set(da_gan)
    if thieu:
        raise ValueError(f"Chưa gắn được các trường: {', '.join(sorted(thieu))}. "
                         "Hãy gắn tay trong Word rồi tải lên ở trang admin.")

    ra = io.BytesIO()
    d.save(ra)
    return loai, ra.getvalue()
