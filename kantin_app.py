import pandas as pd
import streamlit as st


def format_rupiah(nilai: int) -> str:
    return f"Rp{nilai:,.0f}".replace(",", ".")


MENU_MAKANAN = {
    "Nasi Goreng": 15000,
    "Mie Goreng": 12000,
    "Ayam Geprek": 18000,
    "Nasi Ayam Teriyaki": 20000,
    "Bakso": 15000,
}
MENU_MINUMAN = {
    "Es Teh": 5000,
    "Es Jeruk": 7000,
    "Kopi Susu": 8000,
    "Lemon Tea": 8000,
    "Air Mineral": 4000,
}
MENU = {**MENU_MAKANAN, **MENU_MINUMAN}
BIAYA_BUNGKUS = 2000

st.set_page_config(page_title="Kasir Kantin Kampus", layout="centered")

st.title("Aplikasi Kasir Kantin Kampus")
st.caption("Aplikasi pencatatan pesanan dan perhitungan pendapatan kantin per shift kerja.")

if "pesanan" not in st.session_state:
    st.session_state.pesanan = []
if "nama_kasir" not in st.session_state:
    st.session_state.nama_kasir = ""
if "shift_kerja" not in st.session_state:
    st.session_state.shift_kerja = "Pagi"
if "pesan_sukses" not in st.session_state:
    st.session_state.pesan_sukses = None
if "pesan_error" not in st.session_state:
    st.session_state.pesan_error = None
if "pesan_reset" not in st.session_state:
    st.session_state.pesan_reset = False

with st.sidebar:
    st.subheader("Informasi Kasir")
    st.text_input("Nama Kasir Bertugas", key="nama_kasir")
    st.selectbox("Shift Kerja", ["Pagi", "Siang"], key="shift_kerja")
    if st.button("Reset Transaksi"):
        st.session_state.pesanan = []
        st.session_state.pesan_reset = True
        st.session_state.pesan_sukses = None
        st.session_state.pesan_error = None
        st.rerun()

st.subheader("Formulir Pemesanan")
with st.form("form_pemesanan", clear_on_submit=True):
    nama_pemesan = st.text_input("Nama Pemesan")
    menu_dipilih = st.multiselect(
        "Pilih Menu Makanan/Minuman",
        options=list(MENU.keys()),
        format_func=lambda item: f"{item} ({format_rupiah(MENU[item])})",
    )
    tambah_bungkus = st.checkbox("Tambah bungkus (take-away) - Rp2.000")
    submitted = st.form_submit_button("Tambah Pesanan")

if submitted:
    if not nama_pemesan.strip():
        st.error("Nama pemesan tidak boleh kosong.")
    elif not menu_dipilih:
        st.error("Pilih minimal satu menu.")
    else:
        rincian_menu = []
        subtotal = 0
        for menu_nama in menu_dipilih:
            harga_satuan = MENU[menu_nama]
            subtotal += harga_satuan
            rincian_menu.append(f"{menu_nama} ({format_rupiah(harga_satuan)})")

        biaya_bungkus = BIAYA_BUNGKUS if tambah_bungkus else 0
        total_harga = subtotal + biaya_bungkus
        st.session_state.pesanan.append(
            {
                "Nama Pemesan": nama_pemesan.strip(),
                "Menu Dipesan": ", ".join(rincian_menu),
                "Subtotal": subtotal,
                "Bungkus": "Ya" if tambah_bungkus else "Tidak",
                "Biaya Bungkus": biaya_bungkus,
                "Total Harga": total_harga,
                "Kasir": st.session_state.get("nama_kasir", "").strip(),
                "Shift": st.session_state.get("shift_kerja", "Pagi"),
            }
        )
        st.success(
            f"Pesanan atas nama {nama_pemesan.strip()} berhasil ditambahkan. "
            f"Total: {format_rupiah(total_harga)}"
        )

if st.session_state.get("pesan_reset"):
    st.success("Seluruh transaksi berhasil direset.")
    st.session_state.pesan_reset = False

st.subheader("Rekap Pesanan")
if st.session_state.pesanan:
    df_pesanan = pd.DataFrame(st.session_state.pesanan)
    df_tampil = df_pesanan.copy()
    df_tampil["Subtotal"] = df_tampil["Subtotal"].apply(format_rupiah)
    df_tampil["Biaya Bungkus"] = df_tampil["Biaya Bungkus"].apply(format_rupiah)
    df_tampil["Total Harga"] = df_tampil["Total Harga"].apply(format_rupiah)
    st.dataframe(df_tampil, use_container_width=True)
else:
    st.warning("Belum ada transaksi yang tercatat.")

st.subheader("Total Pendapatan")
shift_aktif = st.session_state.get("shift_kerja", "Pagi")
total_shift = sum(
    pesanan["Total Harga"]
    for pesanan in st.session_state.pesanan
    if pesanan["Shift"] == shift_aktif
)

if total_shift > 0:
    st.success(
        f"Total pendapatan kantin pada shift {shift_aktif}: {format_rupiah(total_shift)}"
    )
else:
    st.warning(
        f"Belum ada pendapatan pada shift {shift_aktif}. "
        f"Total: {format_rupiah(total_shift)}"
    )
