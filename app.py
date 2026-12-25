"""Dịch vụ hỗ trợ điền và in biểu mẫu.

  python app.py tao-admin <tên>          tạo / đặt lại mật khẩu admin
  python app.py nap-mau <file> [<file>]  nạp hai mẫu Word gốc
  python app.py                          chạy máy chủ
"""
import getpass
import secrets
import sys
import time
from datetime import timedelta
from functools import wraps

from flask import (Flask, Response, abort, flash, jsonify, redirect,
                   render_template, request, session, url_for)
from flask_wtf import CSRFProtect
from flask_wtf.csrf import CSRFError
from jinja2 import DictLoader
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash, generate_password_hash

import cau_hinh
import kho
import tai_lieu
from trang import TRANG


def _khoa_bi_mat():
    f = cau_hinh.DU_LIEU / "secret_key"
    if not f.exists():
        f.write_text(secrets.token_hex(32))
    return f.read_text().strip()


kho.khoi_tao()
app = Flask(__name__)
app.jinja_env.loader = DictLoader(TRANG)
app.config.update(
    SECRET_KEY=_khoa_bi_mat(),
    MAX_CONTENT_LENGTH=cau_hinh.GIOI_HAN_UPLOAD + 64 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Strict",
    SESSION_COOKIE_SECURE=cau_hinh.TRUST_PROXY,   # bật khi đã có HTTPS
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=15),
    WTF_CSRF_TIME_LIMIT=None,
)
if cau_hinh.TRUST_PROXY:
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
CSRFProtect(app)


@app.after_request
def khong_luu_dem(resp):
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "same-origin"
    resp.headers["X-Frame-Options"] = "SAMEORIGIN"
    return resp


@app.errorhandler(CSRFError)
def loi_csrf(_e):
    return "Phiên làm việc đã hết. Hãy tải lại trang.", 400


# ---------------------------------------------------------------- Người dân

def _bieu_mau_cong_bo(bid):
    bm = kho.mot("SELECT * FROM bieu_mau WHERE id=? AND cong_bo=1", bid)
    pb = kho.phien_ban_dang_dung(bid) if bm else None
    if pb is None:
        abort(404)
    return bm, pb


@app.get("/")
def trang_chu():
    ds = [dict(r) for r in kho.nhieu(
        "SELECT id,ten,linh_vuc,tu_khoa FROM bieu_mau "
        "WHERE cong_bo=1 AND phien_ban_id IS NOT NULL ORDER BY linh_vuc, ten")]
    return render_template("trang_chu.html", ds=ds)


@app.get("/mau/<int:bid>")
def dien_mau(bid):
    bm, (_, truong) = _bieu_mau_cong_bo(bid)
    nhom = {}
    for f in truong:
        nhom.setdefault(f["nhom"], []).append(f)
    return render_template("dien_mau.html", bm=bm, nhom=nhom)


def _tra_pdf(duong_dan, ctx):
    try:
        pdf = tai_lieu.tao_pdf(duong_dan, ctx)
    except Exception as e:
        # Chỉ ghi LOẠI lỗi: thông báo lỗi có thể chứa dữ liệu người dân
        app.logger.error("Tạo PDF lỗi: %s", type(e).__name__)
        return jsonify(loi=["Không tạo được PDF. Vui lòng báo cán bộ."]), 500
    return Response(pdf, mimetype="application/pdf",
                    headers={"Content-Disposition": "inline; filename=bieu_mau.pdf"})


@app.post("/mau/<int:bid>/pdf")
def tao_pdf(bid):
    if (request.content_length or 0) > cau_hinh.GIOI_HAN_FORM:
        abort(413)
    _, (duong_dan, truong) = _bieu_mau_cong_bo(bid)
    ctx, loi = tai_lieu.chuan_hoa(truong, request.form)
    if loi:
        return jsonify(loi=loi), 400
    resp = _tra_pdf(duong_dan, ctx)
    if isinstance(resp, Response):
        kho.dem_luot(bid)
    return resp


# ---------------------------------------------------------------- Admin

_dang_nhap_sai = {}   # ip -> (số lần, thời điểm cuối)


@app.before_request
def chan_admin_tu_ngoai():
    if (cau_hinh.ADMIN_IP and request.path.startswith("/admin")
            and request.remote_addr not in cau_hinh.ADMIN_IP):
        abort(403)


def can_dang_nhap(ham):
    @wraps(ham)
    def bao(*a, **kw):
        if not session.get("admin"):
            return redirect(url_for("dang_nhap"))
        return ham(*a, **kw)
    return bao


@app.route("/admin/dang-nhap", methods=["GET", "POST"])
def dang_nhap():
    if request.method == "POST":
        ip = request.remote_addr
        lan, luc = _dang_nhap_sai.get(ip, (0, 0))
        if time.time() - luc > 300:
            lan = 0
        if lan >= 5:
            flash("Sai quá nhiều lần. Thử lại sau 5 phút.")
        else:
            r = kho.mot("SELECT * FROM admin WHERE ten=?", request.form.get("ten", ""))
            if r and check_password_hash(r["mat_khau"], request.form.get("mat_khau", "")):
                _dang_nhap_sai.pop(ip, None)
                session.clear()
                session.permanent = True
                session["admin"] = r["ten"]
                return redirect(url_for("quan_tri"))
            _dang_nhap_sai[ip] = (lan + 1, time.time())
            flash("Sai tên đăng nhập hoặc mật khẩu.")
    return render_template("dang_nhap.html")


@app.post("/admin/dang-xuat")
def dang_xuat():
    session.clear()
    return redirect(url_for("dang_nhap"))


@app.post("/admin/doi-mat-khau")
@can_dang_nhap
def doi_mat_khau():
    r = kho.mot("SELECT * FROM admin WHERE ten=?", session["admin"])
    moi = request.form.get("moi", "")
    if not check_password_hash(r["mat_khau"], request.form.get("cu", "")):
        flash("Mật khẩu cũ không đúng.")
    elif len(moi) < 10:
        flash("Mật khẩu mới cần ít nhất 10 ký tự.")
    else:
        kho.chay("UPDATE admin SET mat_khau=? WHERE ten=?",
                 generate_password_hash(moi), r["ten"])
        flash("Đã đổi mật khẩu.")
    return redirect(url_for("quan_tri"))


def _doc_upload():
    """Trả về (bytes, tên trường) từ file admin tải lên, hoặc ném ValueError."""
    f = request.files.get("file")
    if not f or not f.filename.lower().endswith(".docx"):
        raise ValueError("Hãy chọn file .docx.")
    noi_dung = f.read(cau_hinh.GIOI_HAN_UPLOAD + 1)
    if len(noi_dung) > cau_hinh.GIOI_HAN_UPLOAD:
        raise ValueError("File quá 5 MB.")
    return noi_dung, tai_lieu.doc_truong(noi_dung)


def _thong_tin_form():
    g = request.form
    return (g.get("ten", "").strip(), g.get("linh_vuc", "").strip(),
            g.get("tu_khoa", "").strip(), g.get("checklist", "").strip(),
            int("ky_tai_quay" in g))


@app.get("/admin")
@can_dang_nhap
def quan_tri():
    ds = kho.nhieu(
        "SELECT b.*, COALESCE((SELECT SUM(so_luot) FROM thong_ke t WHERE t.bieu_mau_id=b.id),0) "
        "AS luot FROM bieu_mau b ORDER BY linh_vuc, ten")
    return render_template("quan_tri.html", ds=ds)


@app.post("/admin/them")
@can_dang_nhap
def them():
    ten, linh_vuc, tu_khoa, checklist, ky = _thong_tin_form()
    try:
        if not ten:
            raise ValueError("Chưa nhập tên loại giấy.")
        noi_dung, ten_truong = _doc_upload()
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("quan_tri"))
    bid = kho.tao_bieu_mau(ten, linh_vuc, tu_khoa, checklist, ky)
    kho.them_phien_ban(bid, noi_dung, [tai_lieu.truong_mac_dinh(t) for t in ten_truong])
    flash("Đã thêm. Hãy kiểm tra các trường, xem thử rồi công bố.")
    return redirect(url_for("sua", bid=bid))


def _lay_bieu_mau(bid):
    bm = kho.mot("SELECT * FROM bieu_mau WHERE id=?", bid)
    if bm is None:
        abort(404)
    return bm


@app.get("/admin/mau/<int:bid>")
@can_dang_nhap
def sua(bid):
    bm = _lay_bieu_mau(bid)
    pb = kho.phien_ban_dang_dung(bid)
    ban = kho.nhieu("SELECT id,tao_luc FROM phien_ban WHERE bieu_mau_id=? ORDER BY id DESC", bid)
    return render_template("sua.html", bm=bm, truong=pb[1] if pb else [],
                           ban=ban, kieu=tai_lieu.KIEU)


@app.post("/admin/mau/<int:bid>/thong-tin")
@can_dang_nhap
def luu_thong_tin(bid):
    _lay_bieu_mau(bid)
    ten, linh_vuc, tu_khoa, checklist, ky = _thong_tin_form()
    if ten:
        kho.chay("UPDATE bieu_mau SET ten=?,linh_vuc=?,tu_khoa=?,checklist=?,ky_tai_quay=? "
                 "WHERE id=?", ten, linh_vuc, tu_khoa, checklist, ky, bid)
        flash("Đã lưu thông tin.")
    return redirect(url_for("sua", bid=bid))


@app.post("/admin/mau/<int:bid>/truong")
@can_dang_nhap
def luu_truong(bid):
    bm = _lay_bieu_mau(bid)
    _, truong = kho.phien_ban_dang_dung(bid)

    def so(khoa, mac_dinh):
        try:
            return int(request.form.get(khoa, mac_dinh))
        except ValueError:
            return mac_dinh

    moi = []
    for i, f in enumerate(truong):
        t = f["ten"]
        kieu = request.form.get(f"{t}.kieu")
        moi.append((so(f"{t}.thu_tu", i), i, {
            "ten": t,
            "nhan": request.form.get(f"{t}.nhan", "").strip() or f["nhan"],
            "kieu": kieu if kieu in tai_lieu.KIEU else f["kieu"],
            "bat_buoc": f"{t}.bat_buoc" in request.form,
            "nhom": request.form.get(f"{t}.nhom", "").strip(),
            "goi_y": request.form.get(f"{t}.goi_y", "").strip(),
            "so_dong": min(max(so(f"{t}.so_dong", 5), 1), 30),
        }))
    kho.luu_truong(bm["phien_ban_id"], [x[2] for x in sorted(moi, key=lambda x: x[:2])])
    flash("Đã lưu cấu hình trường.")
    return redirect(url_for("sua", bid=bid))


@app.post("/admin/mau/<int:bid>/template")
@can_dang_nhap
def tai_template_moi(bid):
    _lay_bieu_mau(bid)
    try:
        noi_dung, ten_truong = _doc_upload()
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("sua", bid=bid))
    pb = kho.phien_ban_dang_dung(bid)
    cu = {f["ten"]: f for f in pb[1]} if pb else {}
    kho.them_phien_ban(bid, noi_dung,
                       [cu.get(t) or tai_lieu.truong_mac_dinh(t) for t in ten_truong])
    kho.chay("UPDATE bieu_mau SET cong_bo=0 WHERE id=?", bid)
    flash("Đã tải bản mới. Biểu mẫu tạm ẩn: hãy xem thử rồi công bố lại.")
    return redirect(url_for("sua", bid=bid))


@app.post("/admin/mau/<int:bid>/phien-ban/<int:pid>")
@can_dang_nhap
def dung_phien_ban(bid, pid):
    if kho.mot("SELECT 1 FROM phien_ban WHERE id=? AND bieu_mau_id=?", pid, bid):
        kho.chay("UPDATE bieu_mau SET phien_ban_id=? WHERE id=?", pid, bid)
        flash("Đã chuyển phiên bản.")
    return redirect(url_for("sua", bid=bid))


@app.get("/admin/mau/<int:bid>/xem-thu")
@can_dang_nhap
def xem_thu(bid):
    _lay_bieu_mau(bid)
    duong_dan, truong = kho.phien_ban_dang_dung(bid)
    mau = {"date": "2000-01-31", "ngay_chu": "2026-12-23", "cccd": "000000000000",
           "textarea": "Nội dung thử nghiệm. " * 20, "text": "Dữ liệu thử"}
    ctx, _ = tai_lieu.chuan_hoa(truong, {f["ten"]: mau[f["kieu"]] for f in truong})
    return _tra_pdf(duong_dan, ctx)


@app.post("/admin/mau/<int:bid>/cong-bo")
@can_dang_nhap
def cong_bo(bid):
    _lay_bieu_mau(bid)
    kho.chay("UPDATE bieu_mau SET cong_bo = 1 - cong_bo WHERE id=?", bid)
    return redirect(url_for("sua", bid=bid))


@app.post("/admin/mau/<int:bid>/xoa")
@can_dang_nhap
def xoa(bid):
    _lay_bieu_mau(bid)
    kho.xoa_bieu_mau(bid)
    flash("Đã xóa biểu mẫu.")
    return redirect(url_for("quan_tri"))


# ---------------------------------------------------------------- Dòng lệnh

def lenh_tao_admin(ten):
    mk = getpass.getpass("Mật khẩu (ít nhất 10 ký tự): ")
    if len(mk) < 10 or mk != getpass.getpass("Nhập lại: "):
        sys.exit("Mật khẩu quá ngắn hoặc không khớp.")
    kho.chay("INSERT OR REPLACE INTO admin VALUES(?,?)", ten, generate_password_hash(mk))
    print("Đã tạo admin", ten)


def lenh_nap_mau(cac_file):
    from chuan_bi_mau import chuan_bi
    thong_tin = {
        "uy_quyen": ("Giấy ủy quyền (cá nhân)", "Chứng thực", "uỷ quyền, giấy uỷ quyền, nhận thay"),
        "cam_doan": ("Bản cam đoan", "Hộ tịch", "cam kết, giấy cam đoan"),
    }
    for f in cac_file:
        loai, noi_dung = chuan_bi(f)
        ten, linh_vuc, tu_khoa = thong_tin[loai]
        if kho.mot("SELECT 1 FROM bieu_mau WHERE ten=?", ten):
            print("Đã có, bỏ qua:", ten)
            continue
        truong = [tai_lieu.truong_mac_dinh(t) for t in tai_lieu.doc_truong(noi_dung)]
        bid = kho.tao_bieu_mau(ten, linh_vuc, tu_khoa, ky_tai_quay=1, cong_bo=1)
        kho.them_phien_ban(bid, noi_dung, truong)
        print(f"Đã nạp: {ten} ({len(truong)} trường)")


def chay_may_chu():
    from waitress import serve
    tai_lieu.don_file_tam()
    print(f"Đang chạy tại http://{cau_hinh.HOST}:{cau_hinh.PORT}")
    mb = 1024 * 1024
    serve(app, host=cau_hinh.HOST, port=cau_hinh.PORT, threads=8,
          clear_untrusted_proxy_headers=not cau_hinh.TRUST_PROXY,
          max_request_body_size=6 * mb,
          inbuf_overflow=8 * mb,    # ngưỡng cao: request không tràn ra đĩa
          outbuf_overflow=32 * mb)  # ngưỡng cao: PDF trả về không tràn ra đĩa


if __name__ == "__main__":
    ts = sys.argv[1:]
    if not ts:
        chay_may_chu()
    elif ts[0] == "tao-admin" and len(ts) == 2:
        lenh_tao_admin(ts[1])
    elif ts[0] == "nap-mau" and len(ts) > 1:
        lenh_nap_mau(ts[1:])
    else:
        sys.exit(__doc__)
