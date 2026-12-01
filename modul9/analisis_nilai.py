from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Analisis Nilai Mahasiswa", layout="wide")


@st.cache_data
def muat_data():
    sumber = Path(__file__).with_name("nilai.csv")
    df = pd.read_csv(sumber)
    df["nilai_akhir"] = df["nilai_uts"] * 0.4 + df["nilai_uas"] * 0.6
    return df


df = muat_data()
st.title("Analisis Nilai Mahasiswa")

semua_prodi = sorted(df["prodi"].unique())
prodi_dipilih = st.multiselect("Pilih program studi", semua_prodi)

if not prodi_dipilih:
    st.info("Pilih minimal satu program studi untuk menampilkan analisis nilai.")
    st.stop()

hasil = df[df["prodi"].isin(prodi_dipilih)]
if hasil.empty:
    st.warning("Tidak ada data mahasiswa untuk program studi yang dipilih.")
    st.stop()

st.caption(f"Menampilkan analisis untuk {len(hasil)} mahasiswa.")

k1, k2, k3 = st.columns(3)
k1.metric("Rata-rata nilai akhir", f"{hasil['nilai_akhir'].mean():.2f}")
k2.metric("Nilai akhir tertinggi", f"{hasil['nilai_akhir'].max():.2f}")
persentase_lulus = hasil["nilai_akhir"].ge(60).mean() * 100
k3.metric("Nilai akhir minimal 60", f"{persentase_lulus:.1f}%")

kiri, kanan = st.columns(2)
with kiri:
    st.subheader("Rata-rata Nilai Akhir per Program Studi")
    rata_per_prodi = (
        hasil.groupby("prodi", as_index=False)["nilai_akhir"].mean()
    )
    st.bar_chart(rata_per_prodi, x="prodi", y="nilai_akhir")

with kanan:
    st.subheader("Distribusi Nilai Akhir")
    cacah, tepi = np.histogram(hasil["nilai_akhir"], bins=10)
    rentang = [
        f"{tepi[i]:.0f}–{tepi[i + 1]:.0f}" for i in range(len(cacah))
    ]
    histogram = pd.DataFrame(
        {"Rentang nilai akhir": rentang, "Jumlah mahasiswa": cacah}
    )
    st.bar_chart(histogram, x="Rentang nilai akhir", y="Jumlah mahasiswa")

with st.expander("Lihat data mahasiswa terfilter"):
    st.dataframe(hasil, hide_index=True)
