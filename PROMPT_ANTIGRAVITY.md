# Tugas: redesain tampilan Mountify (versi desktop)

Proyek ini aplikasi Streamlit penyewaan alat pendakian (Basecamp Mt. Prau via Campurejo).
Ubah TAMPILANNYA agar bergaya seperti `desain/referensi.jpg`, tetapi dirancang untuk layar desktop
(1280-1920 px). Referensi adalah mockup mobile toko "Trailora": ambil gaya visualnya saja,
jangan ambil nama, logo, teks, atau fitur belanjanya.

## Batasan wajib
- Tetap Streamlit dan Python. Jangan ganti framework.
- Jangan ubah `controller.py`, `entity.py`, `data_store.py`, maupun isi `data/`.
- Ubah hanya `boundary.py`, `app.py`, `.streamlit/config.toml`, dan boleh tambah `style.css`.
  Di `assets/`, gambar hanya diganti lewat `unduh_foto.py`.
- Pertahankan nama kelas dan method di `boundary.py` (sesuai SKPL).
- Semua fitur F01-F08 harus tetap berjalan, termasuk hak akses Admin / Pemilik Usaha.
- Jangan tambah fitur di luar kebutuhan: tanpa keranjang, checkout, "Buy Now", diskon, rating,
  wishlist, pilihan warna/ukuran, atau newsletter.
- Teks antarmuka bahasa Indonesia, harga format Rupiah "/ malam".
- Jangan jalankan `buat_data_dummy.py` (menimpa data dan gambar).

## Gaya visual
- Warna: hijau tua #2C4A30 (utama), sage #DFE6D6 (banner/aksen lembut), latar #FAFAF6,
  kartu #EEEDE6, teks #161A17, teks sekunder #6B706B.
- Font: "Plus Jakarta Sans" (judul tebal 800, rapat). Aksen tulisan tangan "Caveat" hanya di hero.
- Sudut membulat: kartu 18px, banner 24px, tombol 14px, chip penuh (pill). Bayangan sangat tipis.
- Ikon garis sederhana. Logo: ikon gunung garis + tulisan "Mountify."
- Atur `primaryColor`, `backgroundColor`, `textColor` di config.toml (tema terang).

## Tata letak
Lebar konten maksimum 1240px, di tengah. Sembunyikan sidebar dan header bawaan Streamlit.

**Navbar atas** (pengganti sidebar): logo di kiri, menu di tengah sesuai peran, di kanan nama peran
dan tombol Logout (atau Login). Menu aktif diberi pill hijau. Logika `menu`, `menu_tujuan`, dan
`query_params` di `app.py` tetap berfungsi. Info "Penyimpanan" pindah ke footer kecil.

**Katalog**
1. Hero selebar konten, tinggi sekitar 360px, latar `assets/hero.png`, teks putih di kiri:
   "Basecamp Mt. Prau via Campurejo", judul "Petualangan mulai dari sini", satu kalimat
   penjelasan, dan tulisan tangan "Siap naik" di kanan.
2. Filter kategori berupa chip/ikon bulat (pakai `st.pills`): Semua + kategori dari data.
3. Judul "Daftar alat", grid 4 kolom. Kartu: foto persegi, nama, kategori, harga tebal,
   status stok (titik hijau/merah), tombol "Lihat detail". Tinggi kartu seragam.
4. Banner sage di bawah: "Mau sewa? Pilih alat lalu hubungi Admin lewat WhatsApp."

**Detail alat** (dua kolom, 55:45)
- Kiri: foto besar dalam panel membulat (satu foto per alat, tanpa thumbnail palsu).
- Kanan: kategori, nama besar, harga besar "/ malam", chip status + jumlah stok, deskripsi,
  tombol hijau lebar "Pesan via WhatsApp" (hanya untuk penyewa). Tombol kembali di atas.

**Login**: dua kolom; kiri gambar `assets/login.png`, kanan form. Jangan tampilkan akun demo.

**Kelola Katalog, Kelola Stok, Riwayat Transaksi**: gaya yang sama, tabel dan form di dalam kartu
putih. Kelola: tabel di kiri (lebar), form aksi di kanan. Riwayat: daftar di kiri, rincian di kanan.

## Gambar (kerjakan lebih dulu)
Targetnya foto asli. `assets/` saat ini berisi ilustrasi sebagai cadangan.
1. Jalankan `python unduh_foto.py` (kandidat dari Wikimedia Commons masuk ke `kandidat/`).
2. Buka dan lihat setiap kandidat. Pilih hanya yang bendanya benar-benar sesuai nama alat, jelas,
   tanpa watermark, dan tanpa wajah yang dikenali sebagai fokus utama.
3. Pasang pilihan, contoh: `python unduh_foto.py 001=2 002=1 hero=3`.
4. Jika tidak ada yang layak, ubah kata kunci di `CARI` lalu ulangi sekali. Jika tetap tidak ada,
   biarkan ilustrasinya dan laporkan nomor alatnya. Jangan mengambil foto dari sumber lain.
5. Tampilkan isi `KREDIT_FOTO.txt` di bagian "Kredit foto" (expander kecil di footer).

Semua foto ditampilkan dengan rasio tetap agar kartu rapi. Di hero, beri lapisan hijau gelap
transparan supaya teks tetap terbaca. Foto unggahan Admin (data URI) harus tetap tampil.

## Catatan teknis
- CSS disuntik sekali lewat `st.html`. Sasar elemen dengan `st.container(key=...)`
  (kelas `.st-key-...`), hindari nama kelas acak bawaan Streamlit.
- Jika menulis HTML sendiri, semua teks dari data wajib di-`html.escape`.
- Di bawah 900px kolom boleh menumpuk.

## Selesai bila
Jalankan `streamlit run app.py`, buka di browser pada lebar 1440px, ambil screenshot tiap halaman,
bandingkan dengan referensi, lalu perbaiki yang belum sesuai. Uji: filter kategori, detail, tombol
WhatsApp, alat stok 0, login kedua peran, logout, tambah/ubah/hapus alat (pakai salinan data,
kembalikan setelahnya).
