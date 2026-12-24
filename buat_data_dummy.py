"""Membuat ulang data dummy (Excel + gambar). PERINGATAN: menimpa data yang ada."""
from datetime import date, timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from PIL import Image, ImageDraw, ImageFont

from controller import buat_hash
from data_store import FILE_EXCEL

ALAT = [  # nama, kategori, deskripsi, harga, stok
    ("Tenda Dome 2 Orang", "Tenda", "Tenda double layer kapasitas 2 orang, tahan angin dan gerimis.", 30000, 8),
    ("Tenda Dome 4 Orang", "Tenda", "Tenda double layer kapasitas 4 orang dengan teras.", 45000, 5),
    ("Carrier 60L", "Carrier", "Tas gunung 60 liter dengan frame dan rain cover.", 25000, 10),
    ("Sleeping Bag Polar", "Perlengkapan Tidur", "Sleeping bag polar hangat model mummy.", 10000, 20),
    ("Matras Gulung", "Perlengkapan Tidur", "Matras busa ringan untuk alas tidur.", 5000, 25),
    ("Kompor Portable", "Alat Masak", "Kompor lipat kecil untuk gas kaleng (gas tidak termasuk).", 10000, 12),
    ("Nesting Set", "Alat Masak", "Panci susun untuk 2-3 orang.", 10000, 9),
    ("Headlamp LED", "Penerangan", "Senter kepala LED (baterai tidak termasuk).", 7000, 0),
]
PENYEWA = ["Budi Santoso", "Siti Aminah", "Rizky Pratama", "Dewi Lestari", "Agus Setiawan", "Putri Maharani"]
TRANSAKSI = [  # penyewa, ambil, malam, [(alat, jumlah)], status
    (1, date(2026, 11, 7), 1, [(1, 1), (4, 2)], "Dikembalikan"),
    (2, date(2026, 11, 14), 2, [(3, 2), (5, 2)], "Dikembalikan"),
    (3, date(2026, 11, 21), 1, [(2, 1), (6, 1), (7, 1)], "Dikembalikan"),
    (4, date(2026, 11, 28), 1, [(8, 3)], "Dibatalkan"),
    (5, date(2026, 12, 5), 1, [(1, 2), (4, 4)], "Dikembalikan"),
    (6, date(2026, 12, 12), 2, [(3, 1)], "Dikembalikan"),
    (1, date(2026, 12, 23), 2, [(2, 1), (4, 4)], "Diambil"),
    (3, date(2026, 12, 26), 1, [(1, 1), (6, 1)], "Dipesan"),
]


def gambar(nomor, nama):
    warna = ["#2f6f4f", "#3b5b7a", "#8a5a2b", "#6b4c7a"][nomor % 4]
    img = Image.new("RGB", (480, 320), warna)
    d = ImageDraw.Draw(img)
    d.polygon([(40, 250), (180, 80), (320, 250)], fill="#e8eef0")
    d.polygon([(200, 250), (330, 120), (450, 250)], fill="#b8c7cc")
    d.text((240, 285), nama, fill="white", anchor="mm", font=ImageFont.load_default(size=28))
    img.save(f"assets/ALT-{nomor:03d}.png")


def buat():
    alat, transaksi, detail, kembali = [], [], [], []
    for i, (nama, kat, desk, harga, stok) in enumerate(ALAT, 1):
        gambar(i, nama)
        alat.append([f"ALT-{i:03d}", nama, kat, desk, f"assets/ALT-{i:03d}.png", harga, stok])
    for i, (p, ambil, malam, barang, status) in enumerate(TRANSAKSI, 1):
        total, selesai = 0, ambil + timedelta(days=malam)
        for a, jumlah in barang:
            sub = ALAT[a - 1][3] * jumlah * malam
            total += sub
            detail.append([f"DTL-{len(detail) + 1:03d}", f"TRX-{i:03d}", f"ALT-{a:03d}", jumlah, sub])
        transaksi.append([f"TRX-{i:03d}", f"PNY-{p:03d}", str(ambil), str(selesai), total, status])
        if status == "Dikembalikan":
            telat = i == 3
            kembali.append([f"KMB-{len(kembali) + 1:03d}", f"TRX-{i:03d}",
                            str(selesai + timedelta(days=int(telat))),
                            "Terlambat 1 hari" if telat else "Baik", 75000 if telat else 0])
    sheets = {
        "Alat": (["idAlat", "nama", "kategori", "deskripsi", "foto", "hargaPerMalam", "stok"], alat),
        "Penyewa": (["idPenyewa", "nama", "noWhatsApp"],
                    [[f"PNY-{i:03d}", n, f"62800000000{i}"] for i, n in enumerate(PENYEWA, 1)]),
        "Transaksi": (["idTransaksi", "idPenyewa", "tglAmbil", "tglKembali", "totalBiaya", "status"], transaksi),
        "Detail_Transaksi": (["idDetail", "idTransaksi", "idAlat", "jumlah", "subtotal"], detail),
        "Pengembalian": (["idKembali", "idTransaksi", "tglDikembalikan", "kondisi", "denda"], kembali),
        "Pengguna": (["idPengguna", "username", "passwordHash", "peran"],
                     [["USR-001", "admin", buat_hash("admin123"), "Admin"],
                      ["USR-002", "pemilik", buat_hash("pemilik123"), "Pemilik Usaha"]]),
    }
    wb = Workbook()
    wb.remove(wb.active)
    for nama, (kepala, baris) in sheets.items():
        ws = wb.create_sheet(nama)
        ws.append(kepala)
        for b in baris:
            ws.append(b)
        for sel in ws[1]:
            sel.font = Font(name="Arial", bold=True, color="FFFFFF")
            sel.fill = PatternFill("solid", fgColor="2F6F4F")
            ws.column_dimensions[sel.column_letter].width = 22
        ws.freeze_panes = "A2"
    wb.save(FILE_EXCEL)


if __name__ == "__main__":
    buat()
    print("Data dummy dibuat.")
