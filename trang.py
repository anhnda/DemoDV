"""Giao diện HTML (Jinja2). Gom một file để dễ chép."""

KHUNG = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Biểu mẫu - Trung tâm PVHCC phường Trần Lãm</title>
<style>
 *{box-sizing:border-box} body{margin:0;font:18px/1.5 "Segoe UI",sans-serif;background:#f6f8fb;color:#16324f}
 header{background:#0b5fa5;color:#fff;padding:14px 24px;font-weight:700} header a{color:#fff;text-decoration:none}
 main{max-width:960px;margin:0 auto;padding:20px} h1{font-size:1.5rem} h2{font-size:1.15rem;color:#0b5fa5}
 input,select,textarea{font:inherit;width:100%;padding:10px;border:1px solid #9bb3ca;border-radius:8px;background:#fff}
 input[type=checkbox]{width:auto;transform:scale(1.3);margin-right:8px} label{display:block;margin:10px 0 4px}
 button,.nut{font:inherit;border:0;border-radius:8px;padding:10px 22px;background:#0b5fa5;color:#fff;cursor:pointer;text-decoration:none;display:inline-block}
 .phu{background:#e3edf7;color:#16324f} .do{background:#b3261e}
 .the{background:#fff;border-radius:12px;padding:16px 20px;margin:14px 0;box-shadow:0 1px 6px #0002}
 .bao{background:#fff4d6;border-left:5px solid #e0a100;padding:10px 16px;margin:12px 0}
 table{width:100%;border-collapse:collapse;font-size:.85rem} td,th{border-bottom:1px solid #d5e0ea;padding:5px;text-align:left}
 #goiy{list-style:none;margin:4px 0;padding:0;background:#fff;border-radius:8px;box-shadow:0 4px 14px #0003}
 #goiy li{padding:12px 16px;cursor:pointer} #goiy li.chon,#goiy li:hover{background:#e3edf7}
 iframe{width:100%;height:75vh;border:1px solid #9bb3ca;background:#fff}
</style></head><body>
<header style="display:flex;justify-content:space-between;align-items:center;gap:16px">
<a href="/">TRUNG TÂM PHỤC VỤ HÀNH CHÍNH CÔNG PHƯỜNG TRẦN LÃM</a>
{% if session.get("admin") %}
<span style="display:flex;gap:12px;align-items:center;white-space:nowrap">
 <a href="{{ url_for('quan_tri') }}">Quản trị</a>
 <form method="post" action="{{ url_for('dang_xuat') }}" style="margin:0">
  <input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button class="phu">Đăng xuất</button></form></span>
{% else %}<a href="{{ url_for('dang_nhap') }}" style="white-space:nowrap">Đăng nhập</a>{% endif %}
</header>
<main>
{% for m in get_flashed_messages() %}<div class="bao">{{ m }}</div>{% endfor %}
{% block noi_dung %}{% endblock %}
</main></body></html>"""

TRANG_CHU = """{% extends "khung.html" %}{% block noi_dung %}
<h1>Tìm biểu mẫu</h1>
<input id="o" autocomplete="off" autofocus placeholder="Gõ tên giấy tờ, ví dụ: uy quyen">
<ul id="goiy"></ul>
{% for lv, nhom in ds|groupby("linh_vuc") %}
 <div class="the"><h2>{{ lv or "Khác" }}</h2>
 {% for b in nhom %}<p><a href="{{ url_for('dien_mau', bid=b.id) }}">{{ b.ten }}</a></p>{% endfor %}</div>
{% else %}<p>Chưa có biểu mẫu nào được công bố.</p>{% endfor %}
<script>
const ds = {{ ds|tojson }};
const bo = s => s.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").replace(/đ/g, "d");
const o = document.getElementById("o"), ul = document.getElementById("goiy");
let kq = [], i = -1;
const mo = b => location.href = "/mau/" + b.id;
function ve() {
  ul.replaceChildren(...kq.map((b, n) => {
    const li = document.createElement("li");
    li.textContent = b.ten + (b.linh_vuc ? " — " + b.linh_vuc : "");
    if (n === i) li.className = "chon";
    li.onclick = () => mo(b);
    return li;
  }));
}
o.oninput = () => {
  const tu = bo(o.value).split(/\\s+/).filter(Boolean);
  kq = tu.length ? ds.filter(b => {
    const s = bo(b.ten + " " + b.linh_vuc + " " + b.tu_khoa);
    return tu.every(t => s.includes(t));
  }).slice(0, 8) : [];
  i = -1; ve();
};
o.onkeydown = e => {
  if (e.key === "ArrowDown") { i = Math.min(i + 1, kq.length - 1); ve(); e.preventDefault(); }
  else if (e.key === "ArrowUp") { i = Math.max(i - 1, 0); ve(); e.preventDefault(); }
  else if (e.key === "Enter" && kq.length) mo(kq[Math.max(i, 0)]);
};
</script>
{% endblock %}"""

DIEN_MAU = """{% extends "khung.html" %}{% block noi_dung %}
<h1>{{ bm.ten }}</h1>
{% if bm.checklist %}<div class="the"><h2>Hồ sơ cần mang theo</h2>
 {% for d in bm.checklist.splitlines() if d.strip() %}<label><input type="checkbox">{{ d }}</label>{% endfor %}</div>{% endif %}
{% if bm.ky_tai_quay %}<div class="bao"><b>CHƯA KÝ</b> sau khi in. Ký trước mặt cán bộ tại quầy.</div>{% endif %}
<div class="bao">Thông tin bạn nhập chỉ dùng để tạo bản in và không được lưu lại. Ô để trống sẽ in thành dòng chấm.</div>

<form id="f" autocomplete="off">
 <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 {% for ten_nhom, ds in nhom.items() %}<div class="the">{% if ten_nhom %}<h2>{{ ten_nhom }}</h2>{% endif %}
  {% for f in ds %}
   <label for="{{ f.ten }}">{{ f.nhan }}{% if f.bat_buoc %} *{% endif %}</label>
   {% if f.kieu == "textarea" %}
    <textarea id="{{ f.ten }}" name="{{ f.ten }}" rows="6" maxlength="3000" placeholder="{{ f.goi_y }}" {% if f.bat_buoc %}required{% endif %}></textarea>
   {% else %}
    <input id="{{ f.ten }}" name="{{ f.ten }}" maxlength="200" placeholder="{{ f.goi_y }}" autocomplete="off"
     {% if f.kieu in ("date", "ngay_chu") %}type="date"{% endif %}
     {% if f.kieu == "ngay_chu" %}data-homnay{% endif %}
     {% if f.kieu == "cccd" %}inputmode="numeric" pattern="[0-9]{12}" title="Đúng 12 chữ số"{% endif %}
     {% if f.bat_buoc %}required{% endif %}>
   {% endif %}
  {% endfor %}</div>
 {% endfor %}
 <button id="xem">Xem trước</button> <a class="nut phu" href="/">Hủy</a>
</form>

<div id="ket" hidden>
 <p><button id="in">In</button> <button id="sua" class="phu">Sửa lại</button> <button id="xong" class="do">Xong, xóa dữ liệu</button></p>
 <iframe id="pdf" title="Bản xem trước"></iframe>
</div>
<div id="nhac" class="bao" hidden style="position:fixed;bottom:0;left:0;right:0">
 Màn hình sẽ tự xóa sau <b id="giay"></b> giây. <button>Tôi vẫn đang làm</button></div>

<script>
const f = document.getElementById("f"), ket = document.getElementById("ket"),
      khung = document.getElementById("pdf"), nut = document.getElementById("xem");
let url = null;
const d = new Date(), homNay = new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
document.querySelectorAll("[data-homnay]").forEach(x => x.value = homNay);

function boPdf() { khung.removeAttribute("src"); if (url) URL.revokeObjectURL(url); url = null; }
function xoaHet() { boPdf(); f.reset(); location.replace("/"); }

f.onsubmit = async e => {
  e.preventDefault();
  nut.disabled = true; nut.textContent = "Đang tạo bản in...";
  try {
    const r = await fetch("/mau/{{ bm.id }}/pdf", {method: "POST", body: new URLSearchParams(new FormData(f))});
    if (!r.ok) {
      let loi = ["Có lỗi. Vui lòng báo cán bộ."];
      try { loi = (await r.json()).loi; } catch (_) {}
      alert(loi.join("\\n")); return;
    }
    boPdf(); url = URL.createObjectURL(await r.blob());
    khung.src = url + "#toolbar=0&navpanes=0";
    f.hidden = true; ket.hidden = false; scrollTo(0, 0);
  } catch (_) { alert("Mất kết nối tới máy chủ."); }
  finally { nut.disabled = false; nut.textContent = "Xem trước"; }
};
document.getElementById("in").onclick = () => { khung.contentWindow.focus(); khung.contentWindow.print(); };
document.getElementById("sua").onclick = () => { boPdf(); ket.hidden = true; f.hidden = false; };
document.getElementById("xong").onclick = xoaHet;

// Tự xóa khi không thao tác: nhắc ở giây 90, xóa ở giây 120
let cuoi = Date.now();
["input", "pointerdown", "pointermove", "keydown", "scroll"].forEach(
  s => addEventListener(s, () => { cuoi = Date.now(); }, true));
setInterval(() => {
  const nghi = (Date.now() - cuoi) / 1000;
  document.getElementById("nhac").hidden = nghi < 90;
  document.getElementById("giay").textContent = Math.max(0, Math.ceil(120 - nghi));
  if (nghi >= 120) xoaHet();
}, 1000);
addEventListener("pageshow", e => { if (e.persisted) location.reload(); });
</script>
{% endblock %}"""

DANG_NHAP = """{% extends "khung.html" %}{% block noi_dung %}
<form method="post" class="the" style="max-width:420px;margin:30px auto">
 <h1>Quản trị</h1>
 <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 <label>Tên đăng nhập</label><input name="ten" required autofocus>
 <label>Mật khẩu</label><input name="mat_khau" type="password" required>
 <p><button>Đăng nhập</button></p>
</form>{% endblock %}"""

THONG_TIN = """
<label>Tên loại giấy</label><input name="ten" required value="{{ bm.ten if bm else '' }}">
<label>Lĩnh vực</label><input name="linh_vuc" value="{{ bm.linh_vuc if bm else '' }}">
<label>Từ khóa tìm kiếm</label><input name="tu_khoa" value="{{ bm.tu_khoa if bm else '' }}">
<label>Hồ sơ cần mang theo (mỗi dòng một mục)</label><textarea name="checklist" rows="4">{{ bm.checklist if bm else '' }}</textarea>
<label><input type="checkbox" name="ky_tai_quay" {% if bm and bm.ky_tai_quay %}checked{% endif %}>Người dân phải ký tại quầy</label>
"""

QUAN_TRI = """{% extends "khung.html" %}{% block noi_dung %}
<div class="the"><h2>Danh sách biểu mẫu</h2><table>
<tr><th>Tên</th><th>Lĩnh vực</th><th>Trạng thái</th><th>Lượt tạo PDF</th></tr>
{% for b in ds %}<tr><td><a href="{{ url_for('sua', bid=b.id) }}">{{ b.ten }}</a></td><td>{{ b.linh_vuc }}</td>
<td>{{ "Đã công bố" if b.cong_bo else "Đang ẩn" }}</td><td>{{ b.luot }}</td></tr>{% endfor %}
</table></div>
<form method="post" action="{{ url_for('them') }}" enctype="multipart/form-data" class="the">
 <h2>Thêm loại giấy</h2><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 {% set bm = none %}{% include "thong_tin.html" %}
 <label>Template Word (.docx), chỗ điền ghi dạng <code>{{ "{{ ho_ten }}" }}</code></label>
 <input type="file" name="file" accept=".docx" required>
 <p><button>Thêm</button></p>
</form>
<form method="post" action="{{ url_for('doi_mat_khau') }}" class="the">
 <h2>Đổi mật khẩu</h2><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 <label>Mật khẩu cũ</label><input type="password" name="cu" required>
 <label>Mật khẩu mới</label><input type="password" name="moi" minlength="10" required>
 <p><button>Đổi</button></p>
</form>{% endblock %}"""

SUA = """{% extends "khung.html" %}{% block noi_dung %}
<p><a href="{{ url_for('quan_tri') }}">← Danh sách</a></p>
<h1>{{ bm.ten }} ({{ "đã công bố" if bm.cong_bo else "đang ẩn" }})</h1>
<p><a class="nut phu" target="_blank" href="{{ url_for('xem_thu', bid=bm.id) }}">Xem thử PDF</a></p>
<form method="post" action="{{ url_for('cong_bo', bid=bm.id) }}"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 <button>{{ "Ẩn biểu mẫu" if bm.cong_bo else "Công bố" }}</button></form>

<form method="post" action="{{ url_for('luu_truong', bid=bm.id) }}" class="the">
 <h2>Các trường</h2><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 <table><tr><th>Thứ tự</th><th>Mã</th><th>Nhãn</th><th>Kiểu</th><th>Nhóm</th><th>Gợi ý</th><th>Dòng</th><th>Bắt buộc</th></tr>
 {% for f in truong %}<tr>
  <td><input type="number" name="{{ f.ten }}.thu_tu" value="{{ loop.index }}" style="width:70px"></td>
  <td><code>{{ f.ten }}</code></td>
  <td><input name="{{ f.ten }}.nhan" value="{{ f.nhan }}"></td>
  <td><select name="{{ f.ten }}.kieu">{% for k, v in kieu.items() %}<option value="{{ k }}" {% if k == f.kieu %}selected{% endif %}>{{ v }}</option>{% endfor %}</select></td>
  <td><input name="{{ f.ten }}.nhom" value="{{ f.nhom }}"></td>
  <td><input name="{{ f.ten }}.goi_y" value="{{ f.goi_y }}"></td>
  <td><input type="number" name="{{ f.ten }}.so_dong" value="{{ f.so_dong }}" min="1" max="30" style="width:70px"></td>
  <td><input type="checkbox" name="{{ f.ten }}.bat_buoc" {% if f.bat_buoc %}checked{% endif %}></td>
 </tr>{% endfor %}</table>
 <p><button>Lưu trường</button></p>
</form>

<form method="post" action="{{ url_for('luu_thong_tin', bid=bm.id) }}" class="the">
 <h2>Thông tin</h2><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 {% include "thong_tin.html" %}<p><button>Lưu thông tin</button></p>
</form>

<div class="the"><h2>Template</h2>
 <form method="post" action="{{ url_for('tai_template_moi', bid=bm.id) }}" enctype="multipart/form-data">
  <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
  <input type="file" name="file" accept=".docx" required><p><button>Tải bản mới</button></p></form>
 {% for p in ban %}<form method="post" action="{{ url_for('dung_phien_ban', bid=bm.id, pid=p.id) }}">
  <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
  <p>Bản {{ p.tao_luc }} {% if p.id == bm.phien_ban_id %}<b>(đang dùng)</b>{% else %}<button class="phu">Dùng lại</button>{% endif %}</p></form>
 {% endfor %}
</div>

<form method="post" action="{{ url_for('xoa', bid=bm.id) }}" onsubmit="return confirm('Xóa hẳn biểu mẫu và mọi phiên bản?')">
 <input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button class="do">Xóa biểu mẫu</button></form>
{% endblock %}"""

TRANG = {
    "khung.html": KHUNG, "trang_chu.html": TRANG_CHU, "dien_mau.html": DIEN_MAU,
    "dang_nhap.html": DANG_NHAP, "quan_tri.html": QUAN_TRI, "sua.html": SUA,
    "thong_tin.html": THONG_TIN,
}
