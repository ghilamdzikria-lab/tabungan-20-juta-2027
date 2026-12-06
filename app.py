import sqlite3
from pathlib import Path
from datetime import date, datetime
import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "tabungan.db"

TARGET = 20_000_000
MONTHLY_INSTALLMENT = 700_000
DEFAULT_DAILY_EXPENSE = 50_000
START_DATE = date(2027, 1, 1)
END_DATE = date(2027, 12, 31)

st.set_page_config(
    page_title="Tabungan 20 Juta | 2027",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Tema tampilan: toggle ini mengubah palet CSS aplikasi tanpa mengubah data atau perhitungan.
with st.sidebar:
    dark_mode = st.toggle("Mode gelap", value=False, help="Ubah tampilan aplikasi menjadi gelap atau terang.")

if dark_mode:
    palette = {
        "page": "#101715", "surface": "#18221F", "surface2": "#202D28",
        "ink": "#F1F6F3", "muted": "#A4B5AD", "line": "#2B3B34",
        "green": "#42C99A", "green_dark": "#26A77A", "green_soft": "#203B31",
        "input": "#202D28", "shadow": "rgba(0,0,0,.18)"
    }
else:
    palette = {
        "page": "#F5F8F6", "surface": "#FFFFFF", "surface2": "#F0F5F2",
        "ink": "#172B24", "muted": "#718078", "line": "#E3EBE6",
        "green": "#168A68", "green_dark": "#0D6B50", "green_soft": "#E8F5EF",
        "input": "#FFFFFF", "shadow": "rgba(23,43,36,.04)"
    }

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root {{
  --page:{palette['page']}; --surface:{palette['surface']}; --surface2:{palette['surface2']};
  --ink:{palette['ink']}; --muted:{palette['muted']}; --line:{palette['line']};
  --green:{palette['green']}; --green-dark:{palette['green_dark']};
  --green-soft:{palette['green_soft']}; --input:{palette['input']}; --shadow:{palette['shadow']};
}}
html, body, [class*="css"] {{ font-family:'DM Sans',sans-serif; }}
.stApp {{ background:var(--page); color:var(--ink); }}
[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ max-width:1180px; padding-top:1.7rem; padding-bottom:3rem; }}
h1,h2,h3,[data-testid="stMetricLabel"] {{ font-family:'Manrope',sans-serif !important; color:var(--ink) !important; }}
h1 {{ font-size:clamp(1.8rem,3vw,2.35rem) !important; font-weight:800 !important; letter-spacing:-.045em !important; }}
h2 {{ font-weight:750 !important; letter-spacing:-.025em; }}
h3 {{ font-weight:700 !important; }}
p, label, .stCaption, [data-testid="stMarkdownContainer"] {{ color:var(--ink); }}
[data-testid="stSidebar"] {{ background:var(--surface); border-right:1px solid var(--line); }}
[data-testid="stSidebar"] > div:first-child {{ padding-top:1.2rem; }}
[data-testid="stTabs"] [role="tablist"] {{ gap:6px; border-bottom:1px solid var(--line); }}
[data-testid="stTabs"] button[role="tab"] {{ border-radius:10px 10px 0 0; padding:.65rem .85rem; font-weight:600; }}
[data-testid="stTabs"] button[aria-selected="true"] {{ color:var(--green) !important; border-bottom:3px solid var(--green); }}
[data-testid="stMetric"] {{ background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:16px 18px; box-shadow:0 4px 14px var(--shadow); }}
[data-testid="stMetricLabel"] {{ color:var(--muted) !important; font-size:.82rem !important; font-weight:600 !important; }}
[data-testid="stMetricValue"] {{ color:var(--ink) !important; font-family:'Manrope',sans-serif !important; font-weight:800 !important; letter-spacing:-.035em; font-size:clamp(1.05rem,2vw,1.65rem) !important; overflow-wrap:anywhere; }}
[data-testid="stProgress"] > div {{ background:var(--surface2); border-radius:99px; }}
[data-testid="stProgress"] > div > div {{ background:var(--green) !important; border-radius:99px; }}
.stButton > button,.stFormSubmitButton > button,.stDownloadButton > button {{ border-radius:11px; min-height:2.7rem; font-weight:700; border:1px solid var(--line); transition:all .15s ease; }}
.stButton > button[kind="primary"],.stFormSubmitButton > button[kind="primary"] {{ background:var(--green); color:#fff; border:1px solid var(--green); }}
.stButton > button[kind="primary"]:hover,.stFormSubmitButton > button[kind="primary"]:hover {{ background:var(--green-dark); border-color:var(--green-dark); }}
.stTextInput input,.stNumberInput input,.stDateInput input,.stSelectbox div[data-baseweb="select"] {{ border-radius:10px !important; background:var(--input) !important; }}
[data-testid="stDataFrame"],[data-testid="stTable"] {{ border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
[data-testid="stAlert"] {{ border-radius:12px; }}
hr {{ border-color:var(--line) !important; }}
.small-note {{ color:var(--muted); font-size:.82rem; letter-spacing:.08em; font-weight:700; }}
@media(max-width:768px) {{
 .block-container {{ padding:1rem .8rem 2rem; }}
 h1 {{ font-size:1.65rem !important; }}
 [data-testid="stMetric"] {{ padding:12px; }}
 [data-testid="stMetricValue"] {{ font-size:1.05rem !important; }}
 [data-testid="stTabs"] button[role="tab"] {{ padding:.6rem .4rem; font-size:.78rem; }}
}}
</style>
""", unsafe_allow_html=True)

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS daily_records (
            record_date TEXT PRIMARY KEY,
            income INTEGER NOT NULL,
            expense INTEGER NOT NULL,
            saving INTEGER NOT NULL,
            note TEXT DEFAULT ''
        )
    """)
    conn.commit()
    return conn

def load_data():
    with connect() as conn:
        df = pd.read_sql_query(
            "SELECT record_date, income, expense, saving, note FROM daily_records ORDER BY record_date",
            conn
        )
    if not df.empty:
        df["record_date"] = pd.to_datetime(df["record_date"]).dt.date
    return df

def rupiah(value):
    return "Rp" + f"{int(value):,}".replace(",", ".")

def save_record(record_date, income, expense, saving, note):
    with connect() as conn:
        conn.execute("""
            INSERT INTO daily_records(record_date, income, expense, saving, note)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(record_date) DO UPDATE SET
                income=excluded.income,
                expense=excluded.expense,
                saving=excluded.saving,
                note=excluded.note
        """, (record_date.isoformat(), income, expense, saving, note))
        conn.commit()

def delete_record(record_date):
    with connect() as conn:
        conn.execute("DELETE FROM daily_records WHERE record_date=?", (record_date.isoformat(),))
        conn.commit()

def installment_count(month):
    # Cicilan 24 bulan mulai Januari 2027
    return month.year == 2027

st.markdown('<div class="small-note">PERENCANAAN KEUANGAN PRIBADI · 2027</div>', unsafe_allow_html=True)
st.title("Tabungan 20 Juta")
st.caption("Catat pemasukan dan tabungan harian. Data disimpan pada penyimpanan aplikasi.")

df = load_data()
total_income = int(df["income"].sum()) if not df.empty else 0
total_expense = int(df["expense"].sum()) if not df.empty else 0
total_saved = int(df["saving"].sum()) if not df.empty else 0
months_with_records = df["record_date"].apply(lambda d: (d.year, d.month)).nunique() if not df.empty else 0
installment_total = months_with_records * MONTHLY_INSTALLMENT
remaining_cash = total_income - total_expense - total_saved - installment_total
progress = min(total_saved / TARGET, 1.0)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tabungan terkumpul", rupiah(total_saved))
c2.metric("Target akhir tahun", rupiah(TARGET))
c3.metric("Total penghasilan", rupiah(total_income))
c4.metric("Sisa estimasi", rupiah(remaining_cash))
st.progress(progress, text=f"{progress*100:.1f}% dari target Rp20.000.000")
st.caption("Estimasi sisa menghitung cicilan Rp700.000 untuk setiap bulan yang sudah memiliki catatan. Pastikan cicilan bulan tersebut benar-benar dibayar.")

tab1, tab2, tab3, tab4 = st.tabs(["Catat harian", "Ringkasan", "Target bulanan", "Riwayat & ekspor"])

with tab1:
    st.subheader("Catat pemasukan hari ini")
    st.write("Masukkan nominal sesuai transaksi. Catatan pada tanggal yang sama akan diperbarui saat disimpan kembali.")
    with st.form("daily_form"):
        d = st.date_input("Tanggal", value=date.today(), min_value=date(2020,1,1), max_value=date(2035,12,31))
        income = st.number_input("Penghasilan hari ini (Rp)", min_value=0, value=150000, step=10000)
        expense = st.number_input("Pengeluaran hari ini (Rp)", min_value=0, value=DEFAULT_DAILY_EXPENSE, step=5000)
        suggested = 90000 if income >= 200000 else 65000 if income >= 150000 else max(0, income-expense)
        saving = st.number_input("Uang yang benar-benar ditabung (Rp)", min_value=0, value=int(suggested), step=5000)
        note = st.text_input("Catatan (opsional)", placeholder="Contoh: penghasilan Rp200 ribu")
        submitted = st.form_submit_button("Simpan catatan", type="primary", use_container_width=True)
        if submitted:
            if saving + expense > income:
                st.error("Tabungan + pengeluaran melebihi penghasilan. Periksa kembali nominalnya.")
            else:
                save_record(d, int(income), int(expense), int(saving), note)
                st.success(f"Catatan tanggal {d.strftime('%d-%m-%Y')} berhasil disimpan.")
                st.rerun()

    st.markdown("**Panduan nominal tabungan harian**")
    st.write("- Penghasilan Rp150.000 → contoh tabungan Rp65.000")
    st.write("- Penghasilan Rp200.000 → contoh tabungan Rp90.000")
    st.caption("Nominal ini saran awal dan bisa disesuaikan. Sisihkan cicilan HP serta kebutuhan lain agar arus kas tetap aman.")

with tab2:
    st.subheader("Ringkasan keuangan")
    if df.empty:
        st.info("Belum ada data. Mulai dengan mencatat penghasilan harian pada tab Catat harian.")
    else:
        left, right = st.columns(2)
        with left:
            st.metric("Pengeluaran harian tercatat", rupiah(total_expense))
            st.metric("Estimasi alokasi cicilan", rupiah(installment_total))
        with right:
            st.metric("Sisa menuju target", rupiah(max(0, TARGET-total_saved)))
            st.metric("Hari tercatat", f"{len(df)} hari")
        chart = df.groupby(df["record_date"].apply(lambda x: x.strftime("%Y-%m")))[["income","expense","saving"]].sum()
        st.markdown("**Pemasukan, pengeluaran, dan tabungan per bulan**")
        st.bar_chart(chart)
        st.markdown("**Perkembangan akumulasi tabungan**")
        daily = df.sort_values("record_date").copy()
        daily["akumulasi_tabungan"] = daily["saving"].cumsum()
        st.line_chart(daily.set_index("record_date")["akumulasi_tabungan"])

with tab3:
    st.subheader("Target tabungan bulanan")
    monthly_target = TARGET / 12
    st.write(f"Untuk mencapai Rp20 juta dalam 12 bulan, rata-rata perlu menabung sekitar **{rupiah(round(monthly_target))} per bulan**.")
    rows = []
    for m in range(1,13):
        month_df = df[df["record_date"].apply(lambda x: x.year == 2027 and x.month == m)] if not df.empty else pd.DataFrame()
        saved = int(month_df["saving"].sum()) if not month_df.empty else 0
        rows.append({
            "Bulan": datetime(2027,m,1).strftime("%B"),
            "Tabungan": saved,
            "Target bulanan": round(monthly_target),
            "Selisih": saved-round(monthly_target),
            "Jumlah hari tercatat": len(month_df)
        })
    monthly = pd.DataFrame(rows)
    st.dataframe(monthly.style.format({
        "Tabungan": lambda x: rupiah(x),
        "Target bulanan": lambda x: rupiah(x),
        "Selisih": lambda x: rupiah(x)
    }), use_container_width=True, hide_index=True)
    st.caption("Tabel ini memakai data yang benar-benar kamu masukkan, bukan angka perkiraan.")

with tab4:
    st.subheader("Riwayat transaksi")
    if df.empty:
        st.info("Belum ada catatan transaksi.")
    else:
        show = df.copy()
        show["record_date"] = show["record_date"].astype(str)
        show.columns = ["Tanggal", "Penghasilan", "Pengeluaran", "Tabungan", "Catatan"]
        st.dataframe(show, use_container_width=True, hide_index=True)
        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Unduh laporan CSV", data=csv, file_name="laporan_tabungan_2027.csv", mime="text/csv")
        st.divider()
        st.markdown("**Hapus catatan tanggal tertentu**")
        selected = st.date_input("Pilih tanggal yang ingin dihapus", value=df.iloc[-1]["record_date"], key="delete_date")
        if st.button("Hapus catatan tanggal ini", type="secondary"):
            delete_record(selected)
            st.success("Catatan dihapus jika tanggal tersebut tersedia.")
            st.rerun()

with st.sidebar:
    st.markdown("### Rencana tabungan")
    st.metric("Target", rupiah(TARGET))
    st.write("Pengeluaran harian acuan")
    st.write(f"**{rupiah(DEFAULT_DAILY_EXPENSE)}**")
    st.write("Cicilan HP per bulan")
    st.write(f"**{rupiah(MONTHLY_INSTALLMENT)}**")
    st.write("Masa cicilan")
    st.write("**24 bulan mulai Januari 2027**")
    st.divider()
    st.caption("Catat transaksi secara rutin dan unduh laporan CSV sebagai cadangan.")
