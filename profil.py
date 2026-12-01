import streamlit as st

program_studi = ["Informatika", "Sistem Informasi", "Sains Data"]
profil_tersimpan = st.session_state.get("profil_mahasiswa", {})

st.title("Profil Mahasiswa")

nama = st.text_input("Nama", value=profil_tersimpan.get("nama", ""))
nim = st.text_input("NIM", value=profil_tersimpan.get("nim", ""))
prodi = st.selectbox(
    "Program Studi",
    program_studi,
    index=(
        program_studi.index(profil_tersimpan["prodi"])
        if profil_tersimpan.get("prodi") in program_studi
        else 0
    ),
)

if st.button("Simpan Profil"):
    if not nama.strip() or not nim.strip():
        st.error("Nama dan NIM wajib diisi.")
        st.stop()
    if not nim.isdigit():
        st.error("NIM hanya boleh berisi angka.")
        st.stop()

    st.session_state["profil_mahasiswa"] = {
        "nama": nama.strip(),
        "nim": nim.strip(),
        "prodi": prodi,
    }
    st.switch_page(st.session_state["halaman_beranda"])