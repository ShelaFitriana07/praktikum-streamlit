from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Pencarian Data Lanjutan", layout="wide")

KOLOM_PENCARIAN = ["produk", "kategori", "wilayah"]


@st.cache_data
def muat_data():
    sumber = Path(__file__).resolve().parent.parent / "data" / "penjualan.csv"
    return pd.read_csv(sumber)


st.title("Pencarian Data Lanjutan")

data_path = Path(__file__).resolve().parent.parent / "data" / "penjualan.csv"
if not data_path.exists():
    st.error("Berkas data/penjualan.csv tidak ditemukan.")
    st.stop()

df = muat_data()
kolom_wajib = KOLOM_PENCARIAN + ["harga_satuan", "jumlah"]
kolom_hilang = [kolom for kolom in kolom_wajib if kolom not in df.columns]
if kolom_hilang:
    st.error("Kolom yang diperlukan tidak tersedia: " + ", ".join(kolom_hilang))
    st.stop()

df["harga_satuan"] = pd.to_numeric(df["harga_satuan"], errors="coerce")
df["jumlah"] = pd.to_numeric(df["jumlah"], errors="coerce")
baris_valid = df[["harga_satuan", "jumlah"]].notna().all(axis=1)
if not baris_valid.any():
    st.error("Data harga atau jumlah tidak memiliki nilai numerik yang valid.")
    st.stop()
if not baris_valid.all():
    st.warning(f"{int((~baris_valid).sum())} baris dengan harga atau jumlah tidak valid diabaikan.")
df = df.loc[baris_valid].copy()
df["total"] = df["jumlah"] * df["harga_satuan"]

harga_min = int(df["harga_satuan"].min())
harga_maks = int(df["harga_satuan"].max())
kata_input = st.text_input(
    "Kata kunci",
    placeholder="mis. buku, pensil, penghapus",
)
rentang_harga = st.slider(
    "Rentang harga satuan (Rp)",
    min_value=harga_min,
    max_value=harga_maks,
    value=(harga_min, harga_maks),
    step=max(1, (harga_maks - harga_min) // 100),
)

kata_kunci = [kata.strip() for kata in kata_input.split(",") if kata.strip()]
if kata_kunci:
    cocok_kata = pd.Series(False, index=df.index)
    kolom_teks = df[KOLOM_PENCARIAN].astype("string")
    for kata in kata_kunci:
        cocok_kata |= kolom_teks.apply(
            lambda kolom: kolom.str.contains(
                kata,
                case=False,
                na=False,
                regex=False,
            )
        ).any(axis=1)
else:
    cocok_kata = pd.Series(True, index=df.index)

hasil = df[
    cocok_kata & df["harga_satuan"].between(rentang_harga[0], rentang_harga[1])
]

st.metric("Jumlah hasil pencarian", len(hasil))
if hasil.empty:
    st.warning("Hasil pencarian tidak ditemukan. Coba kata kunci atau rentang harga lain.")
else:
    st.dataframe(hasil, hide_index=True)

st.download_button(
    "Unduh hasil pencarian (CSV)",
    data=hasil.to_csv(index=False).encode("utf-8"),
    file_name="hasil_pencarian.csv",
    mime="text/csv",
)
