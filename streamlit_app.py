import streamlit as st
from streamlit_gsheets import GSheetsConnection
from pathlib import Path
from datetime import date, datetime
import pandas as pd
import altair as alt
import io
import json
import base64
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

APP_DIR = Path(__file__).parent
UPLOAD_DIR = APP_DIR / "dokumentasi_sigapda"
UPLOAD_DIR.mkdir(exist_ok=True)

def find_logo(candidates):
    for name in candidates:
        p = APP_DIR / name
        if p.exists():
            return p.name
    return ""

LOGO_BULUNGAN = find_logo(["logo_bulungan.png.png", "logo_bulungan.png", "bulungan.png"])
LOGO_SATPOLPP = find_logo(["logo_satpolpp.png.png", "logo_satpolpp.png", "satpolpp.png"])

st.set_page_config(
    page_title="SIGAPDA — Penegakan Perda Satpol PP Bulungan",
    page_icon=LOGO_SATPOLPP if LOGO_SATPOLPP else "⚖️",
    layout="wide"
)

def get_img_base64(filename):
    if not filename:
        return ""
    path = APP_DIR / filename
    if path.exists():
        return base64.b64encode(path.read_bytes()).decode()
    return ""

st.markdown("""
<style>
@import url('https://googleapis.com');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif; color:#2d3138;}
.stApp {background:linear-gradient(135deg,#f3f4f6 0%,#e5e7eb 100%); color:#2d3138;}
.block-container {padding-top:1.35rem; padding-bottom:2rem; max-width:1500px;}

[data-testid="stSidebar"] {background:#2f343d;}
[data-testid="stSidebar"] * {color:#f3f4f6 !important;}
[data-testid="stSidebar"] input {background-color:#3b424d !important; color:#ffffff !important; border-color:#525b69 !important;}

.hero {background:linear-gradient(115deg,#373d47 0%,#635b57 55%,#f69946 100%);padding:24px 30px;border-radius:20px;color:#ffffff !important;margin-bottom:20px;box-shadow:0 10px 28px rgba(47,52,61,0.16);display:flex;align-items:center;justify-content:space-between;gap:20px;}
.hero-text h1 {font-size:30px;font-weight:800;margin:0 0 5px 0;color:#ffffff !important;}
.hero-text p {margin:0;color:#f3f4f6 !important;font-size:14px;}
.eyebrow {font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#fed7aa !important;font-weight:700;margin-bottom:4px;}
.hero-logos {display:flex;align-items:center;gap:14px;background:rgba(255,255,255,0.18);padding:10px 16px;border-radius:14px;}
.hero-logos img {height:54px;width:auto;object-fit:contain;}

.metric {background:#ffffff;border:1px solid #d1d5db;border-top:4px solid #fb923c;border-radius:16px;padding:17px 19px;box-shadow:0 5px 16px rgba(47,52,61,0.06);min-height:112px;}
.metric .label {font-size:12px;color:#6b7280 !important;font-weight:600;}
.metric .value {font-size:27px;font-weight:800;color:#2f343d !important;margin-top:6px;}
.metric .hint {font-size:11px;color:#9ca3af !important;margin-top:2px;}
.section-title {font-size:19px;font-weight:800;color:#2f343d !important;margin:8px 0 12px;}

div.stButton > button, div[data-testid="stFormSubmitButton"] > button {background:#f68b33 !important;color:#ffffff !important;border:0;border-radius:10px;font-weight:700;padding:.55rem 1rem;}
div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {background:#e07219 !important;color:#ffffff !important;border:0;}
div.stButton > button p, div[data-testid="stFormSubmitButton"] > button p {color:#ffffff !important;}
div[data-testid="stForm"] {background:#ffffff !important;padding:18px;border-radius:16px;border:1px solid #d1d5db;}
div[data-testid="stForm"] label, div[data-testid="stForm"] p, .stApp label, .stApp h2, .stApp h3 {color:#2f343d !important; font-weight:600;}
div[data-testid="stForm"] input, div[data-testid="stForm"] textarea, div[data-testid="stForm"] [data-baseweb="select"] > div,
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div {background-color:#f9fafb !important; color:#1f2937 !important; border-color:#d1d5db !important;}

[data-testid="stFileUploader"] button, [data-testid="stFileUploader"] button * {color:#ffffff !important; background:#f68b33 !important; -webkit-text-fill-color:#ffffff !important;}
div[data-testid="stDownloadButton"] > button {background:#4b5563 !important; color:#ffffff !important; border:0 !important;}
div[data-testid="stDownloadButton"] > button:hover {background:#374151 !important; color:#ffffff !important;}
div[data-testid="stDownloadButton"] > button * {color:#ffffff !important; -webkit-text-fill-color:#ffffff !important;}

[data-testid="stAlert"],
[data-testid="stAlert"] > div,
div[role="alert"] {
    background-color: #e5e7eb !important;
    border-left: 5px solid #fb923c !important;
    border-radius: 12px !important;
}
[data-testid="stAlert"] *,
div[role="alert"] * {
    color: #1f2937 !important;
    -webkit-text-fill-color: #1f2937 !important;
}
small {color:#6b7280 !important;}

div[data-baseweb="popover"],
div[data-baseweb="popover"] *,
div[data-baseweb="calendar"],
div[data-baseweb="calendar"] *,
div[role="dialog"],
div[role="dialog"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
div[data-baseweb="popover"] > div,
div[data-baseweb="calendar"],
div[role="dialog"] {
    background-color: #2f343d !important;
}
div[data-baseweb="calendar"] [aria-disabled="true"],
div[data-baseweb="calendar"] [aria-disabled="true"] *,
div[data-baseweb="popover"] [aria-disabled="true"],
div[data-baseweb="popover"] [aria-disabled="true"] * {
    color: #9ca3af !important;
    -webkit-text-fill-color: #9ca3af !important;
}
input::placeholder, textarea::placeholder {
    color: #7c838e !important;
    -webkit-text-fill-color: #7c838e !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)


conn = st.connection("gsheets", type=GSheetsConnection)

COLS_KEGIATAN = [
    "no", "jenis_kegiatan", "nomor_register", "tanggal", "lokasi",
    "regulasi", "pasal", "uraian", "sasaran", "jumlah_pelanggar",
    "tindakan", "status", "petugas", "foto", "keterangan", "created_at"
]
COLS_REGULASI = [
    "no", "jenis_regulasi", "nomor_tahun", "tentang", "status", "keterangan", "created_at"
]
COLS_PELANGGAR = [
    "no", "jenis_identitas", "nama", "nik_nib", "kontak", "alamat", "keterangan", "created_at"
]
COLS_USERS = [
    "no", "username", "password", "nama_lengkap", "role"
]

def load_sheet(worksheet_name, default_cols):
    try:
        df = conn.read(worksheet=worksheet_name, ttl=0)
        if df is None or df.empty:
            return pd.DataFrame(columns=default_cols)
        for col in default_cols:
            if col not in df.columns:
                df[col] = ""
        df = df[default_cols].fillna("")
        if not df.empty:
            df["no"] = range(1, len(df) + 1)
        return df
    except Exception:
        return pd.DataFrame(columns=default_cols)

def save_sheet(worksheet_name, df):
    df_clean = df.reset_index(drop=True).copy()
    if not df_clean.empty:
        df_clean["no"] = range(1, len(df_clean) + 1)
    conn.update(worksheet=worksheet_name, data=df_clean)
    st.cache_data.clear()

df_kegiatan = load_sheet("kegiatan", COLS_KEGIATAN)
df_regulasi = load_sheet("regulasi", COLS_REGULASI)
df_pelanggar = load_sheet("pelanggar", COLS_PELANGGAR)
df_users = load_sheet("users", COLS_USERS)

if "auth_role" not in st.session_state:
    st.session_state["auth_role"] = "public"
if "auth_name" not in st.session_state:
    st.session_state["auth_name"] = "Tamu (Lihat Saja)"

ADMIN_PASS = st.secrets.get("admin_password", "Perda2026!")

b64_bulungan = get_img_base64(LOGO_BULUNGAN)
b64_satpol = get_img_base64(LOGO_SATPOLPP)

with st.sidebar:
    logo_html = '<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">'
    if b64_bulungan:
        logo_html += f'<img src="data:image/png;base64,{b64_bulungan}" style="height:44px;width:auto;">'
    if b64_satpol:
        logo_html += f'<img src="data:image/png;base64,{b64_satpol}" style="height:44px;width:auto;">'
    logo_html += '</div>'
    st.markdown(logo_html, unsafe_allow_html=True)

    st.markdown("### SIGAPDA")
    st.caption("SATPOL PP KABUPATEN BULUNGAN\nSistem Informasi Penegakan Peraturan Daerah")
    st.divider()

    if st.session_state["auth_role"] == "admin":
        daftar_menu = [
            "▦ Dashboard",
            "⚖ Data Kegiatan",
            "§ Data Perda / Perkada",
            "♙ Data Pelanggar",
            "▤ Rekap & Laporan",
            "⤓ Cadangan Data",
            "⚙ Kelola Akun User"
        ]
    elif st.session_state["auth_role"] == "user":
        daftar_menu = [
            "▦ Dashboard",
            "⚖ Data Kegiatan",
            "§ Data Perda / Perkada",
            "♙ Data Pelanggar",
            "▤ Rekap & Laporan"
        ]
    else:
        daftar_menu = [
            "▦ Dashboard",
            "▤ Rekap & Laporan"
        ]

    menu = st.radio("Menu Utama", daftar_menu, label_visibility="collapsed")
    st.divider()

    if st.session_state["auth_role"] == "public":
        st.markdown("**🔐 Login Petugas / Admin**")
        in_user = st.text_input("Username", placeholder="admin atau username user", key="login_u")
        in_pass = st.text_input("Password", type="password", placeholder="Masukkan password", key="login_p")
        if st.button("Masuk"):
            u_clean = in_user.strip().lower()
            if u_clean == "admin" and in_pass == ADMIN_PASS:
                st.session_state["auth_role"] = "admin"
                st.session_state["auth_name"] = "Administrator Utama"
                st.rerun()
            else:
                cocok = df_users[
                    (df_users["username"].astype(str).str.strip().str.lower() == u_clean) &
                    (df_users["password"].astype(str) == in_pass)
                ]
                if not cocok.empty:
                    baris_u = cocok.iloc[0]
                    role_val = str(baris_u["role"]).lower()
                    st.session_state["auth_role"] = role_val if role_val in ["admin", "user"] else "user"
                    st.session_state["auth_name"] = str(baris_u["nama_lengkap"]) or str(baris_u["username"])
                    st.rerun()
                else:
                    st.error("Username atau password salah.")
    else:
        st.markdown(f"**👤 {st.session_state['auth_name']}**")
        st.caption(f"Hak Akses: {st.session_state['auth_role'].upper()}")
        if st.button("Keluar (Logout)"):
            st.session_state["auth_role"] = "public"
            st.session_state["auth_name"] = "Tamu (Lihat Saja)"
            st.rerun()

    st.divider()
    st.caption("Versi 2.1 • Database Google Sheets")


logos_banner = ""
if b64_bulungan or b64_satpol:
    logos_banner = '<div class="hero-logos">'
    if b64_bulungan:
        logos_banner += f'<img src="data:image/png;base64,{b64_bulungan}" alt="Logo Bulungan">'
    if b64_satpol:
        logos_banner += f'<img src="data:image/png;base64,{b64_satpol}" alt="Logo Satpol PP">'
    logos_banner += '</div>'

st.markdown(f"""
<div class="hero">
    <div class="hero-text">
        <div class="eyebrow">SATUAN POLISI PAMONG PRAJA • KABUPATEN BULUNGAN</div>
        <h1>SIGAPDA — Sistem Informasi Penegakan Perda</h1>
        <p>Pencatatan, pemantauan tindak lanjut, dan pelaporan kegiatan penegakan Peraturan Daerah & Peraturan Kepala Daerah.</p>
    </div>
    {logos_banner}
</div>
""", unsafe_allow_html=True)

def generate_pdf_rekap(df_export, periode_text):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=25, leftMargin=25, topMargin=25, bottomMargin=25)
    elements = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'CustomTitle', parent=styles['Heading1'], fontSize=14, alignment=TA_CENTER, spaceAfter=4, textColor=colors.HexColor("#2f343d")
    )
    sub_style = ParagraphStyle(
        'CustomSub', parent=styles['Normal'], fontSize=10, alignment=TA_CENTER, spaceAfter=14, textColor=colors.HexColor("#f68b33")
    )
    cell_style = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=8, leading=10)

    elements.append(Paragraph("LAPORAN REKAPITULASI PENEGAKAN PERDA & PERKADA (SIGAPDA)", title_style))
    elements.append(Paragraph(f"SATUAN POLISI PAMONG PRAJA KABUPATEN BULUNGAN • {periode_text}", sub_style))

    table_data = [["No", "Tanggal", "No. Register", "Jenis", "Lokasi", "Dasar Hukum", "Uraian Pelanggaran", "Jml", "Status"]]
    for idx, row in df_export.iterrows():
        dasar_hukum = f"{row.get('regulasi', '')} {row.get('pasal', '')}".strip()
        table_data.append([
            str(len(table_data)),
            str(row.get("tanggal", "")),
            Paragraph(str(row.get("nomor_register", "-")), cell_style),
            str(row.get("jenis_kegiatan", "")),
            Paragraph(str(row.get("lokasi", "")), cell_style),
            Paragraph(dasar_hukum, cell_style),
            Paragraph(str(row.get("uraian", "")), cell_style),
            str(row.get("jumlah_pelanggar", "0")),
            str(row.get("status", ""))
        ])

    col_widths = [25, 62, 75, 62, 105, 130, 185, 32, 70]
    t = Table(table_data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#373d47")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 7),
        ('TOPPADDING', (0, 0), (-1, 0), 7),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 1), (1, -1), 'CENTER'),
        ('ALIGN', (7, 1), (7, -1), 'CENTER'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f4f6")])
    ]))
    elements.append(t)
    doc.build(elements)
    buffer.seek(0)
    return buffer

if menu == "▦ Dashboard":
    st.markdown('<div class="section-title">Ringkasan Penegakan Perda & Perkada</div>', unsafe_allow_html=True)

    total_keg = len(df_kegiatan)
    total_yustisi = len(df_kegiatan[df_kegiatan["jenis_kegiatan"] == "Yustisi"]) if total_keg else 0
    total_nonyustisi = len(df_kegiatan[df_kegiatan["jenis_kegiatan"] == "Non-Yustisi"]) if total_keg else 0
    total_pelanggar_num = pd.to_numeric(df_kegiatan["jumlah_pelanggar"], errors="coerce").fillna(0).sum() if total_keg else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric"><div class="label">▤ Total Kegiatan</div><div class="value">{total_keg}</div><div class="hint">Seluruh operasi & penindakan</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric"><div class="label">⚖ Kegiatan Yustisi</div><div class="value">{total_yustisi}</div><div class="hint">Sidang tindak pidana ringan</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric"><div class="label">◉ Kegiatan Non-Yustisi</div><div class="value">{total_nonyustisi}</div><div class="hint">Pembinaan, teguran & penertiban</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric"><div class="label">♙ Total Pelanggar / Sasaran</div><div class="value">{int(total_pelanggar_num)}</div><div class="hint">Akumulasi objek pelanggaran</div></div>', unsafe_allow_html=True)

    st.write("")
    col_chart, col_recent = st.columns([1, 1.4])

    with col_chart:
        st.markdown('<div class="section-title">Komposisi Kegiatan</div>', unsafe_allow_html=True)
        if total_keg == 0:
            st.info("Belum ada data kegiatan penegakan Perda/Perkada.")
        else:
            komposisi_df = df_kegiatan["jenis_kegiatan"].value_counts().reset_index()
            komposisi_df.columns = ["Jenis", "Jumlah"]
            chart = alt.Chart(komposisi_df).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8).encode(
                x=alt.X("Jenis:N", title="Jenis Kegiatan", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Jumlah:Q", title="Jumlah Kegiatan"),
                color=alt.Color("Jenis:N", scale=alt.Scale(domain=["Yustisi", "Non-Yustisi"], range=["#373d47", "#fb923c"]), legend=None),
                tooltip=["Jenis", "Jumlah"]
            ).properties(height=280)
            st.altair_chart(chart, use_container_width=True)

    with col_recent:
        st.markdown('<div class="section-title">Aktivitas Terbaru</div>', unsafe_allow_html=True)
        if total_keg == 0:
            st.info("Belum ada aktivitas terbaru yang tercatat.")
        else:
            recent_df = df_kegiatan.tail(6).iloc[::-1][["no", "tanggal", "nomor_register", "jenis_kegiatan", "lokasi", "status"]]
            recent_df.columns = ["No", "Tanggal", "No. Register", "Jenis", "Lokasi", "Status"]
            st.dataframe(recent_df, use_container_width=True, hide_index=True)

elif menu == "⚖ Data Kegiatan":
    st.markdown('<div class="section-title">Input & Kelola Kegiatan Penegakan</div>', unsafe_allow_html=True)

    daftar_regulasi = ["-- Pilih Perda / Perkada terkait --"]
    if not df_regulasi.empty:
        for _, r in df_regulasi.iterrows():
            daftar_regulasi.append(f"{r['jenis_regulasi']} No. {r['nomor_tahun']} tentang {r['tentang']}")

    with st.expander("＋ Tambah Kegiatan Penegakan Baru", expanded=True):
        with st.form("form_kegiatan", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                jenis_keg = st.selectbox("Jenis Kegiatan *", ["Non-Yustisi", "Yustisi"])
                tgl_keg = st.date_input("Tanggal Kegiatan *", value=date.today())
                regulasi_pilih = st.selectbox("Perda / Perkada terkait", daftar_regulasi)
            with col2:
                no_reg = st.text_input("Nomor Register", placeholder="Contoh: REG/012/SATPOLPP/2026")
                lokasi_keg = st.text_input("Lokasi Kegiatan *", placeholder="Contoh: Jl. Sengkawit, Tanjung Selor")
                pasal_keg = st.text_input("Pasal / Ketentuan", placeholder="Contoh: Pasal 14 Ayat (2)")
            with col3:
                sasaran_keg = st.text_input("Nama / Objek Sasaran", placeholder="Contoh: PKL Trotoar / Reklame Liar")
                jml_pelanggar = st.number_input("Jumlah Pelanggar / Sasaran", min_value=0, step=1, value=1)
                status_keg = st.selectbox("Status / Tindak Lanjut", ["Dalam Proses", "Selesai", "Perlu Tindak Lanjut", "Monitoring"])

            uraian_keg = st.text_area("Uraian Pelanggaran / Jenis Kegiatan *", placeholder="Jelaskan kronologi temuan pelanggaran di lapangan...")

            c_bawah1, c_bawah2 = st.columns(2)
            with c_bawah1:
                tindakan_keg = st.text_input("Bentuk Tindakan / Hasil", placeholder="Contoh: Teguran tertulis, penyitaan barang bukti, BAP")
                petugas_keg = st.text_input("Petugas Pelaksana", value=st.session_state["auth_name"])
            with c_bawah2:
                foto_file = st.file_uploader("Dokumentasi Foto", type=["jpg", "jpeg", "png"])
                ket_keg = st.text_input("Keterangan Tambahan", placeholder="Catatan lapangan (opsional)")

            submitted = st.form_submit_button("Simpan Kegiatan")
            if submitted:
                if not lokasi_keg.strip() or not uraian_keg.strip():
                    st.error("Kolom bertanda bintang (*) wajib diisi: Tanggal, Lokasi, dan Uraian Pelanggaran.")
                else:
                    foto_name = ""
                    if foto_file is not None:
                        ext = Path(foto_file.name).suffix
                        foto_name = f"keg_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
                        (UPLOAD_DIR / foto_name).write_bytes(foto_file.getbuffer())

                    reg_clean = "" if regulasi_pilih.startswith("--") else regulasi_pilih
                    new_row = pd.DataFrame([{
                        "no": len(df_kegiatan) + 1,
                        "jenis_kegiatan": jenis_keg,
                        "nomor_register": no_reg.strip(),
                        "tanggal": str(tgl_keg),
                        "lokasi": lokasi_keg.strip(),
                        "regulasi": reg_clean,
                        "pasal": pasal_keg.strip(),
                        "uraian": uraian_keg.strip(),
                        "sasaran": sasaran_keg.strip(),
                        "jumlah_pelanggar": int(jml_pelanggar),
                        "tindakan": tindakan_keg.strip(),
                        "status": status_keg,
                        "petugas": petugas_keg.strip(),
                        "foto": foto_name,
                        "keterangan": ket_keg.strip(),
                        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }])
                    df_kegiatan = pd.concat([df_kegiatan, new_row], ignore_index=True)
                    save_sheet("kegiatan", df_kegiatan)
                    st.success("Data kegiatan penegakan berhasil disimpan ke Google Sheets!")
                    st.rerun()

    st.markdown('<div class="section-title">Daftar Kegiatan Tercatat</div>', unsafe_allow_html=True)
    if df_kegiatan.empty:
        st.info("Belum ada data kegiatan.")
    else:
        f1, f2, f3 = st.columns([1, 1, 1.5])
        with f1:
            filter_jenis = st.selectbox("Filter Jenis", ["Semua jenis", "Yustisi", "Non-Yustisi"])
        with f2:
            tahun_list = ["Semua tahun"] + sorted(list(set(df_kegiatan["tanggal"].astype(str).str[:4])), reverse=True)
            filter_tahun = st.selectbox("Filter Tahun", tahun_list)
        with f3:
            cari_teks = st.text_input("Cari Lokasi / Register / Uraian", placeholder="Ketik kata kunci pencarian...")

        df_view = df_kegiatan.copy()
        if filter_jenis != "Semua jenis":
            df_view = df_view[df_view["jenis_kegiatan"] == filter_jenis]
        if filter_tahun != "Semua tahun":
            df_view = df_view[df_view["tanggal"].astype(str).str.startswith(filter_tahun)]
        if cari_teks.strip():
            kw = cari_teks.strip().lower()
            mask = (
                df_view["lokasi"].astype(str).str.lower().str.contains(kw) |
                df_view["nomor_register"].astype(str).str.lower().str.contains(kw) |
                df_view["uraian"].astype(str).str.lower().str.contains(kw)
            )
            df_view = df_view[mask]

        tampil_cols = ["no", "tanggal", "nomor_register", "jenis_kegiatan", "lokasi", "regulasi", "uraian", "jumlah_pelanggar", "status"]
        st.dataframe(df_view[tampil_cols], use_container_width=True, hide_index=True)

        col_exp, col_del = st.columns([1, 2])
        with col_exp:
            csv_data = df_view.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Ekspor Excel (CSV)", data=csv_data, file_name=f"sigapda_kegiatan_{date.today()}.csv", mime="text/csv")
        if st.session_state["auth_role"] == "admin":
            with col_del:
                with st.popover("🗑️ Hapus Data Kegiatan"):
                    no_hapus = st.selectbox("Pilih Nomor Urut (No) Kegiatan untuk dihapus", df_view["no"].tolist())
                    if st.button("Konfirmasi Hapus Kegiatan"):
                        df_kegiatan = df_kegiatan[df_kegiatan["no"] != no_hapus].reset_index(drop=True)
                        save_sheet("kegiatan", df_kegiatan)
                        st.success("Data kegiatan berhasil dihapus dan nomor diurutkan ulang.")
                        st.rerun()


elif menu == "§ Data Perda / Perkada":
    st.markdown('<div class="section-title">Kelola Daftar Regulasi (Dasar Hukum)</div>', unsafe_allow_html=True)

    with st.form("form_regulasi", clear_on_submit=True):
        r1, r2, r3 = st.columns(3)
        with r1:
            jenis_reg = st.selectbox("Jenis Regulasi *", ["Peraturan Daerah", "Peraturan Kepala Daerah"])
        with r2:
            nomor_tahun = st.text_input("Nomor dan Tahun *", placeholder="Contoh: Nomor 3 Tahun 2021")
        with r3:
            status_reg = st.selectbox("Status", ["Berlaku", "Diubah", "Dicabut", "Belum diverifikasi"])

        tentang_reg = st.text_input("Tentang *", placeholder="Contoh: Ketertiban Umum dan Ketenteraman Masyarakat")
        ket_reg = st.text_input("Keterangan", placeholder="Catatan tambahan regulasi (opsional)")

        if st.form_submit_button("Simpan Regulasi"):
            if not nomor_tahun.strip() or not tentang_reg.strip():
                st.error("Nomor/Tahun dan Tentang wajib diisi.")
            else:
                new_reg = pd.DataFrame([{
                    "no": len(df_regulasi) + 1,
                    "jenis_regulasi": jenis_reg,
                    "nomor_tahun": nomor_tahun.strip(),
                    "tentang": tentang_reg.strip(),
                    "status": status_reg,
                    "keterangan": ket_reg.strip(),
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }])
                df_regulasi = pd.concat([df_regulasi, new_reg], ignore_index=True)
                save_sheet("regulasi", df_regulasi)
                st.success("Regulasi berhasil ditambahkan!")
                st.rerun()

    st.markdown('<div class="section-title">Daftar Regulasi Tersimpan</div>', unsafe_allow_html=True)
    if df_regulasi.empty:
        st.info("Belum ada data Perda / Perkada.")
    else:
        st.dataframe(df_regulasi[["no", "jenis_regulasi", "nomor_tahun", "tentang", "status", "keterangan"]], use_container_width=True, hide_index=True)
        if st.session_state["auth_role"] == "admin":
            with st.popover("🗑️ Hapus Regulasi"):
                no_reg_del = st.selectbox("Pilih Nomor Urut (No) Regulasi", df_regulasi["no"].tolist())
                if st.button("Konfirmasi Hapus Regulasi"):
                    df_regulasi = df_regulasi[df_regulasi["no"] != no_reg_del].reset_index(drop=True)
                    save_sheet("regulasi", df_regulasi)
                    st.success("Regulasi dihapus dan nomor diurutkan ulang.")
                    st.rerun()

elif menu == "♙ Data Pelanggar":
    st.markdown('<div class="section-title">Register Identitas Pelanggar</div>', unsafe_allow_html=True)

    with st.form("form_pelanggar", clear_on_submit=True):
        p1, p2, p3 = st.columns(3)
        with p1:
            jenis_id = st.selectbox("Jenis Identitas *", ["Perseorangan", "Badan Usaha", "Kelompok / Lainnya"])
            nama_pel = st.text_input("Nama / Nama Badan Usaha *", placeholder="Nama lengkap atau nama toko/perusahaan")
        with p2:
            nik_nib = st.text_input("NIK / NIB (opsional)", placeholder="16 digit NIK atau nomor NIB")
            kontak_pel = st.text_input("Nomor Kontak", placeholder="0812xxxxxxxx")
        with p3:
            alamat_pel = st.text_input("Alamat", placeholder="Alamat domisili atau lokasi usaha")
            ket_pel = st.text_input("Keterangan", placeholder="Catatan riwayat pelanggaran")

        if st.form_submit_button("Simpan Data Pelanggar"):
            if not nama_pel.strip():
                st.error("Nama / Nama Badan Usaha wajib diisi.")
            else:
                new_pel = pd.DataFrame([{
                    "no": len(df_pelanggar) + 1,
                    "jenis_identitas": jenis_id,
                    "nama": nama_pel.strip(),
                    "nik_nib": nik_nib.strip(),
                    "kontak": kontak_pel.strip(),
                    "alamat": alamat_pel.strip(),
                    "keterangan": ket_pel.strip(),
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }])
                df_pelanggar = pd.concat([df_pelanggar, new_pel], ignore_index=True)
                save_sheet("pelanggar", df_pelanggar)
                st.success("Data pelanggar berhasil disimpan!")
                st.rerun()

    st.markdown('<div class="section-title">Daftar Pelanggar Tercatat</div>', unsafe_allow_html=True)
    if df_pelanggar.empty:
        st.info("Belum ada data pelanggar.")
    else:
        st.dataframe(df_pelanggar[["no", "jenis_identitas", "nama", "nik_nib", "kontak", "alamat", "keterangan"]], use_container_width=True, hide_index=True)
        if st.session_state["auth_role"] == "admin":
            with st.popover("🗑️ Hapus Data Pelanggar"):
                no_pel_del = st.selectbox("Pilih Nomor Urut (No) Pelanggar", df_pelanggar["no"].tolist())
                if st.button("Konfirmasi Hapus Pelanggar"):
                    df_pelanggar = df_pelanggar[df_pelanggar["no"] != no_pel_del].reset_index(drop=True)
                    save_sheet("pelanggar", df_pelanggar)
                    st.success("Data pelanggar dihapus dan nomor diurutkan ulang.")
                    st.rerun()

elif menu == "▤ Rekap & Laporan":
    st.markdown('<div class="section-title">Rekapitulasi & Cetak Laporan Resmi</div>', unsafe_allow_html=True)

    col_d1, col_d2, col_d3 = st.columns(3)
    with col_d1:
        tgl_dari = st.date_input("Dari Tanggal", value=date(date.today().year, 1, 1))
    with col_d2:
        tgl_sampai = st.date_input("Sampai Tanggal", value=date.today())
    with col_d3:
        jenis_rekap = st.selectbox("Jenis Kegiatan", ["Semua jenis", "Yustisi", "Non-Yustisi"])

    if df_kegiatan.empty:
        st.info("Belum ada data kegiatan untuk direkap.")
    else:
        df_rep = df_kegiatan.copy()
        df_rep["tgl_dt"] = pd.to_datetime(df_rep["tanggal"], errors="coerce").dt.date
        df_rep = df_rep[(df_rep["tgl_dt"] >= tgl_dari) & (df_rep["tgl_dt"] <= tgl_sampai)]
        if jenis_rekap != "Semua jenis":
            df_rep = df_rep[df_rep["jenis_kegiatan"] == jenis_rekap]

        st.write(f"Menampilkan **{len(df_rep)}** kegiatan pada periode **{tgl_dari}** s.d. **{tgl_sampai}**:")
        cols_rep = ["no", "tanggal", "nomor_register", "jenis_kegiatan", "lokasi", "regulasi", "uraian", "jumlah_pelanggar", "status"]
        st.dataframe(df_rep[cols_rep], use_container_width=True, hide_index=True)

        if not df_rep.empty:
            b1, b2 = st.columns(2)
            with b1:
                pdf_buf = generate_pdf_rekap(df_rep, f"Periode {tgl_dari} s.d. {tgl_sampai} ({jenis_rekap})")
                st.download_button(
                    "🖨️ Cetak / Simpan Laporan PDF",
                    data=pdf_buf,
                    file_name=f"Laporan_SIGAPDA_{tgl_dari}_{tgl_sampai}.pdf",
                    mime="application/pdf"
                )
            with b2:
                csv_rep = df_rep[cols_rep].to_csv(index=False).encode("utf-8")
                st.download_button(
                    "📥 Ekspor Rekap Excel (CSV)",
                    data=csv_rep,
                    file_name=f"Rekap_SIGAPDA_{tgl_dari}_{tgl_sampai}.csv",
                    mime="text/csv"
                )

elif menu == "⤓ Cadangan Data" and st.session_state["auth_role"] == "admin":
    st.markdown('<div class="section-title">Ekspor & Pulihkan Cadangan Data (JSON)</div>', unsafe_allow_html=True)

    col_bk1, col_bk2 = st.columns(2)
    with col_bk1:
        st.subheader("Ekspor Cadangan")
        st.write("Unduh seluruh data kegiatan, regulasi, dan pelanggar dalam satu file JSON sebagai cadangan lokal.")
        backup_payload = {
            "app": "SIGAPDA",
            "exported_at": datetime.now().isoformat(),
            "kegiatan": df_kegiatan.to_dict(orient="records"),
            "regulasi": df_regulasi.to_dict(orient="records"),
            "pelanggar": df_pelanggar.to_dict(orient="records")
        }
        st.download_button(
            "⤓ Unduh Cadangan Data (.json)",
            data=json.dumps(backup_payload, indent=2, ensure_ascii=False).encode("utf-8"),
            file_name=f"backup_sigapda_{date.today()}.json",
            mime="application/json"
        )

    with col_bk2:
        st.subheader("Pulihkan Cadangan")
        st.write("Impor file cadangan JSON SIGAPDA. Data baru akan ditambahkan ke database.")
        up_json = st.file_uploader("Pilih file backup (.json)", type=["json"])
        if up_json is not None:
            if st.button("Proses Pulihkan Data"):
                try:
                    raw = json.loads(up_json.read().decode("utf-8"))
                    if "kegiatan" in raw and len(raw["kegiatan"]) > 0:
                        df_in_keg = pd.DataFrame(raw["kegiatan"])
                        df_kegiatan = pd.concat([df_kegiatan, df_in_keg], ignore_index=True)
                        save_sheet("kegiatan", df_kegiatan)
                    if "regulasi" in raw and len(raw["regulasi"]) > 0:
                        df_in_reg = pd.DataFrame(raw["regulasi"])
                        df_regulasi = pd.concat([df_regulasi, df_in_reg], ignore_index=True)
                        save_sheet("regulasi", df_regulasi)
                    if "pelanggar" in raw and len(raw["pelanggar"]) > 0:
                        df_in_pel = pd.DataFrame(raw["pelanggar"])
                        df_pelanggar = pd.concat([df_pelanggar, df_in_pel], ignore_index=True)
                        save_sheet("pelanggar", df_pelanggar)
                    st.success("Cadangan data berhasil dipulihkan dan nomor urut diperbarui!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal membaca file cadangan: {e}")

elif menu == "⚙ Kelola Akun User" and st.session_state["auth_role"] == "admin":
    st.markdown('<div class="section-title">Manajemen Akun Pengguna (Petugas & Admin)</div>', unsafe_allow_html=True)

    with st.form("form_user", clear_on_submit=True):
        u1, u2, u3, u4 = st.columns(4)
        with u1:
            in_uname = st.text_input("Username *", placeholder="Contoh: regu1")
        with u2:
            in_upass = st.text_input("Password *", placeholder="Password login")
        with u3:
            in_unama = st.text_input("Nama Lengkap / Regu *", placeholder="Contoh: Regu I Penegakan")
        with u4:
            in_urole = st.selectbox("Peran (Role)", ["user", "admin"])

        if st.form_submit_button("Tambah Akun Pengguna"):
            if not in_uname.strip() or not in_upass.strip() or not in_unama.strip():
                st.error("Semua kolom akun wajib diisi.")
            elif in_uname.strip().lower() == "admin":
                st.error("Username 'admin' sudah digunakan sebagai akun utama sistem.")
            else:
                new_u = pd.DataFrame([{
                    "no": len(df_users) + 1,
                    "username": in_uname.strip(),
                    "password": in_upass.strip(),
                    "nama_lengkap": in_unama.strip(),
                    "role": in_urole
                }])
                df_users = pd.concat([df_users, new_u], ignore_index=True)
                save_sheet("users", df_users)
                st.success(f"Akun '{in_uname.strip()}' berhasil ditambahkan!")
                st.rerun()

    st.markdown('<div class="section-title">Daftar Akun Pengguna Terdaftar</div>', unsafe_allow_html=True)
    if df_users.empty:
        st.info("Belum ada akun user petugas tambahan. Saat ini hanya tersedia akun utama 'admin'.")
    else:
        st.dataframe(df_users[["no", "username", "nama_lengkap", "role"]], use_container_width=True, hide_index=True)
        with st.popover("🗑️ Hapus Akun Pengguna"):
            no_u_del = st.selectbox("Pilih Nomor Urut (No) Akun", df_users["no"].tolist())
            if st.button("Konfirmasi Hapus Akun"):
                df_users = df_users[df_users["no"] != no_u_del].reset_index(drop=True)
                save_sheet("users", df_users)
                st.success("Akun pengguna berhasil dihapus.")
                st.rerun()
