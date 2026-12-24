"""Mountify - Sistem Informasi Penyewaan Alat Pendakian, Basecamp Mt. Prau via Campurejo."""
import streamlit as st

import boundary as b
from controller import ADMIN, PEMILIK, AuthController
from data_store import ExcelStore, GoogleSheetsStore

st.set_page_config(page_title="Mountify", page_icon="⛰️", layout="wide")


def rahasia(kunci, bawaan=None):
    try:
        return st.secrets[kunci]
    except (FileNotFoundError, KeyError):
        return bawaan


@st.cache_resource
def ambil_store():
    akun, id_sheet = rahasia("gcp_service_account"), rahasia("spreadsheet_id")
    if akun and id_sheet:
        return GoogleSheetsStore(dict(akun), id_sheet)
    return ExcelStore()


try:
    store = ambil_store()
    nomor = str(rahasia("nomor_admin", "6281234567890"))  # ganti dengan nomor Admin

    if "menu_tujuan" in st.session_state:
        st.session_state.menu = st.session_state.pop("menu_tujuan")
    peran = st.session_state.get("peran")
    daftar_menu = {ADMIN: ["Katalog", "Kelola Katalog", "Kelola Stok", "Riwayat Transaksi"],
                   PEMILIK: ["Katalog", "Riwayat Transaksi"]}.get(peran, ["Katalog", "Login"])

    with st.sidebar:
        st.title("⛰️ Mountify")
        st.caption("Basecamp Mt. Prau via Campurejo")
        menu = st.radio("Menu", daftar_menu, key="menu", on_change=st.query_params.clear)
        if peran:
            st.write(f"Masuk sebagai **{peran}**")
            if st.button("Logout"):
                AuthController(store).logout(st.session_state)
                st.session_state.menu_tujuan = "Katalog"
                st.query_params.clear()
                st.rerun()
        st.caption(f"Penyimpanan: {store.nama}")

    if menu == "Katalog":
        if "alat" in st.query_params:
            b.HalamanDetailAlat(store, nomor).tampilkanDetail(st.query_params["alat"], penyewa=not peran)
        else:
            b.HalamanKatalog(store).bukaKatalog()
    elif menu == "Login":
        b.HalamanLogin(store).tampilkanHalaman()
    elif menu == "Kelola Katalog":
        b.HalamanKelolaKatalog(store).tampilkanHalaman()
    elif menu == "Kelola Stok":
        b.HalamanKelolaStok(store).tampilkanHalaman()
    else:
        b.HalamanRiwayat(store).bukaRiwayat()
except Exception as e:
    print(f"Kesalahan: {e!r}")
    st.error("Terjadi kesalahan saat mengakses data. Silakan muat ulang halaman.")
    st.button("Muat ulang")
