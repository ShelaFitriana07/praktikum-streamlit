# app.py - Praktikum 7 Pemrograman Web
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Praktikum 7 - Shela Fitriana", layout="centered")


def profil_lengkap():
    profil = st.session_state.get("profil_mahasiswa")
    return (
        isinstance(profil, dict)
        and all(
            isinstance(profil.get(kunci), str) and profil[kunci].strip()
            for kunci in ("nama", "nim", "prodi")
        )
    )


def tampilkan_beranda():
    if not profil_lengkap():
        st.switch_page(profil_page)

    st.title("Aplikasi Streamlit Pertama")
    st.caption("Mata Kuliah Pemrograman Web - Praktikum 7")
    st.write("Aplikasi ini ditulis sepenuhnya dengan Python, tanpa HTML maupun JavaScript.")

    st.sidebar.header("Pengaturan")
    semester = st.sidebar.slider("Semester", min_value=1, max_value=8, value=3)

    profil = st.session_state["profil_mahasiswa"]
    st.header(f"Halo, {profil['nama']}!")
    st.write(
        f"Anda terdaftar dengan NIM **{profil['nim']}** pada program studi "
        f"**{profil['prodi']}** semester **{semester}**."
    )
    nama = profil["nama"]
    nim = profil["nim"]
    prodi = profil["prodi"]

    kolom_nama, kolom_nim, kolom_prodi = st.columns(3)
    kolom_nama.metric("Nama", nama)
    kolom_nim.metric("NIM", nim)
    kolom_prodi.metric("Program Studi", prodi)

    if "klik" not in st.session_state:
        st.session_state.klik = 0
    if st.button("Tekan saya"):
        st.session_state.klik += 1
    st.write("Jumlah klik:", st.session_state.klik)

    st.subheader("Data Contoh")
    data = pd.DataFrame({
        "Pertemuan": [1, 2, 3, 4, 5],
        "Nilai": [70, 75, 72, 80, 85],
    })
    st.dataframe(data)
    st.line_chart(data, x="Pertemuan", y="Nilai")


profil_page = st.Page(
    "profil.py",
    title="Profil",
    default=not profil_lengkap(),
)
beranda_page = st.Page(
    tampilkan_beranda,
    title="Beranda",
    default=profil_lengkap(),
    visibility="visible" if profil_lengkap() else "hidden",
)
kalkulator_page = st.Page(
    "kalkulator.py",
    title="Kalkulator",
    visibility="visible" if profil_lengkap() else "hidden",
)
st.session_state["halaman_beranda"] = beranda_page

halaman = st.navigation([profil_page, beranda_page, kalkulator_page])
halaman.run()
