import streamlit as st

st.title("Kalkulator")

def hitung():
    angka_pertama = st.session_state["angka_pertama"]
    angka_kedua = st.session_state["angka_kedua"]
    operasi = st.session_state["operasi_kalkulator"]
    st.session_state["hasil_kalkulator"] = None
    st.session_state["error_kalkulator"] = None

    if angka_pertama is None or angka_kedua is None:
        st.session_state["error_kalkulator"] = "Masukkan kedua angka sebelum menghitung."
        return
    if operasi == "Pembagian (:)":
        if angka_kedua == 0:
            st.session_state["error_kalkulator"] = (
                "Angka kedua tidak boleh 0 untuk pembagian."
            )
            return
        hasil = angka_pertama / angka_kedua
    elif operasi == "Penjumlahan (+)":
        hasil = angka_pertama + angka_kedua
    elif operasi == "Pengurangan (-)":
        hasil = angka_pertama - angka_kedua
    elif operasi == "Perkalian (x)":
        hasil = angka_pertama * angka_kedua
    else:
        hasil = angka_pertama**angka_kedua

    st.session_state["hasil_kalkulator"] = hasil
    st.session_state["angka_pertama"] = None
    st.session_state["angka_kedua"] = None


st.number_input("Angka pertama", value=None, key="angka_pertama")
st.number_input("Angka kedua", value=None, key="angka_kedua")
st.selectbox(
    "Pilih operasi",
    ["Penjumlahan (+)", "Pengurangan (-)", "Perkalian (x)", "Pembagian (:)", "Pangkat (^)"],
    key="operasi_kalkulator",
)

st.button("Hitung", on_click=hitung)

if st.session_state.get("error_kalkulator"):
    st.error(st.session_state["error_kalkulator"])
if st.session_state.get("hasil_kalkulator") is not None:
    st.write("Hasil:", st.session_state["hasil_kalkulator"])
