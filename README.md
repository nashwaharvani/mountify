# Mountify (SKPL-06)

## Menjalankan (Python 3.10+)
    pip install -r requirements.txt
    streamlit run app.py

| Akun demo | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Pemilik Usaha | pemilik | pemilik123 |

Data ada di `data/mountify_data.xlsx`. Tutup file di Excel saat mengubah data lewat aplikasi.
Reset data dummy: `python buat_data_dummy.py`.

## Struktur
- `boundary.py` : kelas antarmuka
- `controller.py` : kelas pengendali
- `entity.py` : kelas entity
- `data_store.py` : akses Excel / Google Sheets

## Kebutuhan
F01 Katalog, F02 Detail & harga, F03 Ketersediaan, F04 Login, F05 Kelola katalog,
F06 Kelola stok, F07 Riwayat transaksi, F08 WhatsApp.

## Google Sheets (sesuai SKPL)
1. Unggah `mountify_data.xlsx` ke Google Drive, lalu File > Simpan sebagai Google Spreadsheet.
2. Di Google Cloud, aktifkan Google Sheets API, buat service account, unduh key JSON.
3. Bagikan spreadsheet ke email service account sebagai Editor.
4. Isi `.streamlit/secrets.toml` (lihat contohnya).

## Deploy
Unggah ke GitHub, buat aplikasi di Streamlit Community Cloud (main file `app.py`), tempel isi secrets.
Di Cloud, pakai Google Sheets karena perubahan pada Excel bisa hilang saat aplikasi restart.
**Ganti password demo sebelum deploy**: buat hash dengan
`python -c "from controller import buat_hash; print(buat_hash('passwordbaru'))"`
lalu tempel ke kolom `passwordHash` di sheet Pengguna.

## Balasan otomatis WhatsApp
Tidak termasuk dalam kode. Aktifkan "Pesan salam" di WhatsApp Business pada nomor Admin, contoh:
"Halo! Untuk tanggal dan jam berapa alat akan disewa?"
