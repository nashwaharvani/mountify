"""Mountify - Sistem Informasi Penyewaan Alat Pendakian, Basecamp Mt. Prau via Campurejo."""
import html
import os

import streamlit as st

import boundary as b
from controller import ADMIN, PEMILIK, AuthController
from data_store import ExcelStore, GoogleSheetsStore

st.set_page_config(page_title="Mountify", page_icon=":material/landscape:", layout="wide")

FOLDER = os.path.dirname(os.path.abspath(__file__))


def rahasia(kunci, bawaan=None):
    try:
        return st.secrets[kunci]
    except (FileNotFoundError, KeyError, PermissionError):
        return bawaan


@st.cache_resource
def ambil_store():
    akun, id_sheet = rahasia("gcp_service_account"), rahasia("spreadsheet_id")
    if akun and id_sheet:
        return GoogleSheetsStore(dict(akun), id_sheet)
    return ExcelStore()


def suntik_css():
    path_css = os.path.join(FOLDER, "style.css")
    if os.path.isfile(path_css):
        with open(path_css, encoding="utf-8") as f:
            st.html(f"<style>{f.read()}</style>")


def baca_kredit_foto():
    path_kredit = os.path.join(FOLDER, "KREDIT_FOTO.txt")
    if not os.path.isfile(path_kredit):
        return []
    with open(path_kredit, encoding="utf-8") as f:
        return [baris.strip() for baris in f if baris.strip()]


def render_navbar(daftar_menu, menu_aktif, peran, store):
    menu_tengah = [m for m in daftar_menu if not (not peran and m == "Login")]
    with st.container(key="navbar"):
        kol_logo, kol_menu, kol_kanan = st.columns([2.2, 5.2, 2.8])
        with kol_logo:
            st.html(
                '<div class="mf-brand">'
                f'{b.IKON_GUNUNG_SVG}'
                '<span>Mountify<span class="mf-brand-dot">.</span></span>'
                '</div>'
            )
        with kol_menu:
            with st.container(key="nav_menu"):
                kol_items = st.columns(len(menu_tengah))
                for idx, item in enumerate(menu_tengah):
                    slug = item.lower().replace(" ", "_")
                    kunci_prefix = "nav_aktif_" if item == menu_aktif else "nav_btn_"
                    with kol_items[idx]:
                        with st.container(key=f"{kunci_prefix}{slug}"):
                            if st.button(item, key=f"klik_menu_{slug}", width="stretch"):
                                st.session_state.menu_tujuan = item
                                st.query_params.clear()
                                st.rerun()
        with kol_kanan:
            with st.container(key="nav_right"):
                if peran:
                    c_role, c_btn = st.columns([1.25, 1])
                    with c_role:
                        st.html(
                            '<div class="mf-nav-right-wrap">'
                            f'<span class="mf-role-pill">{html.escape(peran)}</span>'
                            '</div>'
                        )
                    with c_btn:
                        with st.container(key="nav_auth_btn"):
                            if st.button("Logout", key="btn_logout", width="stretch"):
                                AuthController(store).logout(st.session_state)
                                st.session_state.menu_tujuan = "Katalog"
                                st.query_params.clear()
                                st.rerun()
                else:
                    c_pad, c_login = st.columns([1.35, 1])
                    with c_login:
                        kunci_login = "nav_login_aktif" if menu_aktif == "Login" else "nav_login_btn"
                        with st.container(key=kunci_login):
                            if st.button("Login", key="btn_nav_login", width="stretch"):
                                st.session_state.menu_tujuan = "Login"
                                st.query_params.clear()
                                st.rerun()


def render_footer(store):
    st.html(
        '<div class="mf-footer">'
        '  <span>Mountify — Basecamp Mt. Prau via Campurejo</span>'
        f'  <span>Penyimpanan: {html.escape(store.nama)}</span>'
        '</div>'
    )
    kredit = baca_kredit_foto()
    with st.container(key="kredit_expander"):
        with st.expander("Kredit foto", icon=":material/photo_camera:"):
            if kredit:
                baris_html = "<br>".join(html.escape(baris) for baris in kredit)
                st.html(f'<div class="mf-credit-list">{baris_html}</div>')
            else:
                st.caption("Saat ini menggunakan ilustrasi cadangan bawaan Mountify.")


suntik_css()

try:
    store = ambil_store()
    nomor = str(rahasia("nomor_admin", "6281234567890"))  # ganti dengan nomor Admin

    if "menu_tujuan" in st.session_state:
        st.session_state.menu = st.session_state.pop("menu_tujuan")
    peran = st.session_state.get("peran")
    daftar_menu = {
        ADMIN: ["Katalog", "Kelola Katalog", "Kelola Stok", "Riwayat Transaksi"],
        PEMILIK: ["Katalog", "Riwayat Transaksi"],
    }.get(peran, ["Katalog", "Login"])

    if st.session_state.get("menu") not in daftar_menu:
        st.session_state.menu = "Katalog"
    menu = st.session_state.menu

    render_navbar(daftar_menu, menu, peran, store)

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

    render_footer(store)
except Exception as e:
    print(f"Kesalahan: {e!r}")
    st.error("Terjadi kesalahan saat mengakses data. Silakan muat ulang halaman.")
    st.button("Muat ulang")
