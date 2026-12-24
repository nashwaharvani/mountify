"""Kelas entity (persisten), SKPL 3.3.4."""


def angka(v):
    try:
        return int(float(v))
    except (TypeError, ValueError, OverflowError):
        return 0


class Entity:
    sheet = kunci = ""

    def __init__(self, store):
        self.store = store

    def getSemua(self):
        return self.store.baca(self.sheet)

    def getById(self, id_):
        return next((d for d in self.getSemua() if d[self.kunci] == id_), None)


class Alat(Entity):
    sheet, kunci = "Alat", "idAlat"

    def getSemua(self):
        return [{**d, "hargaPerMalam": angka(d["hargaPerMalam"]), "stok": max(angka(d["stok"]), 0)}
                for d in super().getSemua()]

    def getStok(self, idAlat):
        alat = self.getById(idAlat)
        return alat["stok"] if alat else 0

    def setStok(self, idAlat, jumlah):
        self.store.ubah(self.sheet, self.kunci, idAlat, {"stok": jumlah})

    def tambah(self, data):
        # ID alat yang pernah dipakai transaksi tidak digunakan ulang
        dipakai = self.store.baca(self.sheet) + self.store.baca("Detail_Transaksi")
        nomor = max((angka(d["idAlat"][4:]) for d in dipakai), default=0) + 1
        self.store.tambah(self.sheet, {**data, "idAlat": f"ALT-{nomor:03d}"})

    def ubah(self, idAlat, data):
        self.store.ubah(self.sheet, self.kunci, idAlat, data)

    def hapus(self, idAlat):
        self.store.hapus(self.sheet, self.kunci, idAlat)


class Penyewa(Entity):
    sheet, kunci = "Penyewa", "idPenyewa"


class Transaksi(Entity):
    sheet, kunci = "Transaksi", "idTransaksi"


class DetailTransaksi(Entity):
    sheet, kunci = "Detail_Transaksi", "idDetail"

    def getByTransaksi(self, idTransaksi):
        return [d for d in self.getSemua() if d["idTransaksi"] == idTransaksi]


class Pengembalian(Entity):
    sheet, kunci = "Pengembalian", "idKembali"

    def getByTransaksi(self, idTransaksi):
        return [d for d in self.getSemua() if d["idTransaksi"] == idTransaksi]


class Pengguna(Entity):
    sheet, kunci = "Pengguna", "idPengguna"

    def cariAkun(self, username):
        return next((d for d in self.getSemua() if d["username"] == username), None)
