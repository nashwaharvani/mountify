"""Kelas boundary (antarmuka), SKPL 3.3.5."""
import base64
import html
import mimetypes
import os

import streamlit as st

from controller import (ADMIN, AuthController, KatalogController, KontakController,
                        RiwayatController, StokController)

FOLDER = os.path.dirname(os.path.abspath(__file__))

IKON_KATEGORI = {
    "Semua": ":material/grid_view:",
    "Tenda": ":material/camping:",
    "Carrier": ":material/backpack:",
    "Perlengkapan Tidur": ":material/bed:",
    "Alat Masak": ":material/cooking:",
    "Penerangan": ":material/flashlight_on:",
    "Pakaian Outdoor": ":material/checkroom:",
    "Alas Kaki": ":material/hiking:",
    "Perlengkapan Trekking": ":material/route:",
    "Perlengkapan Safety": ":material/health_and_safety:",
    "Perlengkapan Navigasi": ":material/explore:",
    "Aksesori Pendakian": ":material/backpack:",
    "Perlengkapan Camping": ":material/camping:",
    "Paket Pendakian": ":material/luggage:",
}
KATEGORI_ALAT = tuple(k for k in IKON_KATEGORI if k != "Semua")

IKON_GUNUNG_SVG = (
    '<svg viewBox="0 0 28 28" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M2.5 22L10.5 8l4.5 7.5 3-4.5 7.5 11z"/>'
    '<path d="M7.6 13.1l2.9 1.6 2.5-1.4"/>'
    '</svg>'
)

IKON_DAUN_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 '
    '8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 '
    '8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>'
    '</svg>'
)


def rupiah(n):
    return "Rp" + f"{int(n):,}".replace(",", ".")


@st.cache_data(max_entries=64)
def _baca_data_uri(path_abs, mtime):
    mime = mimetypes.guess_type(path_abs)[0] or "image/png"
    with open(path_abs, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _sumber_foto(foto):
    if not foto:
        return ""
    if foto.startswith("data:") or foto.startswith("http"):
        return foto
    path_abs = os.path.join(FOLDER, foto)
    if os.path.isfile(path_abs):
        return _baca_data_uri(path_abs, os.path.getmtime(path_abs))
    return ""


def _render_foto_box(foto, alt="Foto alat", kelas="mf-card-img"):
    src = _sumber_foto(foto)
    alt_esc = html.escape(str(alt or "Foto alat"), quote=True)
    if src:
        src_esc = html.escape(src, quote=True)
        st.html(f'<div class="{kelas}"><img src="{src_esc}" alt="{alt_esc}" loading="lazy"></div>')
    else:
        st.html(f'<div class="{kelas}"><div class="mf-card-img-empty">Belum ada foto</div></div>')


def tampilkanFoto(foto):
    try:
        src = _sumber_foto(foto)
        if src:
            _render_foto_box(foto, alt="Foto alat pendakian", kelas="mf-detail-img")
        else:
            st.html('<div class="mf-detail-img"><div class="mf-card-img-empty">Belum ada foto</div></div>')
    except Exception:
        st.caption("Foto tidak dapat dimuat")


def tampilkanPesan(pesan=None):
    """Tanpa argumen: tampilkan pesan berhasil yang tersimpan."""
    if pesan:
        st.error(pesan)
    elif "berhasil" in st.session_state:
        st.success(st.session_state.pop("berhasil"))


def selesai(pesan):
    st.session_state.berhasil = pesan
    st.rerun()


def _badge_status_transaksi(status):
    kelas = {
        "Dikembalikan": "mf-badge-ok",
        "Diambil": "mf-badge-info",
        "Dipesan": "mf-badge-warn",
        "Dibatalkan": "mf-badge-no",
    }.get(status, "mf-badge-info")
    return f'<span class="mf-badge {kelas}">{html.escape(str(status))}</span>'


class AntarmukaWhatsApp:
    def __init__(self, kontak):
        self.kontak = kontak

    def bukaChat(self, alat):
        with st.container(key="btn_wa"):
            st.link_button(
                "Pesan via WhatsApp",
                self.kontak.hubungiAdmin(alat),
                icon=":material/chat:",
                type="primary",
                width="stretch",
            )


class HalamanKatalog:
    def __init__(self, store):
        self.katalog = KatalogController(store)

    def bukaKatalog(self):
        hero_src = _sumber_foto("assets/hero.png")
        gaya_bg = f' style="background-image: url(\'{html.escape(hero_src, quote=True)}\');"' if hero_src else ""
        st.html(
            f'<section class="mf-hero"{gaya_bg}>'
            '  <div class="mf-hero-content">'
            '    <div class="mf-hero-eyebrow">Basecamp Mt. Prau via Campurejo</div>'
            '    <h1 class="mf-hero-title">Petualangan mulai dari sini</h1>'
            '    <p class="mf-hero-sub">Sewa perlengkapan pendakian terawat dan siap pakai untuk menemani perjalananmu ke puncak Prau.</p>'
            '  </div>'
            '  <div class="mf-hero-script">Siap naik</div>'
            '</section>'
        )
        self.tampilkanDaftar(self.katalog.ambilDaftarAlat())

        st.html(
            '<div class="mf-sage-banner">'
            f'  <div class="mf-sage-icon">{IKON_DAUN_SVG}</div>'
            '  <div>'
            '    <p class="mf-sage-title">Mau sewa?</p>'
            '    <p class="mf-sage-sub">Pilih alat lalu hubungi Admin lewat WhatsApp.</p>'
            '  </div>'
            '</div>'
        )

    def tampilkanDaftar(self, daftarAlat):
        if not daftarAlat:
            st.info("Belum ada alat")
            return

        kategori_tersedia = {a["kategori"] for a in daftarAlat}
        kategori_unik = (
            ["Semua"] + list(KATEGORI_ALAT)
            + sorted(k for k in kategori_tersedia if k not in KATEGORI_ALAT)
        )
        pilihan = st.pills(
            "Filter kategori",
            kategori_unik,
            default="Semua",
            selection_mode="single",
            format_func=lambda k: f"{IKON_KATEGORI.get(k, ':material/category:')} {k}",
            label_visibility="collapsed",
            key="filter_kategori",
        )
        kategori = pilihan or "Semua"
        tampil = [a for a in daftarAlat if kategori in ("Semua", a["kategori"])]

        judul_kat = "Daftar alat" if kategori == "Semua" else f"Daftar alat — {kategori}"
        st.html(
            '<div class="mf-section-head">'
            f'  <h2 class="mf-section-title">{html.escape(judul_kat)}</h2>'
            f'  <span class="mf-section-count">{len(tampil)} alat</span>'
            '</div>'
        )

        if not tampil:
            st.info("Belum ada alat pada kategori ini.")
            return

        for baris_idx in range(0, len(tampil), 4):
            baris = tampil[baris_idx:baris_idx + 4]
            with st.container(key=f"grid_row_{baris_idx // 4}"):
                kolom = st.columns(4, gap="medium")
                for col_idx, a in enumerate(baris):
                    tersedia = a["stok"] > 0
                    status_teks = self.katalog.tentukanStatus(a["stok"])
                    dot_cls = "mf-dot-ok" if tersedia else "mf-dot-no"
                    with kolom[col_idx]:
                        with st.container(key=f"kartu_{a['idAlat']}", border=False):
                            _render_foto_box(a["foto"], alt=a["nama"], kelas="mf-card-img")
                            st.html(
                                '<div class="mf-card-body">'
                                f'  <p class="mf-card-cat">{html.escape(a["kategori"])}</p>'
                                f'  <p class="mf-card-name">{html.escape(a["nama"])}</p>'
                                f'  <p class="mf-card-price">{html.escape(rupiah(a["hargaPerMalam"]))} <span>/ malam</span></p>'
                                f'  <div class="mf-card-status"><span class="mf-dot {dot_cls}"></span>{html.escape(status_teks)}</div>'
                                '</div>'
                            )
                            if st.button("Lihat detail", key=f"detail_{a['idAlat']}", width="stretch"):
                                st.query_params["alat"] = a["idAlat"]
                                st.rerun()


class HalamanDetailAlat:
    def __init__(self, store, nomorAdmin):
        self.katalog = KatalogController(store)
        self.whatsapp = AntarmukaWhatsApp(KontakController(nomorAdmin))

    def tampilkanDetail(self, idAlat, penyewa):
        with st.container(key="btn_kembali"):
            if st.button("Kembali ke katalog", icon=":material/arrow_back:"):
                st.query_params.clear()
                st.rerun()

        alat = self.katalog.ambilDetail(idAlat)
        if not alat:
            st.query_params.clear()
            st.error("Alat tidak ditemukan")
            HalamanKatalog(self.katalog.alat.store).bukaKatalog()
            return

        kiri, kanan = st.columns([55, 45], gap="large")
        with kiri:
            with st.container(key="detail_foto_panel"):
                tampilkanFoto(alat["foto"])
        with kanan:
            with st.container(key="detail_info_panel"):
                st.html(
                    f'<p class="mf-detail-cat">{html.escape(alat["kategori"])}</p>'
                    f'<h1 class="mf-detail-title">{html.escape(alat["nama"])}</h1>'
                    f'<p class="mf-detail-price">{html.escape(rupiah(alat["hargaPerMalam"]))} <span>/ malam</span></p>'
                )
                self.tampilkanKetersediaan(alat["idAlat"])
                st.html(
                    '<p class="mf-detail-desc-label">Deskripsi</p>'
                    f'<p class="mf-detail-desc">{html.escape(alat["deskripsi"])}</p>'
                )
                if penyewa:
                    self.whatsapp.bukaChat(alat)
                    if alat["stok"] == 0:
                        st.html('<p class="mf-wa-note">Stok sedang kosong. Anda tetap dapat menanyakan jadwal ketersediaan ke Admin.</p>')
                    else:
                        st.html('<p class="mf-wa-note">Pesan akan mengarahkan Anda ke WhatsApp Admin Basecamp Mt. Prau via Campurejo.</p>')

    def tampilkanKetersediaan(self, idAlat):
        stok = self.katalog.cekStok(idAlat)
        status_teks = self.katalog.tentukanStatus(stok)
        tersedia = stok > 0
        chip_cls = "mf-status-chip-ok" if tersedia else "mf-status-chip-no"
        dot_cls = "mf-dot-ok" if tersedia else "mf-dot-no"
        st.html(
            '<div class="mf-status-row">'
            f'  <span class="mf-status-chip {chip_cls}"><span class="mf-dot {dot_cls}"></span>{html.escape(status_teks)}</span>'
            f'  <span class="mf-stock-text">Stok: {stok} unit</span>'
            '</div>'
        )


class HalamanLogin:
    def __init__(self, store):
        self.auth = AuthController(store)

    def tampilkanHalaman(self):
        kiri, kanan = st.columns([1.05, 1], gap="large")
        with kiri:
            login_src = _sumber_foto("assets/login.png")
            img_html = (
                f'<img src="{html.escape(login_src, quote=True)}" alt="Pemandangan pendakian Gunung Prau">'
                if login_src else ""
            )
            st.html(
                '<div class="mf-login-visual">'
                f'  {img_html}'
                '  <div class="mf-login-caption">'
                '    <strong>Basecamp Mt. Prau via Campurejo</strong>'
                '    <span>Sistem pengelolaan katalog, stok, dan riwayat penyewaan Mountify.</span>'
                '  </div>'
                '</div>'
            )
        with kanan:
            with st.container(key="login_card"):
                st.html(
                    '<h1 class="mf-page-title">Masuk ke Mountify</h1>'
                    '<p class="mf-page-sub">Akses khusus Admin dan Pemilik Usaha.</p>'
                )
                with st.form("login"):
                    username = st.text_input("Username", placeholder="Masukkan username")
                    password = st.text_input("Password", type="password", placeholder="Masukkan password")
                    masuk = st.form_submit_button("Masuk", type="primary", width="stretch")
                if masuk:
                    pesan = self.auth.login(st.session_state, username, password)
                    if pesan:
                        tampilkanPesan(pesan)
                    else:
                        st.session_state.menu_tujuan = (
                            "Kelola Katalog" if st.session_state.peran == ADMIN else "Riwayat Transaksi"
                        )
                        st.rerun()


class HalamanKelolaKatalog:
    def __init__(self, store):
        self.katalog = KatalogController(store)

    def isiDataAlat(self, alat=None):
        lama = alat or {}
        kunci = lama.get("idAlat", "baru")
        kategori_awal = lama.get("kategori", "")
        pilihan_kategori = list(KATEGORI_ALAT)
        if kategori_awal and kategori_awal not in pilihan_kategori:
            pilihan_kategori.append(kategori_awal)
        with st.form(f"form_{kunci}", clear_on_submit=False):
            data = {
                "nama": st.text_input("Nama alat", lama.get("nama", ""), max_chars=80),
                "kategori": st.selectbox(
                    "Kategori",
                    pilihan_kategori,
                    index=pilihan_kategori.index(kategori_awal) if kategori_awal in pilihan_kategori else None,
                    placeholder="Pilih kategori",
                ) or "",
                "deskripsi": st.text_area("Deskripsi", lama.get("deskripsi", ""), max_chars=1000, height=100),
                "hargaPerMalam": int(st.number_input("Harga sewa per malam (Rp)", 0, 10_000_000,
                                                     lama.get("hargaPerMalam", 0), step=1000)),
            }
            if not alat:
                data["stok"] = int(st.number_input("Stok awal", 0, 100_000, 0))
            berkas = st.file_uploader("Foto (opsional)", ["jpg", "jpeg", "png"])
            simpan = st.form_submit_button("Simpan", type="primary", width="stretch")
        if not simpan:
            return
        try:
            data["foto"] = self.katalog.olahFoto(berkas) if berkas else lama.get("foto", "")
        except (OSError, ValueError):
            tampilkanPesan("Berkas foto tidak valid.")
            return
        pesan = self.katalog.simpanAlat(st.session_state.get("peran"), data, lama.get("idAlat"))
        if pesan:
            tampilkanPesan(pesan)
        else:
            selesai("Data alat berhasil disimpan.")

    def tampilkanHalaman(self):
        st.html(
            '<h1 class="mf-page-title">Kelola Katalog Alat</h1>'
            '<p class="mf-page-sub">Tambah, ubah, atau hapus perlengkapan pendakian yang disewakan.</p>'
        )
        tampilkanPesan()
        daftarAlat = self.katalog.ambilDaftarAlat()
        kiri, kanan = st.columns([1.35, 1], gap="large")
        with kiri:
            with st.container(key="panel_katalog_tabel"):
                st.html(f'<h2 class="mf-panel-title">Daftar alat ({len(daftarAlat)})</h2>')
                if daftarAlat:
                    st.dataframe(
                        [{
                            "ID": a["idAlat"],
                            "Nama": a["nama"],
                            "Kategori": a["kategori"],
                            "Harga / malam": rupiah(a["hargaPerMalam"]),
                            "Stok": a["stok"],
                        } for a in daftarAlat],
                        width="stretch",
                        hide_index=True,
                    )
                else:
                    st.info("Belum ada alat")
        with kanan:
            with st.container(key="panel_katalog_form"):
                st.html('<h2 class="mf-panel-title">Aksi katalog</h2>')
                aksi = st.radio("Aksi", ["Tambah", "Ubah", "Hapus"], horizontal=True, label_visibility="collapsed")
                if aksi == "Tambah":
                    self.isiDataAlat()
                    return
                if not daftarAlat:
                    st.info("Belum ada alat")
                    return
                pilihan = {a["idAlat"]: a for a in daftarAlat}
                id_ = st.selectbox("Pilih alat", list(pilihan), format_func=lambda i: f"{i} - {pilihan[i]['nama']}")
                if aksi == "Ubah":
                    self.isiDataAlat(pilihan[id_])
                else:
                    yakin = st.checkbox(f"Saya yakin ingin menghapus {pilihan[id_]['nama']}", key=f"yakin_{id_}")
                    if st.button("Hapus alat", disabled=not yakin, width="stretch", icon=":material/delete:"):
                        self.katalog.hapusAlat(st.session_state.get("peran"), id_)
                        selesai("Alat berhasil dihapus.")


class HalamanKelolaStok:
    def __init__(self, store):
        self.stok = StokController(store)

    def tampilkanHalaman(self):
        st.html(
            '<h1 class="mf-page-title">Kelola Stok Alat</h1>'
            '<p class="mf-page-sub">Perbarui jumlah unit alat yang tersedia di basecamp.</p>'
        )
        tampilkanPesan()
        daftarStok = self.stok.alat.getSemua()
        if not daftarStok:
            st.info("Belum ada alat")
            return
        kiri, kanan = st.columns([1.35, 1], gap="large")
        with kiri:
            with st.container(key="panel_stok_tabel"):
                st.html(f'<h2 class="mf-panel-title">Ringkasan stok ({len(daftarStok)} alat)</h2>')
                st.dataframe(
                    [{
                        "ID": a["idAlat"],
                        "Nama": a["nama"],
                        "Kategori": a["kategori"],
                        "Stok": a["stok"],
                        "Status": "Tersedia" if a["stok"] > 0 else "Tidak tersedia",
                    } for a in daftarStok],
                    width="stretch",
                    hide_index=True,
                )
        with kanan:
            with st.container(key="panel_stok_form"):
                st.html('<h2 class="mf-panel-title">Perbarui stok</h2>')
                self.isiStok({a["idAlat"]: a for a in daftarStok})

    def isiStok(self, pilihan):
        id_ = st.selectbox("Pilih alat", list(pilihan), format_func=lambda i: f"{i} - {pilihan[i]['nama']}")
        terpilih = pilihan[id_]
        tersedia = terpilih["stok"] > 0
        chip_cls = "mf-status-chip-ok" if tersedia else "mf-status-chip-no"
        dot_cls = "mf-dot-ok" if tersedia else "mf-dot-no"
        status_teks = "Tersedia" if tersedia else "Tidak tersedia"
        st.html(
            '<div class="mf-trx-summary">'
            f'  <div><strong>{html.escape(terpilih["nama"])}</strong></div>'
            f'  <div><span class="mf-status-chip {chip_cls}"><span class="mf-dot {dot_cls}"></span>{status_teks} · {terpilih["stok"]} unit</span></div>'
            '</div>'
        )
        inputJumlah = st.text_input("Jumlah stok baru", str(terpilih["stok"]), key=f"stok_{id_}")
        if st.button("Simpan stok", type="primary", width="stretch"):
            pesan = self.stok.perbaruiStok(st.session_state.get("peran"), id_, inputJumlah)
            if pesan:
                tampilkanPesan(pesan)
            else:
                selesai("Stok berhasil diperbarui.")


class HalamanRiwayat:
    def __init__(self, store):
        self.riwayat = RiwayatController(store)

    def bukaRiwayat(self):
        st.html(
            '<h1 class="mf-page-title">Riwayat Transaksi</h1>'
            '<p class="mf-page-sub">Pantau daftar penyewaan, detail alat, dan catatan pengembalian.</p>'
        )
        self.tampilkanRiwayat(self.riwayat.ambilRiwayat(st.session_state.get("peran")))

    def tampilkanRiwayat(self, data):
        if not data:
            st.info("Belum ada riwayat transaksi")
            return
        status = st.selectbox("Filter status", ["Semua", "Dipesan", "Diambil", "Dikembalikan", "Dibatalkan"])
        data = [t for t in data if status in ("Semua", t["status"])]
        if not data:
            st.info("Tidak ada transaksi dengan status ini.")
            return

        kiri, kanan = st.columns([1.3, 1], gap="large")
        with kiri:
            with st.container(key="panel_riwayat_tabel"):
                st.html(f'<h2 class="mf-panel-title">Daftar transaksi ({len(data)})</h2>')
                st.dataframe(
                    [{
                        "ID": t["idTransaksi"],
                        "Penyewa": t["penyewa"],
                        "Ambil": t["tglAmbil"],
                        "Kembali": t["tglKembali"],
                        "Total": rupiah(t["totalBiaya"]),
                        "Status": t["status"],
                    } for t in data],
                    width="stretch",
                    hide_index=True,
                )
        with kanan:
            with st.container(key="panel_riwayat_rincian"):
                st.html('<h2 class="mf-panel-title">Rincian transaksi</h2>')
                pilihan = {t["idTransaksi"]: t for t in data}
                t = pilihan[st.selectbox("Pilih transaksi", list(pilihan),
                                         format_func=lambda i: f"{i} — {pilihan[i]['penyewa']}")]
                st.html(
                    '<div class="mf-trx-summary">'
                    f'  <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">'
                    f'    <strong>{html.escape(t["idTransaksi"])}</strong>'
                    f'    {_badge_status_transaksi(t["status"])}'
                    '  </div>'
                    f'  <div><strong>Penyewa:</strong> {html.escape(t["penyewa"])} ({html.escape(t["noWhatsApp"])})</div>'
                    f'  <div><strong>Jadwal:</strong> {html.escape(t["tglAmbil"])} s.d. {html.escape(t["tglKembali"])}</div>'
                    f'  <div><strong>Total:</strong> {html.escape(rupiah(t["totalBiaya"]))}</div>'
                    '</div>'
                )
                detail_tampil = [{
                    "Alat": d["Alat"],
                    "Jumlah": d["Jumlah"],
                    "Subtotal": rupiah(d["Subtotal"]),
                } for d in t["detail"]]
                st.dataframe(detail_tampil, width="stretch", hide_index=True)
                for k in t["pengembalian"]:
                    st.html(
                        '<div class="mf-trx-summary">'
                        f'  <div><strong>Dikembalikan:</strong> {html.escape(str(k["tglDikembalikan"]))}</div>'
                        f'  <div><strong>Kondisi:</strong> {html.escape(str(k["kondisi"]))}</div>'
                        f'  <div><strong>Denda:</strong> {html.escape(rupiah(int(k["denda"] or 0)))}</div>'
                        '</div>'
                    )
