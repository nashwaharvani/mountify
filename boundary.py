"""Kelas boundary (antarmuka), SKPL 3.3.5."""
import base64, os
import streamlit as st

from controller import (ADMIN, AuthController, KatalogController, KontakController,
                        RiwayatController, StokController)

FOLDER = os.path.dirname(os.path.abspath(__file__))


def rupiah(n):
    return "Rp" + f"{n:,}".replace(",", ".")


def tampilkanFoto(foto):
    try:
        if foto.startswith("data:"):
            st.image(base64.b64decode(foto.split(",", 1)[1]), use_container_width=True)
        elif foto.startswith("http"):
            st.image(foto, use_container_width=True)
        elif foto:
            st.image(os.path.join(FOLDER, foto), use_container_width=True)
        else:
            st.caption("📷 Belum ada foto")
    except Exception:
        st.caption("📷 Foto tidak dapat dimuat")


def tampilkanPesan(pesan=None):
    """Tanpa argumen: tampilkan pesan berhasil yang tersimpan."""
    if pesan:
        st.error(pesan)
    elif "berhasil" in st.session_state:
        st.success(st.session_state.pop("berhasil"))


def selesai(pesan):
    st.session_state.berhasil = pesan
    st.rerun()


class AntarmukaWhatsApp:
    def __init__(self, kontak):
        self.kontak = kontak

    def bukaChat(self, alat):
        st.link_button("💬 Pesan via WhatsApp", self.kontak.hubungiAdmin(alat), type="primary")


class HalamanKatalog:
    def __init__(self, store):
        self.katalog = KatalogController(store)

    def bukaKatalog(self):
        st.header("Katalog Alat Pendakian")
        self.tampilkanDaftar(self.katalog.ambilDaftarAlat())

    def tampilkanDaftar(self, daftarAlat):
        if not daftarAlat:
            st.info("Belum ada alat")
            return
        kategori = st.selectbox("Kategori", ["Semua"] + sorted({a["kategori"] for a in daftarAlat}))
        tampil = [a for a in daftarAlat if kategori in ("Semua", a["kategori"])]
        kolom = st.columns(3)
        for i, a in enumerate(tampil):
            with kolom[i % 3].container(border=True):
                tampilkanFoto(a["foto"])
                st.subheader(a["nama"])
                st.caption(a["kategori"])
                st.write(f"**{rupiah(a['hargaPerMalam'])}** / malam")
                st.write(f"{'🟢' if a['stok'] else '🔴'} {self.katalog.tentukanStatus(a['stok'])}")
                if st.button("Lihat detail", key=f"detail_{a['idAlat']}", use_container_width=True):
                    st.query_params["alat"] = a["idAlat"]
                    st.rerun()


class HalamanDetailAlat:
    def __init__(self, store, nomorAdmin):
        self.katalog = KatalogController(store)
        self.whatsapp = AntarmukaWhatsApp(KontakController(nomorAdmin))

    def tampilkanDetail(self, idAlat, penyewa):
        if st.button("← Kembali ke katalog"):
            st.query_params.clear()
            st.rerun()
        alat = self.katalog.ambilDetail(idAlat)
        if not alat:
            st.query_params.clear()
            st.error("Alat tidak ditemukan")
            HalamanKatalog(self.katalog.alat.store).bukaKatalog()
            return
        kiri, kanan = st.columns([2, 3])
        with kiri:
            tampilkanFoto(alat["foto"])
        with kanan:
            st.header(alat["nama"])
            st.caption(alat["kategori"])
            st.write(alat["deskripsi"])
            st.metric("Harga sewa per malam", rupiah(alat["hargaPerMalam"]))
            self.tampilkanKetersediaan(alat["idAlat"])
            if penyewa:
                self.whatsapp.bukaChat(alat)

    def tampilkanKetersediaan(self, idAlat):
        stok = self.katalog.cekStok(idAlat)
        kotak = st.success if stok else st.error
        kotak(f"{self.katalog.tentukanStatus(stok)} — stok: {stok} unit")


class HalamanLogin:
    def __init__(self, store):
        self.auth = AuthController(store)

    def tampilkanHalaman(self):
        st.header("Login Admin / Pemilik Usaha")
        with st.form("login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            masuk = st.form_submit_button("Masuk", type="primary")
        if masuk:
            pesan = self.auth.login(st.session_state, username, password)
            if pesan:
                tampilkanPesan(pesan)
            else:
                st.session_state.menu_tujuan = ("Kelola Katalog" if st.session_state.peran == ADMIN
                                                else "Riwayat Transaksi")
                st.rerun()


class HalamanKelolaKatalog:
    def __init__(self, store):
        self.katalog = KatalogController(store)

    def isiDataAlat(self, alat=None):
        lama = alat or {}
        kunci = lama.get("idAlat", "baru")
        with st.form(f"form_{kunci}", clear_on_submit=False):
            data = {
                "nama": st.text_input("Nama alat", lama.get("nama", ""), max_chars=80),
                "kategori": st.text_input("Kategori", lama.get("kategori", ""), max_chars=40),
                "deskripsi": st.text_area("Deskripsi", lama.get("deskripsi", ""), max_chars=1000),
                "hargaPerMalam": int(st.number_input("Harga sewa per malam (Rp)", 0, 10_000_000,
                                                     lama.get("hargaPerMalam", 0), step=1000)),
            }
            if not alat:
                data["stok"] = int(st.number_input("Stok awal", 0, 100_000, 0))
            berkas = st.file_uploader("Foto (opsional)", ["jpg", "jpeg", "png"])
            simpan = st.form_submit_button("Simpan", type="primary")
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
        st.header("Kelola Katalog Alat")
        tampilkanPesan()
        daftarAlat = self.katalog.ambilDaftarAlat()
        st.dataframe([{k: a[k] for k in ("idAlat", "nama", "kategori", "hargaPerMalam", "stok")}
                      for a in daftarAlat], use_container_width=True, hide_index=True)
        aksi = st.radio("Aksi", ["Tambah", "Ubah", "Hapus"], horizontal=True)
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
            if st.button("Hapus alat", disabled=not yakin):
                self.katalog.hapusAlat(st.session_state.get("peran"), id_)
                selesai("Alat berhasil dihapus.")


class HalamanKelolaStok:
    def __init__(self, store):
        self.stok = StokController(store)

    def tampilkanHalaman(self):
        st.header("Kelola Stok Alat")
        tampilkanPesan()
        daftarStok = self.stok.alat.getSemua()
        if not daftarStok:
            st.info("Belum ada alat")
            return
        st.dataframe([{"ID": a["idAlat"], "Nama": a["nama"], "Stok": a["stok"]} for a in daftarStok],
                     use_container_width=True, hide_index=True)
        self.isiStok({a["idAlat"]: a for a in daftarStok})

    def isiStok(self, pilihan):
        id_ = st.selectbox("Pilih alat", list(pilihan), format_func=lambda i: f"{i} - {pilihan[i]['nama']}")
        inputJumlah = st.text_input("Jumlah stok baru", str(pilihan[id_]["stok"]), key=f"stok_{id_}")
        if st.button("Simpan stok", type="primary"):
            pesan = self.stok.perbaruiStok(st.session_state.get("peran"), id_, inputJumlah)
            if pesan:
                tampilkanPesan(pesan)
            else:
                selesai("Stok berhasil diperbarui.")


class HalamanRiwayat:
    def __init__(self, store):
        self.riwayat = RiwayatController(store)

    def bukaRiwayat(self):
        st.header("Riwayat Transaksi")
        self.tampilkanRiwayat(self.riwayat.ambilRiwayat(st.session_state.get("peran")))

    def tampilkanRiwayat(self, data):
        if not data:
            st.info("Belum ada riwayat transaksi")
            return
        status = st.selectbox("Status", ["Semua", "Dipesan", "Diambil", "Dikembalikan", "Dibatalkan"])
        data = [t for t in data if status in ("Semua", t["status"])]
        if not data:
            st.info("Tidak ada transaksi dengan status ini.")
            return
        st.dataframe([{"ID": t["idTransaksi"], "Penyewa": t["penyewa"], "Ambil": t["tglAmbil"],
                       "Kembali": t["tglKembali"], "Total": rupiah(t["totalBiaya"]), "Status": t["status"]}
                      for t in data], use_container_width=True, hide_index=True)
        pilihan = {t["idTransaksi"]: t for t in data}
        t = pilihan[st.selectbox("Lihat rincian", list(pilihan))]
        st.write(f"**Penyewa:** {t['penyewa']} ({t['noWhatsApp']})")
        st.dataframe(t["detail"], use_container_width=True, hide_index=True)
        for k in t["pengembalian"]:
            st.write(f"**Dikembalikan:** {k['tglDikembalikan']} · **Kondisi:** {k['kondisi']} · "
                     f"**Denda:** {rupiah(int(k['denda'] or 0))}")
