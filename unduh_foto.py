"""Foto asli dari Wikimedia Commons.
1) python unduh_foto.py                 -> unduh kandidat ke folder kandidat/
2) python unduh_foto.py 001=2 hero=1    -> pasang pilihanmu ke assets/
"""
import io, json, os, re, shutil, sys, time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from PIL import Image, ImageOps

CARI = {  # nama: (kata kunci, lebar, tinggi)
    "001": ("dome tent camping", 800, 800), "002": ("large family dome tent", 800, 800),
    "003": ("hiking backpack", 800, 800), "004": ("mummy sleeping bag", 800, 800),
    "005": ("sleeping mat foam roll", 800, 800), "006": ("portable gas camping stove", 800, 800),
    "007": ("camping cookware pots", 800, 800), "008": ("headlamp", 800, 800),
    "hero": ("Gunung Prau sunrise", 1600, 600), "login": ("hiker mountain Indonesia", 900, 1100),
}
BEBAS = re.compile(r"^(cc0|public domain|cc by(-sa)? )", re.I)
AGEN = {"User-Agent": "Mountify-tugas/1.0 (proyek kuliah)"}

def ambil(url):
    time.sleep(1)  # sopan terhadap server
    return urlopen(Request(url, headers=AGEN), timeout=60).read()

def unduh():
    os.makedirs("kandidat", exist_ok=True)
    kredit = {}
    for nama, (kata, _, _) in CARI.items():
        q = urlencode({"action": "query", "format": "json", "generator": "search",
                       "gsrsearch": f"{kata} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 20,
                       "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 1920})
        try:
            hal = json.loads(ambil("https://commons.wikimedia.org/w/api.php?" + q))
            n = 0
            for p in sorted(hal.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]):
                info = p["imageinfo"][0]
                meta = info.get("extmetadata", {})
                lisensi = meta.get("LicenseShortName", {}).get("value", "")
                if not BEBAS.match(lisensi):
                    continue
                gambar = Image.open(io.BytesIO(ambil(info.get("thumburl") or info["url"])))
                n += 1
                ImageOps.exif_transpose(gambar).convert("RGB").save(f"kandidat/{nama}_{n}.jpg", quality=90)
                pembuat = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "?")).strip()
                kredit[f"{nama}_{n}"] = f"{pembuat} | {lisensi} | {info['descriptionurl']}"
                if n == 5:
                    break
            print(f"{nama}: {n} kandidat")
        except Exception as e:
            print(f"{nama}: gagal ({e})")
    with open("kandidat/kredit.json", "w", encoding="utf-8") as f:
        json.dump(kredit, f, indent=1, ensure_ascii=False)

def pasang(pilihan):
    with open("kandidat/kredit.json", encoding="utf-8") as f:
        kredit = json.load(f)
    for p in pilihan:
        nama, n = p.split("=")
        _, w, h = CARI[nama]
        tujuan = f"assets/{nama if not nama.isdigit() else 'ALT-' + nama}.png"
        ImageOps.fit(Image.open(f"kandidat/{nama}_{n}.jpg"), (w, h)).save(tujuan)
        with open("KREDIT_FOTO.txt", "a", encoding="utf-8") as f:
            f.write(f"{tujuan} (dipotong): {kredit[f'{nama}_{n}']}\n")
        print("terpasang:", tujuan)

if __name__ == "__main__":
    pasang(sys.argv[1:]) if sys.argv[1:] else unduh()
