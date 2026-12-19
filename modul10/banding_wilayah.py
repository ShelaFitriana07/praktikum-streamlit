from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Perbandingan Penjualan Antarwilayah", layout="wide")


@st.cache_data
def muat_data():
    sumber = Path(__file__).resolve().parent.parent / "data" / "penjualan.csv"
    if not sumber.exists():
        return None
    return pd.read_csv(sumber)


def olah_data(df):
    if "wilayah" not in df.columns:
        return None, "Data tidak memiliki kolom wilayah."
    if "tanggal" not in df.columns:
        return None, "Data tidak memiliki kolom tanggal yang diperlukan untuk grafik bulanan."

    df = df.copy()
    if "omzet" in df.columns:
        df["omzet"] = pd.to_numeric(df["omzet"], errors="coerce")
    elif {"jumlah", "harga_satuan"}.issubset(df.columns):
        jumlah = pd.to_numeric(df["jumlah"], errors="coerce")
        harga = pd.to_numeric(df["harga_satuan"], errors="coerce")
        df["omzet"] = jumlah * harga
    else:
        return None, "Data omzet tidak tersedia dan tidak dapat dihitung dari jumlah serta harga_satuan."

    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
    df["wilayah"] = df["wilayah"].astype("string").str.strip().replace("", pd.NA)
    jumlah_awal = len(df)
    df = df.dropna(subset=["wilayah", "tanggal", "omzet"])
    if df.empty:
        return None, "Tidak ada data wilayah, tanggal, dan omzet yang valid."

    df["bulan"] = df["tanggal"].dt.to_period("M").dt.to_timestamp()
    return df, f"{jumlah_awal - len(df)} baris tidak valid diabaikan."


def format_rupiah(nilai):
    return "Rp " + f"{nilai:,.0f}".replace(",", ".")


st.title("Perbandingan Penjualan Antarwilayah")

data_path = Path(__file__).resolve().parent.parent / "data" / "penjualan.csv"
if not data_path.exists():
    st.error("Berkas data/penjualan.csv tidak ditemukan.")
    st.stop()

data, pesan = olah_data(muat_data())
if data is None:
    st.warning(pesan)
    st.stop()
if pesan != "0 baris tidak valid diabaikan.":
    st.warning(pesan)

daftar_wilayah = sorted(data["wilayah"].unique().tolist())
if len(daftar_wilayah) < 2:
    st.warning("Data harus memiliki setidaknya dua wilayah untuk dibandingkan.")
    st.stop()

kiri, kanan = st.columns(2)
with kiri:
    wilayah_pertama = st.selectbox("Pilih wilayah pertama", daftar_wilayah)
with kanan:
    pilihan_kedua = [wilayah for wilayah in daftar_wilayah if wilayah != wilayah_pertama]
    wilayah_kedua = st.selectbox("Pilih wilayah kedua", pilihan_kedua)

omzet_pertama = data.loc[data["wilayah"] == wilayah_pertama, "omzet"].sum()
omzet_kedua = data.loc[data["wilayah"] == wilayah_kedua, "omzet"].sum()
selisih = abs(omzet_pertama - omzet_kedua)

k1, k2, k3 = st.columns(3)
k1.metric(f"Total omzet {wilayah_pertama}", format_rupiah(omzet_pertama))
k2.metric(f"Total omzet {wilayah_kedua}", format_rupiah(omzet_kedua))

if omzet_pertama > omzet_kedua:
    keterangan = f"{wilayah_pertama} lebih tinggi"
elif omzet_kedua > omzet_pertama:
    keterangan = f"{wilayah_kedua} lebih tinggi"
else:
    keterangan = "Omzet kedua wilayah sama"
k3.metric("Selisih omzet", format_rupiah(selisih), delta=keterangan, delta_color="off")

st.subheader("Omzet Bulanan")
wilayah_dibandingkan = [wilayah_pertama, wilayah_kedua]
bulanan = (
    data[data["wilayah"].isin(wilayah_dibandingkan)]
    .groupby(["bulan", "wilayah"])["omzet"]
    .sum()
    .unstack("wilayah", fill_value=0)
)
periode = pd.date_range(data["bulan"].min(), data["bulan"].max(), freq="MS")
grafik = bulanan.reindex(index=periode, columns=wilayah_dibandingkan, fill_value=0)
grafik.index.name = "Bulan"
st.line_chart(grafik)
