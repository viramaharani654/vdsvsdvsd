# Paket Katalog GitHub Pages

## Isi Paket
- `index.html` — Halaman katalog produk responsif dengan fitur pencarian.
- `data/products.json` — Contoh data produk (ganti dengan data produk milikmu).
- `assets/products/placeholder.svg` — Gambar placeholder bawaan.
- `scripts/parse_tokopedia.py` — Script Python opsional untuk mengekstrak file `.html` produk lokal ke `data/products.json` dan mengunduh gambar ke `assets/products/`.

## Cara Pasang di GitHub
1. Ekstrak file ZIP ini.
2. Unggah **isi folder** (`index.html`, `data/`, `assets/`, `scripts/`, `README.md`) ke branch `main` repository GitHub kamu.
3. Buka **Settings > Pages** di repository GitHub.
4. Pada bagian **Build and deployment**, pilih **Deploy from a branch**, branch `main`, folder `/(root)`, lalu klik **Save**.
5. Tunggu beberapa saat sampai link GitHub Pages aktif.

## Cara Update Produk dengan Python (Opsional)
1. Instal dependensi: `pip install beautifulsoup4 requests`
2. Buat folder `html_produk/` dan simpan file `.html` detail produk ke dalamnya.
3. Jalankan: `python scripts/parse_tokopedia.py`
4. Commit dan push perubahan `data/products.json` serta folder `assets/products/` ke GitHub.
