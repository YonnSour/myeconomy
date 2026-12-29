# My Economy v1.9.3 — Dashboard & Simulator Ekonomi (Siap GitHub Pages + Auto-Update)

Aplikasi web edukasi ekonomi mikro, makro, valas, pajak & akuntansi UMKM berbasis **static PWA (offline-first)** dengan pipeline **auto-update data aktual** menggunakan **GitHub Actions → `data/*.json` → GitHub Pages**.

## Struktur Folder Repositori

```text
myeconomy/
├── .nojekyll                      # Pastikan GitHub Pages menyajikan semua file tanpa Jekyll
├── index.html                     # Aplikasi utama v1.9.3 (baca data/*.json + fallback offline)
├── manifest.json                  # Konfigurasi PWA (ikon maskable & shortcut)
├── sw.js                          # Service Worker v1-9-3 (network-first untuk data/*.json)
├── icon-192.png / icon-512.png    # Ikon aplikasi PWA
├── icon-maskable-192/512.png      # Ikon adaptif Android
├── og-image.png                   # Gambar pratinjau tautan (ganti ke v1.9.3 bila diperlukan)
├── data/
│   ├── rates.json                 # Kurs USD/IDR, 5 kurs silang & % perubahan harian
│   ├── fx-history.json            # Riwayat kurs USD/IDR (hingga 30 titik harian)
│   ├── macro.json                 # The Fed, inflasi AS, serta indikator RI (edit manual)
│   └── news.json                  # Feed berita ekonomi & siaran pers bank sentral (TERPISAH dari 8 soal Lab Dekoder)
├── scripts/
│   └── update_data.py             # Bot Python stdlib (tanpa pip install) penarik kurs, makro & RSS
└── .github/
    └── workflows/
        ├── update-data.yml        # Jadwal otomatis 3x/hari (hari kerja) + tombol Run workflow manual
        └── validate.yml           # Cek otomatis JSON, sintaks Python & JS (`node --check`)
```

## Cara Aktifkan di GitHub Pages (Pertama Kali)

1. Buat repo publik baru di GitHub (mis. `myeconomy`).
2. Unggah seluruh **isi** folder `myeconomy/` ke root branch `main` (pastikan folder tersembunyi `.github/` dan file `.nojekyll` ikut terunggah — cara termudah lewat **GitHub Desktop**, **Git CLI**, atau drag-and-drop hati-hati agar `.github/workflows/` tidak terlewat).
3. Aktifkan Pages: **Settings → Pages → Build and deployment → Source: `Deploy from a branch` → Branch: `main`, `/ (root)` → Save**.
4. Izinkan bot menulis data: **Settings → Actions → General → Workflow permissions → pilih `Read and write permissions` → Save**.
5. *(Opsional untuk otomatis The Fed & CPI AS)*: daftar API key gratis di FRED, lalu tambahkan di **Settings → Secrets and variables → Actions → New repository secret** dengan nama `FRED_API_KEY`.
   * Tanpa `FRED_API_KEY`, workflow tetap berjalan sukses untuk **kurs & berita RSS**, dan `data/macro.json` lama tidak akan rusak.
6. Uji coba pertama: buka tab **Actions → Update Data Ekonomi → Run workflow** untuk langsung mengisi `data/rates.json`, `data/fx-history.json`, dan `data/news.json`.
7. *(Opsional agar preview link WA/Telegram tajam)*: ubah `content="og-image.png"` di `index.html` menjadi URL absolut `https://<username>.github.io/<repo>/og-image.png`.

## Catatan Pemeliharaan
* **Verifikasi feed RSS & seri FRED** saat menjalankan `Run workflow` pertama kali — periksa log di tab **Actions** bila ada feed yang berubah URL.
* **Data domestik Indonesia** (`biRate`, `infRI`, `pdb`, `unemp`, `pmi`, `cadev`) dapat langsung diperbarui dengan mengedit `data/macro.json` di GitHub (klik ikon pensil → commit).
* **Uji skrip lokal (opsional):** `python3 scripts/update_data.py --dry-run`
