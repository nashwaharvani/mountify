"""Penyimpanan data: Excel (lokal/dummy) atau Google Sheets (sesuai SKPL)."""
import os, tempfile, threading, time
from datetime import date, datetime
from openpyxl import load_workbook

FILE_EXCEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "mountify_data.xlsx")


def _teks(v):
    if v is None:
        return ""
    if isinstance(v, (date, datetime)):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v)


class ExcelStore:
    nama = "Excel"
    _kunci = threading.Lock()

    def __init__(self, path=FILE_EXCEL):
        self.path = path

    def baca(self, sheet):
        with self._kunci:
            wb = load_workbook(self.path)
            baris = list(wb[sheet].iter_rows(values_only=True))
        kepala = [_teks(k) for k in baris[0]]
        return [dict(zip(kepala, map(_teks, b))) for b in baris[1:] if any(v is not None for v in b)]

    def _simpan(self, wb):
        fd, sementara = tempfile.mkstemp(suffix=".xlsx", dir=os.path.dirname(self.path))
        os.close(fd)
        wb.save(sementara)
        os.replace(sementara, self.path)

    @staticmethod
    def _isi(sel, nilai):
        sel.value = nilai
        if isinstance(nilai, str):
            sel.data_type = "s"  # teks diawali "=" tidak boleh jadi rumus

    def _ubah_workbook(self, sheet, aksi):
        with self._kunci:
            wb = load_workbook(self.path)
            ws = wb[sheet]
            aksi(ws, [c.value for c in ws[1]])
            self._simpan(wb)

    def tambah(self, sheet, data):
        def aksi(ws, kepala):
            n = ws.max_row + 1
            for i, k in enumerate(kepala, 1):
                self._isi(ws.cell(n, i), data.get(k, ""))
        self._ubah_workbook(sheet, aksi)

    def _cari(self, ws, kepala, kolom, nilai):
        i = kepala.index(kolom) + 1
        for n in range(2, ws.max_row + 1):
            if _teks(ws.cell(n, i).value) == nilai:
                return n
        raise KeyError("Data tidak ditemukan")

    def ubah(self, sheet, kolom_id, id_, perubahan):
        def aksi(ws, kepala):
            n = self._cari(ws, kepala, kolom_id, id_)
            for k, v in perubahan.items():
                self._isi(ws.cell(n, kepala.index(k) + 1), v)
        self._ubah_workbook(sheet, aksi)

    def hapus(self, sheet, kolom_id, id_):
        self._ubah_workbook(sheet, lambda ws, kepala: ws.delete_rows(self._cari(ws, kepala, kolom_id, id_)))


class GoogleSheetsStore:
    nama = "Google Sheets"

    def __init__(self, info_akun, id_spreadsheet):
        import gspread
        self.buku = gspread.service_account_from_dict(info_akun).open_by_key(id_spreadsheet)
        self._cache = {}  # mengurangi pemakaian kuota API

    def baca(self, sheet):
        waktu, data = self._cache.get(sheet, (0, None))
        if time.time() - waktu > 30:
            baris = self.buku.worksheet(sheet).get_all_values()
            data = [dict(zip(baris[0], b)) for b in baris[1:] if any(b)]
            self._cache[sheet] = (time.time(), data)
        return [dict(d) for d in data]

    def tambah(self, sheet, data):
        ws = self.buku.worksheet(sheet)
        ws.append_row([data.get(k, "") for k in ws.row_values(1)], value_input_option="RAW")
        self._cache.pop(sheet, None)

    def _cari(self, ws, kolom_id, id_):
        kepala = ws.row_values(1)
        ids = ws.col_values(kepala.index(kolom_id) + 1)
        if id_ not in ids[1:]:
            raise KeyError("Data tidak ditemukan")
        return ids.index(id_, 1) + 1, kepala

    def ubah(self, sheet, kolom_id, id_, perubahan):
        from gspread.utils import rowcol_to_a1
        ws = self.buku.worksheet(sheet)
        n, kepala = self._cari(ws, kolom_id, id_)
        ws.batch_update([{"range": rowcol_to_a1(n, kepala.index(k) + 1), "values": [[v]]}
                         for k, v in perubahan.items()], value_input_option="RAW")
        self._cache.pop(sheet, None)

    def hapus(self, sheet, kolom_id, id_):
        ws = self.buku.worksheet(sheet)
        ws.delete_rows(self._cari(ws, kolom_id, id_)[0])
        self._cache.pop(sheet, None)
