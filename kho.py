"""SQLite: chỉ chứa cấu hình biểu mẫu. KHÔNG có bảng nào chứa dữ liệu người dân."""
import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import date, datetime

import cau_hinh

SCHEMA = """
CREATE TABLE IF NOT EXISTS admin(
  ten TEXT PRIMARY KEY, mat_khau TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS bieu_mau(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ten TEXT NOT NULL, linh_vuc TEXT NOT NULL DEFAULT '',
  tu_khoa TEXT NOT NULL DEFAULT '', checklist TEXT NOT NULL DEFAULT '',
  ky_tai_quay INTEGER NOT NULL DEFAULT 0, cong_bo INTEGER NOT NULL DEFAULT 0,
  phien_ban_id INTEGER);
CREATE TABLE IF NOT EXISTS phien_ban(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  bieu_mau_id INTEGER NOT NULL REFERENCES bieu_mau(id) ON DELETE CASCADE,
  file TEXT NOT NULL, truong TEXT NOT NULL, tao_luc TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS thong_ke(
  ngay TEXT NOT NULL, bieu_mau_id INTEGER NOT NULL, so_luot INTEGER NOT NULL,
  PRIMARY KEY(ngay, bieu_mau_id));
"""


@contextmanager
def ket_noi():
    db = sqlite3.connect(cau_hinh.CSDL, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def khoi_tao():
    for d in (cau_hinh.DU_LIEU, cau_hinh.THU_MUC_MAU, cau_hinh.THU_MUC_TAM):
        d.mkdir(parents=True, exist_ok=True)
    with ket_noi() as db:
        db.executescript(SCHEMA)


def mot(sql, *ts):
    with ket_noi() as db:
        return db.execute(sql, ts).fetchone()


def nhieu(sql, *ts):
    with ket_noi() as db:
        return db.execute(sql, ts).fetchall()


def chay(sql, *ts):
    with ket_noi() as db:
        return db.execute(sql, ts).lastrowid


def tao_bieu_mau(ten, linh_vuc="", tu_khoa="", checklist="", ky_tai_quay=0, cong_bo=0):
    return chay(
        "INSERT INTO bieu_mau(ten,linh_vuc,tu_khoa,checklist,ky_tai_quay,cong_bo) VALUES(?,?,?,?,?,?)",
        ten, linh_vuc, tu_khoa, checklist, ky_tai_quay, cong_bo)


def them_phien_ban(bieu_mau_id, noi_dung: bytes, truong: list):
    ten_file = f"{uuid.uuid4().hex}.docx"
    (cau_hinh.THU_MUC_MAU / ten_file).write_bytes(noi_dung)
    pid = chay(
        "INSERT INTO phien_ban(bieu_mau_id,file,truong,tao_luc) VALUES(?,?,?,?)",
        bieu_mau_id, ten_file, json.dumps(truong, ensure_ascii=False),
        datetime.now().isoformat(timespec="seconds"))
    chay("UPDATE bieu_mau SET phien_ban_id=? WHERE id=?", pid, bieu_mau_id)
    return pid


def phien_ban_dang_dung(bieu_mau_id):
    """Trả về (đường dẫn template, danh sách trường) hoặc None."""
    r = mot("SELECT p.id, p.file, p.truong FROM bieu_mau b "
            "JOIN phien_ban p ON p.id=b.phien_ban_id WHERE b.id=?", bieu_mau_id)
    if r is None:
        return None
    return cau_hinh.THU_MUC_MAU / r["file"], json.loads(r["truong"])


def luu_truong(phien_ban_id, truong):
    chay("UPDATE phien_ban SET truong=? WHERE id=?",
         json.dumps(truong, ensure_ascii=False), phien_ban_id)


def xoa_bieu_mau(bieu_mau_id):
    files = [r["file"] for r in nhieu("SELECT file FROM phien_ban WHERE bieu_mau_id=?", bieu_mau_id)]
    chay("DELETE FROM bieu_mau WHERE id=?", bieu_mau_id)
    chay("DELETE FROM thong_ke WHERE bieu_mau_id=?", bieu_mau_id)
    for f in files:
        (cau_hinh.THU_MUC_MAU / f).unlink(missing_ok=True)


def dem_luot(bieu_mau_id):
    chay("INSERT INTO thong_ke VALUES(?,?,1) ON CONFLICT(ngay,bieu_mau_id) "
         "DO UPDATE SET so_luot=so_luot+1", date.today().isoformat(), bieu_mau_id)
