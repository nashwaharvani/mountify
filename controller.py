"""Kelas pengendali, SKPL 3.3.3."""
import base64, hashlib, hmac, io, os
from urllib.parse import quote
from PIL import Image

from entity import Alat, DetailTransaksi, Pengembalian, Pengguna, Penyewa, Transaksi, angka

ADMIN, PEMILIK = "Admin", "Pemilik Usaha"


def wajib(peran, *boleh):
    if peran not in boleh:
        raise PermissionError("Anda tidak memiliki hak akses.")


def buat_hash(password, salt=None, iterasi=200_000):
    salt = salt or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterasi).hex()
    return f"pbkdf2_sha256${iterasi}${salt}${h}"


class AuthController:
    def __init__(self, store):
        self.pengguna = Pengguna(store)

    def verifikasiPassword(self, password, passwordHash):
        try:
            _, iterasi, salt, _ = passwordHash.split("$")
            return hmac.compare_digest(buat_hash(password, salt, int(iterasi)), passwordHash)
        except ValueError:
            return False

    def login(self, sesi, username, password):
        if not username.strip() or not password:
            return "Username dan password harus diisi."
        akun = self.pengguna.cariAkun(username.strip())
        if not akun or not self.verifikasiPassword(password, akun["passwordHash"]):
            return "Login gagal. Username atau password salah."
        sesi["peran"], sesi["username"] = akun["peran"], akun["username"]

    def logout(self, sesi):
        sesi.pop("peran", None)
        sesi.pop("username", None)


class KatalogController:
    def __init__(self, store):
        self.alat = Alat(store)

    def ambilDaftarAlat(self):
        return self.alat.getSemua()

    def ambilDetail(self, idAlat):
        return self.alat.getById(idAlat)

    def cekStok(self, idAlat):
        return self.alat.getStok(idAlat)

    def tentukanStatus(self, stok):
        return "Tersedia" if stok > 0 else "Tidak tersedia"

    def validasi(self, data):
        if not all(str(data.get(k, "")).strip() for k in ("nama", "kategori", "deskripsi")):
            return "Nama, kategori, dan deskripsi wajib diisi."
        if data["hargaPerMalam"] <= 0:
            return "Harga sewa harus lebih dari 0."
        if data.get("stok", 0) < 0:
            return "Stok tidak boleh negatif."

    def olahFoto(self, berkas):
        """Kecilkan foto agar muat di satu sel Excel / Google Sheets."""
        gambar = Image.open(berkas).convert("RGB")
        for sisi in (480, 360, 280, 200):
            kecil = gambar.copy()
            kecil.thumbnail((sisi, sisi))
            buf = io.BytesIO()
            kecil.save(buf, "JPEG", quality=70)
            uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
            if len(uri) < 32000:
                return uri
        raise ValueError("Foto terlalu besar.")

    def simpanAlat(self, peran, data, idAlat=None):
        wajib(peran, ADMIN)
        pesan = self.validasi(data)
        if pesan:
            return pesan
        if idAlat:
            self.alat.ubah(idAlat, data)
        else:
            self.alat.tambah(data)

    def hapusAlat(self, peran, idAlat):
        wajib(peran, ADMIN)
        self.alat.hapus(idAlat)


class StokController:
    def __init__(self, store):
        self.alat = Alat(store)

    def validasiJumlah(self, teks):
        teks = teks.strip()
        return int(teks) if teks.isascii() and teks.isdigit() and len(teks) <= 6 else None

    def perbaruiStok(self, peran, idAlat, teks):
        wajib(peran, ADMIN)
        jumlah = self.validasiJumlah(teks)
        if jumlah is None:
            return "Jumlah stok harus bilangan bulat 0 atau lebih."
        self.alat.setStok(idAlat, jumlah)


class KontakController:
    def __init__(self, nomorAdmin):
        self.nomorAdmin = nomorAdmin

    def susunPesan(self, alat):
        return (f"Halo Admin Basecamp Mt. Prau via Campurejo, saya ingin menyewa {alat['nama']}. "
                "Apakah masih tersedia?")

    def hubungiAdmin(self, alat):
        return f"https://wa.me/{self.nomorAdmin}?text={quote(self.susunPesan(alat))}"


class RiwayatController:
    def __init__(self, store):
        self.store = store

    def ambilRiwayat(self, peran):
        wajib(peran, ADMIN, PEMILIK)
        nama_alat = {a["idAlat"]: a["nama"] for a in Alat(self.store).getSemua()}
        penyewa = {p["idPenyewa"]: p for p in Penyewa(self.store).getSemua()}
        detail, kembali = DetailTransaksi(self.store).getSemua(), Pengembalian(self.store).getSemua()
        hasil = []
        for t in Transaksi(self.store).getSemua():
            id_ = t["idTransaksi"]
            p = penyewa.get(t["idPenyewa"], {})
            hasil.append({
                **t, "totalBiaya": angka(t["totalBiaya"]),
                "penyewa": p.get("nama", "-"), "noWhatsApp": p.get("noWhatsApp", "-"),
                "detail": [{"Alat": nama_alat.get(d["idAlat"], f"Alat dihapus ({d['idAlat']})"),
                            "Jumlah": angka(d["jumlah"]), "Subtotal": angka(d["subtotal"])}
                           for d in detail if d["idTransaksi"] == id_],
                "pengembalian": [k for k in kembali if k["idTransaksi"] == id_],
            })
        return sorted(hasil, key=lambda t: (t["tglAmbil"], t["idTransaksi"]), reverse=True)
