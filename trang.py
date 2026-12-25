"""Giao diện HTML (Jinja2). Không dùng thư viện hay font tải từ ngoài, chạy được trong mạng nội bộ."""

CSS = """
:root{--xanh:#0f4c81;--xanh-dam:#0a3a63;--xanh-nhat:#e8f1fa;--do:#b3261e;--chu:#1c2b3a;
 --mo:#5b6b7c;--vien:#d8e1ea;--nen:#f3f6fa;--bong:0 1px 2px #0b23400f,0 8px 24px #0b234012}
*{box-sizing:border-box} [hidden]{display:none!important}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:var(--nen);color:var(--chu);
 font:17px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--xanh);text-decoration:none}
.khoi{width:100%;max-width:1040px;margin:0 auto;padding:0 20px}
header{background:var(--xanh);color:#fff;border-bottom:4px solid #d9a520}
header .khoi{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:14px;padding-bottom:14px}
.hieu{display:flex;align-items:center;gap:14px;color:#fff}
.hieu svg{flex:none;width:44px;height:44px;padding:9px;border-radius:12px;background:#ffffff1f}
.hieu small{display:block;font-size:.75rem;letter-spacing:.08em;opacity:.85}
.hieu strong{display:block;font-size:1.05rem;line-height:1.3}
.menu{display:flex;align-items:center;gap:10px;white-space:nowrap}
.menu a,.menu button{color:#fff;background:transparent;border:1px solid #ffffff66;border-radius:8px;
 padding:7px 14px;font-size:.9rem;font-weight:600;min-height:0}
.menu a:hover,.menu button:hover{background:#ffffff22}
main{flex:1;padding-top:28px;padding-bottom:48px}
footer{border-top:1px solid var(--vien);background:#fff;color:var(--mo);font-size:.85rem;padding:18px 0;text-align:center}
h1{font-size:1.65rem;line-height:1.3;margin:0 0 6px} h2{font-size:1.05rem;margin:0 0 14px;color:var(--xanh-dam)}
.phu-de{color:var(--mo);margin:0 0 20px}
input,select,textarea{font:inherit;width:100%;padding:11px 13px;border:1px solid #b9c7d6;border-radius:10px;background:#fff;color:inherit}
input:focus,select:focus,textarea:focus{outline:3px solid #0f4c8133;border-color:var(--xanh)}
input[type=checkbox]{width:20px;height:20px;flex:none;accent-color:var(--xanh)}
input[type=file]{border-style:dashed;background:var(--nen)}
label{display:block;font-weight:600;font-size:.93rem;margin:14px 0 6px}
.chon-o{display:flex;align-items:center;gap:10px;font-weight:400}
button,.nut{font:inherit;font-weight:600;display:inline-block;min-height:46px;border:1px solid transparent;border-radius:10px;
 padding:9px 22px;background:var(--xanh);color:#fff;cursor:pointer}
button:hover,.nut:hover{filter:brightness(1.1)} button:disabled{opacity:.6;cursor:wait}
.phu{background:#fff;color:var(--xanh);border-color:#b9c7d6} .do{background:var(--do)}
.hang{display:flex;flex-wrap:wrap;gap:10px;align-items:center} .hang form{margin:0}
.the{background:#fff;border:1px solid var(--vien);border-radius:16px;padding:22px 24px;margin:0 0 18px;box-shadow:var(--bong)}
.bao{background:#fff7e0;border:1px solid #f0d58a;border-radius:12px;padding:12px 16px;margin:0 0 16px}
.tin{background:var(--xanh-nhat);border-color:#c3d8ee}
.luoi{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}
.muc{display:flex;align-items:center;justify-content:space-between;gap:12px;background:#fff;border:1px solid var(--vien);
 border-radius:14px;padding:18px 20px;font-weight:600;color:var(--chu);box-shadow:var(--bong);transition:.15s}
.muc:hover{border-color:var(--xanh);transform:translateY(-2px)} .muc span:last-child{color:var(--xanh);font-size:1.4rem}
.linh-vuc{font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;color:var(--mo);margin:28px 0 10px}
.tim{position:relative;max-width:720px;margin:0 auto}
.tim svg{position:absolute;left:18px;top:19px;width:22px;height:22px;color:var(--mo)}
.tim input{font-size:1.15rem;padding:17px 18px 17px 52px;border-radius:14px;box-shadow:var(--bong)}
#goiy{position:absolute;z-index:5;left:0;right:0;list-style:none;margin:6px 0 0;padding:6px;background:#fff;
 border:1px solid var(--vien);border-radius:14px;box-shadow:0 16px 40px #0b234026;text-align:left}
#goiy:empty{display:none}
#goiy li{padding:11px 14px;border-radius:9px;cursor:pointer} #goiy li.chon,#goiy li:hover{background:var(--xanh-nhat)}
.dau{text-align:center;padding:12px 0 8px}
.buoc{display:flex;gap:8px;list-style:none;margin:0 0 20px;padding:0;font-size:.9rem;color:var(--mo)}
.buoc li{flex:1;border-top:4px solid var(--vien);padding-top:8px}
.buoc li.dang{border-color:var(--xanh);color:var(--xanh);font-weight:700}
.hep{max-width:860px;margin:0 auto}
.truong{display:grid;grid-template-columns:1fr 1fr;column-gap:18px} .truong .rong{grid-column:1/-1}
.truong>div{min-width:0}
.thanh{position:sticky;bottom:0;display:flex;gap:10px;justify-content:flex-end;flex-wrap:wrap;
 padding:14px 0;background:linear-gradient(#f3f6fa00,var(--nen) 30%)}
iframe{width:100%;height:75vh;border:1px solid var(--vien);border-radius:12px;background:#fff}
.cuon{overflow-x:auto} table{width:100%;border-collapse:collapse;font-size:.9rem}
th{text-align:left;font-size:.75rem;text-transform:uppercase;letter-spacing:.05em;color:var(--mo)}
td,th{padding:10px 8px;border-bottom:1px solid var(--vien)} .rong-bang{min-width:920px}
.rong-bang input,.rong-bang select{padding:7px 9px;font-size:.9rem}
.nhan{display:inline-block;border-radius:99px;padding:2px 10px;font-size:.8rem;font-weight:600;background:#eceff3;color:var(--mo)}
.nhan.on{background:#e3f4e8;color:#17663a}
@media(max-width:640px){.truong{grid-template-columns:1fr} .the{padding:18px 16px} .hieu strong{font-size:.9rem}
 .hieu svg{display:none} h1{font-size:1.35rem}}
"""

KHUNG = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Biểu mẫu - Trung tâm PVHCC phường Trần Lãm</title>
<style>""" + CSS + """</style></head><body>
<header><div class="khoi">
 <a class="hieu" href="/">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/></svg>
  <span><small>UBND PHƯỜNG TRẦN LÃM</small><strong>Trung tâm Phục vụ hành chính công</strong></span></a>
 <nav class="menu">
 {% if session.get("admin") %}
  <a href="{{ url_for('quan_tri') }}">Quản trị</a>
  <form method="post" action="{{ url_for('dang_xuat') }}" style="margin:0">
   <input type="hidden" name="csrf_token" value="{{ csrf_token() }}"><button>Đăng xuất</button></form>
 {% else %}<a href="{{ url_for('dang_nhap') }}">Đăng nhập</a>{% endif %}
 </nav>
</div></header>
<main class="khoi">
{% for m in get_flashed_messages() %}<div class="bao">{{ m }}</div>{% endfor %}
{% block noi_dung %}{% endblock %}
</main>
<footer><div class="khoi">Công cụ hỗ trợ chuẩn bị biểu mẫu. Không lưu thông tin người dân kê khai.</div></footer>
</body></html>"""

TRANG_CHU = """{% extends "khung.html" %}{% block noi_dung %}
<div class="dau">
 <h1>Bạn cần làm giấy tờ gì?</h1>
 <p class="phu-de">Tìm biểu mẫu, điền thông tin, in ra và nộp tại quầy. Không cần đăng nhập.</p>
 <div class="tim">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>
  <input id="o" autocomplete="off" autofocus aria-label="Tìm biểu mẫu" placeholder="Gõ tên giấy tờ, ví dụ: uy quyen">
  <ul id="goiy"></ul>
 </div>
</div>
{% for lv, nhom in ds|groupby("linh_vuc") %}
 <div class="linh-vuc">{{ lv or "Khác" }}</div>
 <div class="luoi">{% for b in nhom %}<a class="muc" href="{{ url_for('dien_mau', bid=b.id) }}"><span>{{ b.ten }}</span><span>›</span></a>{% endfor %}</div>
{% else %}<div class="the" style="margin-top:28px">Chưa có biểu mẫu nào được công bố.</div>{% endfor %}
<script>
const ds = {{ ds|tojson }};
const bo = s => s.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").replace(/đ/g, "d");
const o = document.getElementById("o"), ul = document.getElementById("goiy");
let kq = [], i = -1;
const mo = b => location.href = "/mau/" + b.id;
function dong(chu, b, chon) {
  const li = document.createElement("li");
  li.textContent = chu;
  if (chon) li.className = "chon";
  if (b) li.onclick = () => mo(b);
  return li;
}
function ve() {
  const ds_dong = kq.map((b, n) => dong(b.ten + (b.linh_vuc ? " — " + b.linh_vuc : ""), b, n === i));
  if (!kq.length && o.value.trim()) ds_dong.push(dong("Không tìm thấy. Vui lòng hỏi cán bộ.", null, false));
  ul.replaceChildren(...ds_dong);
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
<div class="hep">
<p><a href="/">‹ Chọn biểu mẫu khác</a></p>
<h1>{{ bm.ten }}</h1>
<p class="phu-de">Ô để trống sẽ in thành dòng chấm. Ô có dấu * là bắt buộc.</p>
<ol class="buoc"><li id="b-dien" class="dang">1. Điền thông tin</li><li id="b-xem">2. Xem và in</li><li>3. Nộp tại quầy</li></ol>
{% if bm.ky_tai_quay %}<div class="bao"><b>CHƯA KÝ</b> sau khi in. Ký trước mặt cán bộ tại quầy.</div>{% endif %}
{% if bm.checklist %}<div class="the"><h2>Hồ sơ cần mang theo</h2>
 {% for d in bm.checklist.splitlines() if d.strip() %}<label class="chon-o"><input type="checkbox">{{ d }}</label>{% endfor %}</div>{% endif %}

<form id="f" autocomplete="off">
 <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 {% for ten_nhom, ds in nhom.items() %}<div class="the"><h2>{{ ten_nhom or "Thông tin kê khai" }}</h2><div class="truong">
  {% for f in ds %}
   <div {% if f.kieu == "textarea" or "dia_chi" in f.ten or "noi_cu_tru" in f.ten or "thu_tuc" in f.ten %}class="rong"{% endif %}>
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
   </div>
  {% endfor %}</div></div>
 {% endfor %}
 <div class="thanh"><a class="nut phu" href="/">Hủy</a> <button id="xem">Xem trước</button></div>
</form>

<div id="ket" hidden>
 <iframe id="pdf" title="Bản xem trước"></iframe>
 <div class="thanh"><button id="xong" class="do">Xong, xóa dữ liệu</button> <button id="sua" class="phu">Sửa lại</button> <button id="in">In biểu mẫu</button></div>
</div>
</div>
<div id="nhac" class="bao" hidden style="position:fixed;bottom:12px;left:12px;right:12px;z-index:9">
 Màn hình sẽ tự xóa sau <b id="giay"></b> giây. <button>Tôi vẫn đang làm</button></div>

<script>
const f = document.getElementById("f"), ket = document.getElementById("ket"),
      khung = document.getElementById("pdf"), nut = document.getElementById("xem");
let url = null;
const d = new Date(), homNay = new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
document.querySelectorAll("[data-homnay]").forEach(x => x.value = homNay);

function buoc(xem) {
  f.hidden = xem; ket.hidden = !xem;
  document.getElementById("b-dien").className = xem ? "" : "dang";
  document.getElementById("b-xem").className = xem ? "dang" : "";
}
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
    buoc(true); scrollTo(0, 0);
  } catch (_) { alert("Mất kết nối tới máy chủ."); }
  finally { nut.disabled = false; nut.textContent = "Xem trước"; }
};
document.getElementById("in").onclick = () => { khung.contentWindow.focus(); khung.contentWindow.print(); };
document.getElementById("sua").onclick = () => { boPdf(); buoc(false); };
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
 <h1>Đăng nhập quản trị</h1>
 <p class="phu-de">Dành cho cán bộ quản lý biểu mẫu.</p>
 <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 <label for="ten">Tên đăng nhập</label><input id="ten" name="ten" autocomplete="username" required autofocus>
 <label for="mk">Mật khẩu</label><input id="mk" name="mat_khau" type="password" autocomplete="current-password" required>
 <p><button style="width:100%">Đăng nhập</button></p>
</form>{% endblock %}"""

THONG_TIN = """
<div class="truong">
 <div class="rong"><label>Tên loại giấy</label><input name="ten" required value="{{ bm.ten if bm else '' }}"></div>
 <div><label>Lĩnh vực</label><input name="linh_vuc" value="{{ bm.linh_vuc if bm else '' }}"></div>
 <div><label>Từ khóa tìm kiếm</label><input name="tu_khoa" value="{{ bm.tu_khoa if bm else '' }}"></div>
 <div class="rong"><label>Hồ sơ cần mang theo (mỗi dòng một mục)</label><textarea name="checklist" rows="4">{{ bm.checklist if bm else '' }}</textarea>
 <label class="chon-o"><input type="checkbox" name="ky_tai_quay" {% if bm and bm.ky_tai_quay %}checked{% endif %}>Người dân phải ký tại quầy</label></div>
</div>
"""

QUAN_TRI = """{% extends "khung.html" %}{% block noi_dung %}
<h1>Quản lý biểu mẫu</h1>
<p class="phu-de">Bấm vào tên biểu mẫu để chỉnh sửa.</p>
<div class="the cuon"><table>
<tr><th>Tên</th><th>Lĩnh vực</th><th>Trạng thái</th><th>Lượt tạo PDF</th></tr>
{% for b in ds %}<tr><td><a href="{{ url_for('sua', bid=b.id) }}"><b>{{ b.ten }}</b></a></td><td>{{ b.linh_vuc }}</td>
<td><span class="nhan {{ 'on' if b.cong_bo }}">{{ "Đã công bố" if b.cong_bo else "Đang ẩn" }}</span></td><td>{{ b.luot }}</td></tr>
{% else %}<tr><td colspan="4">Chưa có biểu mẫu nào.</td></tr>{% endfor %}
</table></div>
<form method="post" action="{{ url_for('them') }}" enctype="multipart/form-data" class="the">
 <h2>Thêm loại giấy</h2><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 {% set bm = none %}{% include "thong_tin.html" %}
 <label>Template Word (.docx), chỗ điền ghi dạng <code>{{ "{{ ho_ten }}" }}</code></label>
 <input type="file" name="file" accept=".docx" required>
 <p><button>Thêm biểu mẫu</button></p>
</form>
<form method="post" action="{{ url_for('doi_mat_khau') }}" class="the">
 <h2>Đổi mật khẩu</h2><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 <div class="truong">
  <div><label>Mật khẩu cũ</label><input type="password" name="cu" required></div>
  <div><label>Mật khẩu mới (ít nhất 10 ký tự)</label><input type="password" name="moi" minlength="10" required></div>
 </div>
 <p><button>Đổi mật khẩu</button></p>
</form>{% endblock %}"""

SUA = """{% extends "khung.html" %}{% block noi_dung %}
<p><a href="{{ url_for('quan_tri') }}">‹ Danh sách biểu mẫu</a></p>
<h1>{{ bm.ten }}</h1>
<div class="hang" style="margin-bottom:18px">
 <span class="nhan {{ 'on' if bm.cong_bo }}">{{ "Đã công bố" if bm.cong_bo else "Đang ẩn" }}</span>
 <a class="nut phu" target="_blank" href="{{ url_for('xem_thu', bid=bm.id) }}">Xem thử PDF</a>
 <form method="post" action="{{ url_for('cong_bo', bid=bm.id) }}"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
  <button>{{ "Ẩn biểu mẫu" if bm.cong_bo else "Công bố" }}</button></form>
</div>

<form method="post" action="{{ url_for('luu_truong', bid=bm.id) }}" class="the">
 <h2>Các trường</h2><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
 <div class="cuon"><table class="rong-bang"><tr><th>Thứ tự</th><th>Mã</th><th>Nhãn</th><th>Kiểu</th><th>Nhóm</th><th>Gợi ý</th><th>Dòng</th><th>Bắt buộc</th></tr>
 {% for f in truong %}<tr>
  <td><input type="number" name="{{ f.ten }}.thu_tu" value="{{ loop.index }}" style="width:66px"></td>
  <td><code>{{ f.ten }}</code></td>
  <td><input name="{{ f.ten }}.nhan" value="{{ f.nhan }}"></td>
  <td><select name="{{ f.ten }}.kieu">{% for k, v in kieu.items() %}<option value="{{ k }}" {% if k == f.kieu %}selected{% endif %}>{{ v }}</option>{% endfor %}</select></td>
  <td><input name="{{ f.ten }}.nhom" value="{{ f.nhom }}"></td>
  <td><input name="{{ f.ten }}.goi_y" value="{{ f.goi_y }}"></td>
  <td><input type="number" name="{{ f.ten }}.so_dong" value="{{ f.so_dong }}" min="1" max="30" style="width:66px"></td>
  <td><input type="checkbox" name="{{ f.ten }}.bat_buoc" {% if f.bat_buoc %}checked{% endif %}></td>
 </tr>{% endfor %}</table></div>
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
 {% for p in ban %}<form method="post" action="{{ url_for('dung_phien_ban', bid=bm.id, pid=p.id) }}" class="hang" style="padding:8px 0;border-top:1px solid var(--vien)">
  <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
  <span>Bản {{ p.tao_luc.replace("T", " ") }}</span>
  {% if p.id == bm.phien_ban_id %}<span class="nhan on">Đang dùng</span>{% else %}<button class="phu">Dùng lại</button>{% endif %}</form>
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