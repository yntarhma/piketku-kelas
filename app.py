import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

# =====================================================
# 1. KONFIGURASI HALAMAN & DATABASE
# =====================================================
st.set_page_config(
    page_title="PiketKu Kelas",
    page_icon="🧹",
    layout="wide",
    initial_sidebar_state="auto",
)

DB_PATH = Path(__file__).resolve().parent / "piketku.db"
ADMIN_PASSWORD = "admin123"  # Ubah kata sandi admin sesuai kebutuhan


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS mahasiswa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL UNIQUE,
                nim TEXT NOT NULL UNIQUE,
                kelompok TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS riwayat_piket (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tanggal TEXT NOT NULL,
                nama TEXT NOT NULL,
                nim TEXT NOT NULL,
                hari TEXT NOT NULL,
                kelompok TEXT NOT NULL,
                tugas TEXT NOT NULL,
                kehadiran TEXT NOT NULL,
                sanksi TEXT NOT NULL,
                catatan TEXT NOT NULL,
                keterangan TEXT NOT NULL
            )
            """
        )
        conn.commit()


def ambil_semua_mahasiswa():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT nama, nim, kelompok FROM mahasiswa ORDER BY id ASC"
        ).fetchall()
    return [{"Nama": r[0], "NIM": r[1], "Kelompok": r[2]} for r in rows]


def tambah_mahasiswa_db(nama, nim, kelompok):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO mahasiswa (nama, nim, kelompok) VALUES (?, ?, ?)",
            (nama, nim, kelompok),
        )
        conn.commit()


def update_mahasiswa_db(nama_lama, nama_baru, nim_baru, kelompok_baru):
    with get_connection() as conn:
        conn.execute(
            "UPDATE mahasiswa SET nama = ?, nim = ?, kelompok = ? WHERE nama = ?",
            (nama_baru, nim_baru, kelompok_baru, nama_lama),
        )
        conn.execute(
            "UPDATE riwayat_piket SET nama = ?, nim = ? WHERE nama = ?",
            (nama_baru, nim_baru, nama_lama),
        )
        conn.commit()


def hapus_mahasiswa_db(nama):
    with get_connection() as conn:
        conn.execute("DELETE FROM mahasiswa WHERE nama = ?", (nama,))
        conn.execute("DELETE FROM riwayat_piket WHERE nama = ?", (nama,))
        conn.commit()


def ambil_semua_riwayat():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, tanggal, nama, nim, hari, kelompok, tugas,
                   kehadiran, sanksi, catatan, keterangan
            FROM riwayat_piket
            ORDER BY id ASC
            """
        ).fetchall()
    return [
        {
            "ID": r[0],
            "Tanggal": r[1],
            "Nama": r[2],
            "NIM": r[3],
            "Hari": r[4],
            "Kelompok": r[5],
            "Tugas": r[6],
            "Kehadiran": r[7],
            "Sanksi": r[8],
            "Catatan": r[9],
            "Keterangan": r[10],
        }
        for r in rows
    ]


def tambah_riwayat_db(data):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO riwayat_piket (
                tanggal, nama, nim, hari, kelompok, tugas,
                kehadiran, sanksi, catatan, keterangan
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(data["Tanggal"]),
                data["Nama"],
                data["NIM"],
                data["Hari"],
                data["Kelompok"],
                data["Tugas"],
                data["Kehadiran"],
                data["Sanksi"],
                data["Catatan"],
                data["Keterangan"],
            ),
        )
        conn.commit()


def update_riwayat_db(riwayat_id, kehadiran, sanksi, keterangan, catatan):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE riwayat_piket
            SET kehadiran = ?, sanksi = ?, keterangan = ?, catatan = ?
            WHERE id = ?
            """,
            (kehadiran, sanksi, keterangan, catatan, riwayat_id),
        )
        conn.commit()


def hapus_riwayat_db(riwayat_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM riwayat_piket WHERE id = ?", (riwayat_id,))
        conn.commit()


def deteksi_perangkat_mobile():
    """Deteksi otomatis apakah pengguna membuka dari HP/tablet via User-Agent."""
    try:
        headers = st.context.headers
        ua = (headers.get("User-Agent") or "").lower()
        kata_kunci_mobile = ("mobile", "android", "iphone", "ipad", "ipod", "opera mini", "iemobile")
        return any(k in ua for k in kata_kunci_mobile)
    except Exception:
        return False


def render_html(html_text):
    """Render HTML tanpa indentasi 4 spasi agar tidak terbaca sebagai blok kode Markdown."""
    bersih = "\n".join(baris.lstrip() for baris in html_text.splitlines() if baris.strip())
    st.markdown(bersih, unsafe_allow_html=True)


init_db()

# =====================================================
# 2. DATA JADWAL
# =====================================================
jadwal_piket = {
    "Senin": {
        "kelompok": "A",
        "tugas": "Menyapu lantai dan merapikan kelas",
    },
    "Selasa": {
        "kelompok": "B",
        "tugas": "Mengepel lantai dan membersihkan meja",
    },
    "Rabu": {
        "kelompok": "C",
        "tugas": "Menghapus papan tulis dan merapikan kursi",
    },
    "Kamis": {
        "kelompok": "D",
        "tugas": "Membuang sampah dan menyiram tanaman",
    },
    "Jumat": {
        "kelompok": "E",
        "tugas": "Membersihkan jendela dan rak buku",
    },
}

hari_indonesia = {
    0: "Senin",
    1: "Selasa",
    2: "Rabu",
    3: "Kamis",
    4: "Jumat",
    5: "Sabtu",
    6: "Minggu",
}

DAFTAR_MENU = [
    "🏠 Dashboard",
    "👨‍🎓 Data Mahasiswa",
    "📅 Jadwal Piket",
    "📝 Input Kehadiran",
    "📊 Statistik",
    "🏆 Peringkat",
    "📋 Riwayat Piket",
]

# =====================================================
# 3. SESSION STATE & NAVIGASI
# =====================================================
if "tema" not in st.session_state:
    st.session_state.tema = "Gelap"

if "hasil_input" not in st.session_state:
    st.session_state.hasil_input = None

if "menu" not in st.session_state:
    st.session_state.menu = "🏠 Dashboard"

if "menu_mobile_nav" not in st.session_state:
    st.session_state.menu_mobile_nav = st.session_state.menu

if "admin_login" not in st.session_state:
    st.session_state.admin_login = False


def pindah_halaman(tujuan):
    st.session_state.menu = tujuan
    st.session_state.menu_mobile_nav = tujuan


is_mobile = deteksi_perangkat_mobile()

# =====================================================
# 4. PILIHAN TEMA COWO AESTHETIC (MIDNIGHT SLATE & COBALT)
# =====================================================
tema_warna = {
    "Gelap": {
        "background": "#0B1120",
        "bg_grad": "radial-gradient(circle at top right, #172554 0%, #0B1120 48%, #090D16 100%)",
        "sidebar": "#111827",
        "card": "#151F32",
        "hero": "linear-gradient(135deg, #0F172A 0%, #1E293B 55%, #172554 100%)",
        "text": "#F1F5F9",
        "secondary": "#94A3B8",
        "border": "#26354D",
        "input": "#1E293B",
        "input_text": "#F8FAFC",
        "placeholder": "#94A3B8",
        "accent": "#38BDF8",
        "accent_strong": "#2563EB",
        "btn_grad": "linear-gradient(135deg, #2563EB 0%, #0284C7 100%)",
        "btn_hover": "linear-gradient(135deg, #1D4ED8 0%, #0369A1 100%)",
        "pill_bg": "#151F32",
        "badge_bg": "#1E3A5F",
        "badge_text": "#7DD3FC",
        "alert_bg": "#17253B",
    },
    "Terang": {
        "background": "#F1F5F9",
        "bg_grad": "radial-gradient(circle at top right, #E0F2FE 0%, #F1F5F9 45%, #F8FAFC 100%)",
        "sidebar": "#FFFFFF",
        "card": "#FFFFFF",
        "hero": "linear-gradient(135deg, #E2E8F0 0%, #EFF6FF 60%, #DBEAFE 100%)",
        "text": "#0F172A",
        "secondary": "#475569",
        "border": "#CBD5E1",
        "input": "#FFFFFF",
        "input_text": "#0F172A",
        "placeholder": "#64748B",
        "accent": "#2563EB",
        "accent_strong": "#1E40AF",
        "btn_grad": "linear-gradient(135deg, #1E40AF 0%, #2563EB 100%)",
        "btn_hover": "linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 100%)",
        "pill_bg": "#FFFFFF",
        "badge_bg": "#DBEAFE",
        "badge_text": "#1E40AF",
        "alert_bg": "#EFF6FF",
    },
}

warna = tema_warna[st.session_state.tema]

render_html(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: {warna['text']};
    font-size: 13.5px;
    }}

    .stApp {{
    background: {warna['bg_grad']} !important;
    color: {warna['text']} !important;
    }}

    [data-testid="stAppViewContainer"] {{
    background: transparent !important;
    }}

    [data-testid="stHeader"] {{
    background-color: transparent !important;
    }}

    [data-testid="stHeader"] button,
    [data-testid="stHeader"] svg {{
    color: {warna['text']} !important;
    fill: {warna['text']} !important;
    }}

    #MainMenu, footer,
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stHeaderActionElements"],
    [data-testid="stStatusWidget"] {{
    display: none !important;
    }}

    .block-container {{
    max-width: 1080px !important;
    padding: 1.1rem 2rem 2rem 2rem !important;
    }}

    [data-testid="stSidebar"] {{
    background-color: {warna['sidebar']} !important;
    border-right: 1px solid {warna['border']};
    }}

    [data-testid="stSidebar"] * {{
    color: {warna['text']} !important;
    }}

    [data-testid="stSidebar"] div.stButton > button {{
    min-height: 38px !important;
    font-size: 1.05rem !important;
    padding: 0.25rem 0.5rem !important;
    }}

    [data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{
    background: {warna['input']} !important;
    border: 1px solid {warna['border']} !important;
    box-shadow: none !important;
    }}

    [data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {{
    flex-direction: row !important;
    gap: 0.5rem !important;
    }}

    /* Seluruh teks markdown, label widget, radio, & expander */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] *,
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] *,
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] label *,
    [data-testid="stCheckbox"] label,
    [data-testid="stCheckbox"] label *,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary *,
    [data-testid="stExpanderDetails"] p,
    [data-testid="stExpanderDetails"] label {{
    color: {warna['text']} !important;
    }}

    h1 {{
    font-size: 1.35rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.015em;
    margin-bottom: 0.2rem !important;
    }}

    h2 {{ font-size: 1.12rem !important; font-weight: 700 !important; }}
    h3 {{ font-size: 0.98rem !important; font-weight: 700 !important; }}
    h4 {{ font-size: 0.9rem !important; font-weight: 700 !important; }}

    .stApp .stCaption,
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] * {{
    color: {warna['secondary']} !important;
    }}

    /* Alert box (st.info, st.warning, st.error, st.success) sampai inner div */
    [data-testid="stAlert"],
    [data-testid="stAlert"] > div,
    [data-testid="stAlertContainer"],
    div[role="alert"] {{
    background-color: {warna['alert_bg']} !important;
    border-color: {warna['border']} !important;
    border-radius: 12px !important;
    }}
    [data-testid="stAlert"] *,
    [data-testid="stAlertContainer"] *,
    div[role="alert"] * {{
    color: {warna['text']} !important;
    }}

    /* Tombol utama */
    div.stButton > button,
    div.stFormSubmitButton > button,
    div.stDownloadButton > button {{
    background: {warna['btn_grad']} !important;
    color: #FFFFFF !important;
    border-radius: 10px !important;
    border: none !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    width: 100%;
    min-height: 42px;
    padding: 0.5rem 1rem;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
    transition: all 0.18s ease;
    }}

    div.stButton > button *,
    div.stFormSubmitButton > button *,
    div.stDownloadButton > button * {{
    color: #FFFFFF !important;
    }}

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover,
    div.stDownloadButton > button:hover {{
    background: {warna['btn_hover']} !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
    }}

    /* Navigasi pill geser otomatis untuk mobile */
    section.main [data-testid="stRadio"] > div[role="radiogroup"] {{
    display: flex;
    flex-wrap: nowrap;
    overflow-x: auto;
    gap: 6px;
    padding: 2px 2px 8px 2px;
    scrollbar-width: none;
    }}
    section.main [data-testid="stRadio"] > div[role="radiogroup"]::-webkit-scrollbar {{
    display: none;
    }}
    section.main [data-testid="stRadio"] label[data-baseweb="radio"] {{
    background-color: {warna['pill_bg']};
    border: 1px solid {warna['border']};
    border-radius: 999px;
    padding: 5px 11px !important;
    margin: 0 !important;
    white-space: nowrap;
    }}
    section.main [data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {{
    display: none !important;
    }}
    section.main [data-testid="stRadio"] label[data-baseweb="radio"] p {{
    font-size: 0.76rem !important;
    font-weight: 600 !important;
    color: {warna['secondary']} !important;
    margin: 0 !important;
    }}
    section.main [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {{
    background: {warna['btn_grad']};
    border-color: {warna['accent_strong']};
    }}
    section.main [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p {{
    color: #FFFFFF !important;
    }}

    /* Radio di dalam form (Status Kehadiran) */
    [data-testid="stForm"] [data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {{
    display: flex !important;
    }}
    [data-testid="stForm"] [data-testid="stRadio"] label[data-baseweb="radio"] {{
    background-color: {warna['input']} !important;
    border: 1px solid {warna['border']} !important;
    border-radius: 10px !important;
    padding: 6px 12px !important;
    }}
    [data-testid="stForm"] [data-testid="stRadio"] label[data-baseweb="radio"] p {{
    color: {warna['text']} !important;
    }}

    /* Kartu metrik desktop */
    [data-testid="stMetric"] {{
    background-color: {warna['card']} !important;
    border: 1px solid {warna['border']} !important;
    border-bottom: 3px solid {warna['accent']} !important;
    padding: 12px 14px !important;
    border-radius: 12px !important;
    }}
    [data-testid="stMetricLabel"] * {{
    color: {warna['secondary']} !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    }}
    [data-testid="stMetricValue"] * {{
    color: {warna['accent']} !important;
    font-size: 1.32rem !important;
    font-weight: 700 !important;
    }}

    /* Grid KPI 2x2 khusus mobile */
    .mobile-kpi-grid {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 10px;
    }}
    .kpi-box {{
    background-color: {warna['card']};
    border: 1px solid {warna['border']};
    border-bottom: 3px solid {warna['accent']};
    border-radius: 12px;
    padding: 9px 10px;
    text-align: center;
    }}
    .kpi-label {{
    font-size: 0.72rem;
    font-weight: 600;
    color: {warna['secondary']};
    margin-bottom: 2px;
    }}
    .kpi-val {{
    font-size: 1.12rem;
    font-weight: 700;
    color: {warna['accent']};
    }}

    /* Hero banner */
    .hero-banner {{
    background: {warna['hero']};
    border: 1px solid {warna['border']};
    padding: 15px 18px;
    border-radius: 16px;
    margin-bottom: 12px;
    }}
    .hero-pill {{
    display: inline-block;
    background-color: {warna['badge_bg']};
    color: {warna['badge_text']} !important;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 2px 9px;
    border-radius: 999px;
    margin-bottom: 5px;
    }}
    .hero-banner h1 {{
    margin: 0 0 3px 0 !important;
    font-size: 1.25rem !important;
    color: {warna['text']} !important;
    }}
    .hero-banner p {{
    margin: 0;
    font-size: 0.82rem !important;
    color: {warna['secondary']} !important;
    }}

    /* Slider jadwal horizontal */
    .section-header-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin: 8px 0 6px 0;
    padding-bottom: 3px;
    border-bottom: 2px solid {warna['border']};
    }}
    .section-header-title {{
    font-size: 0.92rem;
    font-weight: 700;
    color: {warna['text']} !important;
    }}
    .swipe-hint {{
    font-size: 0.72rem;
    font-weight: 600;
    color: {warna['accent']} !important;
    }}

    .schedule-slider {{
    display: flex;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    gap: 10px;
    padding: 2px 2px 8px 2px;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: thin;
    scrollbar-color: {warna['accent']} {warna['card']};
    }}
    .schedule-slide {{
    flex: 0 0 195px;
    scroll-snap-align: start;
    background-color: {warna['card']};
    border: 1px solid {warna['border']};
    border-top: 3px solid {warna['accent']};
    border-radius: 13px;
    padding: 12px 13px;
    }}
    .schedule-badge {{
    display: inline-block;
    background-color: {warna['badge_bg']};
    color: {warna['badge_text']} !important;
    font-size: 0.68rem;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    margin-bottom: 6px;
    }}
    .schedule-slide h4 {{
    margin: 0 0 4px 0 !important;
    font-size: 0.9rem !important;
    color: {warna['text']} !important;
    }}
    .schedule-slide p {{
    margin: 0;
    font-size: 0.78rem !important;
    color: {warna['secondary']} !important;
    line-height: 1.38;
    }}

    /* Kartu konten umum */
    .soft-card {{
    background-color: {warna['card']};
    border: 1px solid {warna['border']};
    border-left: 4px solid {warna['accent']};
    border-radius: 12px;
    padding: 11px 14px;
    margin-bottom: 8px;
    }}
    .soft-card h4 {{
    margin: 0 0 3px 0 !important;
    font-size: 0.9rem !important;
    color: {warna['text']} !important;
    }}
    .soft-card p {{
    margin: 0;
    font-size: 0.8rem !important;
    color: {warna['secondary']} !important;
    line-height: 1.4;
    }}

    /* Input, Selectbox (termasuk inner div) & Popover Dropdown */
    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input,
    [data-testid="stDateInput"] input {{
    background-color: {warna['input']} !important;
    color: {warna['input_text']} !important;
    border: 1px solid {warna['border']} !important;
    border-radius: 8px !important;
    }}
    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {{
    color: {warna['placeholder']} !important;
    opacity: 1 !important;
    }}
    [data-baseweb="base-input"],
    [data-baseweb="base-input"] > div,
    [data-baseweb="input"],
    [data-baseweb="input"] > div {{
    background-color: {warna['input']} !important;
    border-color: {warna['border']} !important;
    color: {warna['input_text']} !important;
    }}
    [data-baseweb="select"],
    [data-baseweb="select"] > div,
    [data-baseweb="select"] > div > div,
    [data-baseweb="select"] div[role="combobox"] {{
    background-color: {warna['input']} !important;
    border-color: {warna['border']} !important;
    color: {warna['input_text']} !important;
    }}
    [data-baseweb="select"] span,
    [data-baseweb="select"] div,
    [data-baseweb="select"] svg {{
    color: {warna['input_text']} !important;
    fill: {warna['input_text']} !important;
    }}
    [data-baseweb="popover"],
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"],
    [role="listbox"],
    [role="option"] {{
    background-color: {warna['card']} !important;
    color: {warna['text']} !important;
    }}
    [role="option"]:hover {{
    background-color: {warna['badge_bg']} !important;
    color: {warna['text']} !important;
    }}

    /* Expander header & container */
    [data-testid="stExpander"],
    [data-testid="stExpander"] details,
    [data-testid="stExpander"] details > summary,
    [data-testid="stExpander"] summary:hover {{
    background-color: {warna['card']} !important;
    border-color: {warna['border']} !important;
    color: {warna['text']} !important;
    border-radius: 14px !important;
    }}
    [data-testid="stForm"] {{
    background-color: {warna['card']} !important;
    border: 1px solid {warna['border']} !important;
    border-radius: 14px !important;
    }}

    .footer {{
    text-align: center;
    padding: 10px;
    font-size: 0.78rem;
    color: {warna['secondary']} !important;
    }}

    @media (max-width: 768px) {{
    .block-container {{
    padding: 0.55rem 0.85rem 1.5rem 0.85rem !important;
    }}
    .schedule-slide {{
    flex: 0 0 68%;
    }}
    [data-testid="stHorizontalBlock"] {{
    flex-direction: column !important;
    gap: 0.45rem !important;
    }}
    [data-testid="stColumn"] {{
    width: 100% !important;
    flex: 1 1 100% !important;
    }}
    }}
    </style>
    """
)

# =====================================================
# 5. FUNGSI BANTU
# =====================================================
def buat_dataframe(riwayat_list):
    if not riwayat_list:
        return pd.DataFrame()
    df = pd.DataFrame(riwayat_list)
    if "ID" in df.columns:
        df = df.drop(columns=["ID"])
    return df


def cari_mahasiswa(daftar_mhs, nama):
    for m in daftar_mhs:
        if m["Nama"] == nama:
            return m
    return None


def hitung_piket(riwayat_list, nama):
    return sum(
        1 for d in riwayat_list if d["Nama"] == nama and d["Kehadiran"] == "Hadir"
    )


def hitung_alpa(riwayat_list, nama):
    return sum(
        1 for d in riwayat_list if d["Nama"] == nama and d["Kehadiran"] == "Alpa"
    )


def status_disiplin(total):
    if total >= 4:
        return "TELADAN"
    elif total >= 2:
        return "BAIK"
    return "PERLU DITINGKATKAN"


def informasi_status(status):
    if status == "Hadir":
        return "-", "Mahasiswa hadir dan melaksanakan piket."
    elif status == "Izin":
        return "Piket pengganti atau susulan", "Mahasiswa izin dan perlu mengatur piket pengganti."
    elif status == "Sakit":
        return "Piket susulan setelah pulih", "Mahasiswa sakit dan dapat melaksanakan piket susulan."
    return "Tambahan 1 kali piket", "Mahasiswa tidak hadir tanpa keterangan."


# =====================================================
# 6. SIDEBAR & NAVIGASI MOBILE OTOMATIS
# =====================================================
with st.sidebar:
    st.markdown("## 🧹 PiketKu Kelas")
    st.caption("Sistem Manajemen Jadwal Piket")

    t1, t2 = st.columns(2)
    with t1:
        if st.button(
            "🌙",
            key="btn_tema_gelap",
            type="primary" if st.session_state.tema == "Gelap" else "secondary",
            use_container_width=True,
        ):
            if st.session_state.tema != "Gelap":
                st.session_state.tema = "Gelap"
                st.rerun()
    with t2:
        if st.button(
            "☀️",
            key="btn_tema_terang",
            type="primary" if st.session_state.tema == "Terang" else "secondary",
            use_container_width=True,
        ):
            if st.session_state.tema != "Terang":
                st.session_state.tema = "Terang"
                st.rerun()

    st.divider()

    menu = st.radio(
        "MENU UTAMA",
        DAFTAR_MENU,
        key="menu",
        on_change=lambda: pindah_halaman(st.session_state.menu),
    )

    st.divider()
    st.caption("PiketKu Kelas • Multi-Pengguna")
    st.caption("Prodi Teknologi Informasi")

if is_mobile:
    st.radio(
        "Menu Cepat",
        DAFTAR_MENU,
        key="menu_mobile_nav",
        horizontal=True,
        on_change=lambda: pindah_halaman(st.session_state.menu_mobile_nav),
        label_visibility="collapsed",
    )

semua_mahasiswa = ambil_semua_mahasiswa()
semua_riwayat = ambil_semua_riwayat()

# =====================================================
# 7. DASHBOARD
# =====================================================
if menu == "🏠 Dashboard":
    render_html(
        """
        <div class="hero-banner">
        <span class="hero-pill">⚡ Prodi Teknologi Informasi</span>
        <h1>🧹 PiketKu Kelas</h1>
        <p>Sistem pengelolaan jadwal, kehadiran, dan kedisiplinan piket kelas secara real-time.</p>
        </div>
        """
    )

    total_mahasiswa = len(semua_mahasiswa)
    total_catatan = len(semua_riwayat)
    total_hadir = sum(1 for x in semua_riwayat if x["Kehadiran"] == "Hadir")
    total_alpa = sum(1 for x in semua_riwayat if x["Kehadiran"] == "Alpa")

    if is_mobile:
        render_html(
            f"""
            <div class="mobile-kpi-grid">
            <div class="kpi-box"><div class="kpi-label">👨‍🎓 Mahasiswa</div><div class="kpi-val">{total_mahasiswa}</div></div>
            <div class="kpi-box"><div class="kpi-label">📄 Catatan</div><div class="kpi-val">{total_catatan}</div></div>
            <div class="kpi-box"><div class="kpi-label">✅ Hadir</div><div class="kpi-val">{total_hadir}</div></div>
            <div class="kpi-box"><div class="kpi-label">❌ Alpa</div><div class="kpi-val">{total_alpa}</div></div>
            </div>
            """
        )
    else:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("👨‍🎓 Mahasiswa", total_mahasiswa)
        col2.metric("📄 Total Catatan", total_catatan)
        col3.metric("✅ Hadir", total_hadir)
        col4.metric("❌ Alpa", total_alpa)

    render_html(
        """
        <div class="section-header-row">
        <span class="section-header-title">📅 Jadwal Piket Mingguan</span>
        <span class="swipe-hint">Geser ke samping →</span>
        </div>
        """
    )

    slides_jadwal = "".join(
        f'<div class="schedule-slide"><span class="schedule-badge">Kelompok {info["kelompok"]}</span><h4>{hari}</h4><p>{info["tugas"]}</p></div>'
        for hari, info in jadwal_piket.items()
    )
    render_html(f'<div class="schedule-slider">{slides_jadwal}</div>')
    st.caption("Catatan: Sabtu dan Minggu merupakan hari libur piket.")

    render_html(
        """
        <div class="section-header-row">
        <span class="section-header-title">📌 Aktivitas Terbaru</span>
        </div>
        """
    )

    if semua_riwayat:
        if is_mobile:
            for item in reversed(semua_riwayat[-5:]):
                render_html(
                    f"""
                    <div class="soft-card">
                    <h4>{item['Nama']} • {item['Kehadiran']}</h4>
                    <p>{item['Hari']} ({item['Tanggal']}) — Kelompok {item['Kelompok']}</p>
                    </div>
                    """
                )
        else:
            df = buat_dataframe(semua_riwayat)
            st.dataframe(df.tail(5).iloc[::-1], use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada aktivitas piket yang tercatat.")

# =====================================================
# 8. DATA MAHASISWA
# =====================================================
elif menu == "👨‍🎓 Data Mahasiswa":
    st.subheader("👨‍🎓 Data Mahasiswa")
    st.caption("Tambahkan dan kelola data mahasiswa beserta kelompok piketnya.")

    with st.expander("➕ Tambah Mahasiswa", expanded=True):
        with st.form("form_tambah_mahasiswa"):
            if is_mobile:
                nama = st.text_input("Nama Mahasiswa")
                nim = st.text_input("NIM")
                kelompok = st.selectbox("Kelompok Piket", ["A", "B", "C", "D", "E"])
            else:
                c1, c2, c3 = st.columns(3)
                with c1:
                    nama = st.text_input("Nama Mahasiswa")
                with c2:
                    nim = st.text_input("NIM")
                with c3:
                    kelompok = st.selectbox("Kelompok Piket", ["A", "B", "C", "D", "E"])

            simpan = st.form_submit_button("💾 Simpan Mahasiswa", use_container_width=True)

            if simpan:
                nama_b = nama.strip()
                nim_b = nim.strip()
                if not nama_b or not nim_b:
                    st.error("Nama dan NIM wajib diisi.")
                elif any(x["NIM"] == nim_b for x in semua_mahasiswa):
                    st.warning("NIM tersebut sudah terdaftar.")
                elif any(x["Nama"].lower() == nama_b.lower() for x in semua_mahasiswa):
                    st.warning("Nama mahasiswa tersebut sudah terdaftar.")
                else:
                    tambah_mahasiswa_db(nama_b, nim_b, kelompok)
                    st.success("Mahasiswa berhasil ditambahkan.")
                    st.rerun()

    st.subheader("📋 Daftar Mahasiswa")

    if semua_mahasiswa:
        if is_mobile:
            for m in semua_mahasiswa:
                render_html(
                    f"""
                    <div class="soft-card">
                    <h4>{m['Nama']}</h4>
                    <p>NIM: {m['NIM']} • Kelompok {m['Kelompok']}</p>
                    </div>
                    """
                )
        else:
            st.dataframe(pd.DataFrame(semua_mahasiswa), use_container_width=True, hide_index=True)

        daftar_nama = [x["Nama"] for x in semua_mahasiswa]
        st.markdown("### ✏️ Edit atau Hapus Mahasiswa")

        if not st.session_state.admin_login:
            st.info("🔒 Fitur edit dan hapus data mahasiswa hanya dapat diakses oleh Admin.")
            with st.form("form_login_admin_mhs"):
                pw_admin = st.text_input("Kata Sandi Admin", type="password")
                masuk_admin = st.form_submit_button("🔓 Masuk Admin", use_container_width=True)

                if masuk_admin:
                    if pw_admin == ADMIN_PASSWORD:
                        st.session_state.admin_login = True
                        st.rerun()
                    else:
                        st.error("Kata sandi admin salah.")
        else:
            col_adm1, col_adm2 = st.columns([3, 1])
            with col_adm1:
                st.success("🔓 Mode Admin aktif")
            with col_adm2:
                if st.button("🔒 Keluar Admin", key="btn_keluar_admin", use_container_width=True):
                    st.session_state.admin_login = False
                    st.rerun()

            nama_edit = st.selectbox("Pilih mahasiswa", daftar_nama, key="mahasiswa_edit")
            data_edit = cari_mahasiswa(semua_mahasiswa, nama_edit)

            with st.form("form_edit_mahasiswa"):
                nama_baru = st.text_input("Nama", value=data_edit["Nama"])
                nim_baru = st.text_input("NIM", value=data_edit["NIM"])
                kelompok_baru = st.selectbox(
                    "Kelompok",
                    ["A", "B", "C", "D", "E"],
                    index=["A", "B", "C", "D", "E"].index(data_edit["Kelompok"]),
                )
                update = st.form_submit_button("💾 Perbarui Data")

                if update:
                    nb = nama_baru.strip()
                    nimb = nim_baru.strip()
                    nim_duplikat = any(
                        x["NIM"] == nimb and x["Nama"] != nama_edit
                        for x in semua_mahasiswa
                    )
                    nama_duplikat = any(
                        x["Nama"].lower() == nb.lower() and x["Nama"] != nama_edit
                        for x in semua_mahasiswa
                    )
                    if not nb or not nimb:
                        st.error("Nama dan NIM tidak boleh kosong.")
                    elif nim_duplikat:
                        st.error("NIM sudah digunakan mahasiswa lain.")
                    elif nama_duplikat:
                        st.error("Nama sudah digunakan mahasiswa lain.")
                    else:
                        update_mahasiswa_db(nama_edit, nb, nimb, kelompok_baru)
                        st.success("Data berhasil diperbarui.")
                        st.rerun()

            if st.button("🗑️ Hapus Mahasiswa", use_container_width=True):
                hapus_mahasiswa_db(nama_edit)
                st.success("Data mahasiswa berhasil dihapus.")
                st.rerun()
    else:
        st.info("Belum ada mahasiswa. Silakan tambahkan data terlebih dahulu.")

# =====================================================
# 9. JADWAL PIKET
# =====================================================
elif menu == "📅 Jadwal Piket":
    st.subheader("📅 Jadwal Piket Mingguan")
    st.caption("Pembagian tugas piket berdasarkan kelompok.")

    for hari, info in jadwal_piket.items():
        anggota = [
            x["Nama"] for x in semua_mahasiswa if x["Kelompok"] == info["kelompok"]
        ]
        teks_anggota = ", ".join(anggota) if anggota else "Belum ada anggota pada kelompok ini."
        render_html(
            f"""
            <div class="soft-card">
            <h4>{hari} — Kelompok {info['kelompok']}</h4>
            <p style="margin-bottom: 4px;"><strong>Tugas:</strong> {info['tugas']}</p>
            <p><strong>Anggota:</strong> {teks_anggota}</p>
            </div>
            """
        )

    st.info("Sabtu dan Minggu tidak memiliki jadwal piket.")

# =====================================================
# 10. INPUT KEHADIRAN
# =====================================================
elif menu == "📝 Input Kehadiran":
    st.subheader("📝 Pencatatan Kehadiran Piket")

    if not semua_mahasiswa:
        st.warning("Tambahkan data mahasiswa terlebih dahulu.")
    else:
        with st.form("form_kehadiran"):
            daftar_nama = [x["Nama"] for x in semua_mahasiswa]
            nama_piket = st.selectbox("Nama Mahasiswa", daftar_nama)
            tanggal_piket = st.date_input("Tanggal Piket", value=date.today())
            hari_piket = hari_indonesia[tanggal_piket.weekday()]
            st.info(f"Hari yang dipilih: **{hari_piket}**")

            status = st.radio(
                "Status Kehadiran",
                ["Hadir", "Izin", "Sakit", "Alpa"],
                horizontal=True,
            )

            catatan = st.text_area(
                "Catatan Tambahan (opsional)",
                placeholder="Masukkan keterangan jika diperlukan...",
            )

            simpan_kehadiran = st.form_submit_button(
                "📌 Simpan Kehadiran", use_container_width=True
            )

            if simpan_kehadiran:
                mahasiswa = cari_mahasiswa(semua_mahasiswa, nama_piket)
                kelompok = mahasiswa["Kelompok"]
                tugas = (
                    jadwal_piket[hari_piket]["tugas"]
                    if hari_piket in jadwal_piket
                    else "Tidak ada jadwal piket"
                )

                duplikat = any(
                    x["Nama"] == nama_piket and x["Tanggal"] == str(tanggal_piket)
                    for x in semua_riwayat
                )

                if duplikat:
                    st.error("Kehadiran mahasiswa tersebut pada tanggal ini sudah tercatat.")
                elif hari_piket not in jadwal_piket:
                    st.error("Tanggal yang dipilih merupakan hari libur piket. Pilih hari Senin sampai Jumat.")
                elif kelompok != jadwal_piket[hari_piket]["kelompok"]:
                    st.error(
                        f"Mahasiswa berasal dari Kelompok {kelompok}. "
                        f"Jadwal hari {hari_piket} adalah Kelompok {jadwal_piket[hari_piket]['kelompok']}."
                    )
                else:
                    sanksi, keterangan = informasi_status(status)
                    tambah_riwayat_db(
                        {
                            "Tanggal": tanggal_piket,
                            "Nama": nama_piket,
                            "NIM": mahasiswa["NIM"],
                            "Hari": hari_piket,
                            "Kelompok": kelompok,
                            "Tugas": tugas,
                            "Kehadiran": status,
                            "Sanksi": sanksi,
                            "Catatan": catatan.strip(),
                            "Keterangan": keterangan,
                        }
                    )
                    st.session_state.hasil_input = {
                        "Nama": nama_piket,
                        "Hari": hari_piket,
                        "Status": status,
                        "Sanksi": sanksi,
                    }
                    st.rerun()

        if st.session_state.hasil_input:
            hasil = st.session_state.hasil_input
            st.subheader("📌 Hasil Pencatatan Terakhir")
            render_html(
                f"""
                <div class="soft-card">
                <h4>{hasil['Nama']} — {hasil['Status']}</h4>
                <p><strong>Hari:</strong> {hasil['Hari']} &nbsp;•&nbsp; <strong>Sanksi/Keterangan:</strong> {hasil['Sanksi']}</p>
                </div>
                """
            )

# =====================================================
# 11. STATISTIK
# =====================================================
elif menu == "📊 Statistik":
    st.subheader("📊 Statistik Piket Kelas")

    if not semua_riwayat:
        st.info("Belum ada data kehadiran untuk dianalisis.")
    else:
        df = buat_dataframe(semua_riwayat)

        if is_mobile:
            st.markdown("### Statistik Kehadiran")
            st.bar_chart(df["Kehadiran"].value_counts(), color=warna["accent"])
            st.markdown("### Statistik per Kelompok")
            st.bar_chart(df["Kelompok"].value_counts(), color=warna["accent_strong"])
        else:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### Statistik Kehadiran")
                st.bar_chart(df["Kehadiran"].value_counts(), color=warna["accent"])
            with col2:
                st.markdown("### Statistik per Kelompok")
                st.bar_chart(df["Kelompok"].value_counts(), color=warna["accent_strong"])

        st.markdown("### Ringkasan Kehadiran")
        ringkasan = pd.DataFrame(
            {
                "Status": ["Hadir", "Izin", "Sakit", "Alpa"],
                "Jumlah": [
                    int((df["Kehadiran"] == "Hadir").sum()),
                    int((df["Kehadiran"] == "Izin").sum()),
                    int((df["Kehadiran"] == "Sakit").sum()),
                    int((df["Kehadiran"] == "Alpa").sum()),
                ],
            }
        )
        st.dataframe(ringkasan, use_container_width=True, hide_index=True)
        st.metric("Total Pelaksanaan Piket", int((df["Kehadiran"] == "Hadir").sum()))

# =====================================================
# 12. PERINGKAT
# =====================================================
elif menu == "🏆 Peringkat":
    st.subheader("🏆 Peringkat Kedisiplinan Mahasiswa")

    if not semua_mahasiswa:
        st.info("Belum ada data mahasiswa.")
    else:
        data_peringkat = []
        for mahasiswa in semua_mahasiswa:
            nama = mahasiswa["Nama"]
            total_hadir = hitung_piket(semua_riwayat, nama)
            total_alpa = hitung_alpa(semua_riwayat, nama)
            data_peringkat.append(
                {
                    "Nama": nama,
                    "NIM": mahasiswa["NIM"],
                    "Kelompok": mahasiswa["Kelompok"],
                    "Total Hadir": total_hadir,
                    "Total Alpa": total_alpa,
                    "Kedisiplinan": status_disiplin(total_hadir),
                }
            )

        df_peringkat = (
            pd.DataFrame(data_peringkat)
            .sort_values(by=["Total Hadir", "Total Alpa"], ascending=[False, True])
            .reset_index(drop=True)
        )
        df_peringkat.insert(0, "Peringkat", range(1, len(df_peringkat) + 1))

        if is_mobile:
            for _, row in df_peringkat.iterrows():
                render_html(
                    f"""
                    <div class="soft-card">
                    <h4>#{row['Peringkat']} {row['Nama']} (Kelompok {row['Kelompok']})</h4>
                    <p>Hadir: {row['Total Hadir']}x • Alpa: {row['Total Alpa']}x • <strong>{row['Kedisiplinan']}</strong></p>
                    </div>
                    """
                )
        else:
            st.dataframe(df_peringkat, use_container_width=True, hide_index=True)

        st.caption(
            "TELADAN = minimal 4 kali hadir | BAIK = 2–3 kali hadir | "
            "PERLU DITINGKATKAN = kurang dari 2 kali hadir."
        )

# =====================================================
# 13. RIWAYAT PIKET
# =====================================================
elif menu == "📋 Riwayat Piket":
    st.subheader("📋 Riwayat Piket Mahasiswa")

    if not semua_riwayat:
        st.info("Belum ada riwayat piket.")
    else:
        df = buat_dataframe(semua_riwayat)

        if is_mobile:
            for item in semua_riwayat:
                render_html(
                    f"""
                    <div class="soft-card">
                    <h4>{item['Nama']} — {item['Kehadiran']}</h4>
                    <p>{item['Hari']} ({item['Tanggal']}) • Kelompok {item['Kelompok']}</p>
                    <p>Sanksi: {item['Sanksi']}</p>
                    </div>
                    """
                )
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)

        st.subheader("✏️ Edit atau Hapus Catatan")
        daftar_catatan = list(range(len(semua_riwayat)))
        pilihan_catatan = st.selectbox(
            "Pilih nomor catatan",
            daftar_catatan,
            format_func=lambda i: (
                f"{i + 1}. {semua_riwayat[i]['Nama']} - {semua_riwayat[i]['Tanggal']}"
            ),
        )
        data_catatan = semua_riwayat[pilihan_catatan]

        with st.form("form_edit_riwayat"):
            status_baru = st.selectbox(
                "Ubah Status Kehadiran",
                ["Hadir", "Izin", "Sakit", "Alpa"],
                index=["Hadir", "Izin", "Sakit", "Alpa"].index(
                    data_catatan["Kehadiran"]
                ),
            )
            catatan_baru = st.text_area("Ubah Catatan", value=data_catatan["Catatan"])
            update_riwayat = st.form_submit_button("💾 Simpan Perubahan")

            if update_riwayat:
                sanksi_baru, keterangan_baru = informasi_status(status_baru)
                update_riwayat_db(
                    data_catatan["ID"],
                    status_baru,
                    sanksi_baru,
                    keterangan_baru,
                    catatan_baru.strip(),
                )
                st.success("Riwayat berhasil diperbarui.")
                st.rerun()

        if st.button("🗑️ Hapus Catatan Ini", use_container_width=True):
            hapus_riwayat_db(data_catatan["ID"])
            st.success("Catatan berhasil dihapus.")
            st.rerun()

        st.subheader("📥 Unduh Laporan")
        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="⬇️ Download Laporan CSV",
            data=csv,
            file_name=f"laporan_piket_{date.today()}.csv",
            mime="text/csv",
            use_container_width=True,
        )

# =====================================================
# FOOTER
# =====================================================
render_html(
    """
    <div class="footer">
    <strong>🧹 PiketKu Kelas</strong> • Program Studi Teknologi Informasi
    </div>
    """
)
