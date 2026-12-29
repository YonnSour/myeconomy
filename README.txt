My Economy v1.9.3 — Siap Repo GitHub Pages + Auto-Update Data (Kurs, Makro/The Fed & Berita)

PEMBARUAN UTAMA DI v1.9.3 (dari v1.9.2)
1. Siap GitHub Pages + GitHub Actions Auto-Update (100% Tanpa Server / Gratis):
   - Menambahkan .nojekyll, README.md, folder data/ (rates.json, fx-history.json, macro.json, news.json), scripts/update_data.py (stdlib Python 3), serta .github/workflows/ (update-data.yml & validate.yml).
   - File data/*.json awal berisi snapshot jujur (tanpa data live atau berita fiktif) dan terisi otomatis saat workflow dijalankan.
2. Integrasi Live Repo Data Inline di index.html:
   - Memuat ./data/*.json dengan cache: 'no-store' (khusus protokol http/https, aman saat dibuka file://) dan fallback otomatis ke localStorage / snapshot offline.
   - Menampilkan strip status sumber data (Kurs, Makro & The Fed, Berita), badge perubahan harian USD/IDR, grafik SVG tren historis kurs 30 hari di tab Global, dan feed Berita Aktual & Sinyal Bank Sentral (Beranda + tab Lab Berita, terpisah dari 8 headline latihan NEWS_DATA).
   - Menambahkan tombol "🔄 Data Repo" di sync-bar serta perlindungan agar edit manual user tidak tertimpa saat auto-load.
3. Perbaikan Minor & Sinkronisasi Versi:
   - Memperbaiki label tombol daftar Glosarium yang tersisa: "Daftar (50)" -> "Daftar (51)".
   - Service Worker dinaikkan ke CACHE = 'myeconomy-v1-9-3' dengan strategi network-first khusus /data/*.json (tidak masuk c.addAll() wajib saat install).
   - Metadata HTML, manifest.json, dan exportBackupJson() disinkronkan ke v1.9.3 (aset og-image.png masih bawaan v1.9.1).

PEMBARUAN UTAMA DI v1.9.2 (dari v1.9.1)
1. Panduan "Cara Baca Lisan" (.fh-oral) & Bar "Vonis Dinamis Otomatis" (.v192-verdict) — INLINE:
   - Disematkan langsung di bagian akhir myeconomy/index.html (100% offline, tanpa file JS tambahan maupun dependensi eksternal).
   - 12 kotak rumus inti Mikro & Makro (CS/PS/DWL, Monopoli & Lerner, Eksternalitas & Pigouvian, Kurva Phillips, Lorenz & Gini, Multiplier APBN, PPP & Kurs, AD–AS, Aturan Taylor, Hukum Okun, Deflator PDB, serta MV=PY) kini dilengkapi penjelasan bahasa tutur ("Baca Lisan") yang tetap awet saat slider digeser (termasuk re-injeksi otomatis pada sdWelfareBox).
   - 12 bar vonis hidup berwarna (hijau/kuning/merah/biru, mendukung Light Mode, Dark Mode & Print) tampil di bawah baris statistik (.oc-stat-strip) atau kotak studi kasus dan ikut berubah otomatis setiap slider digeser.
2. Perbaikan Teknis Patch & Presisi ID:
   - Memperbaiki getElNum() agar nilai desimal titik dari <input>/<select> (mis. 0.65, -0.6) dibaca langsung tanpa risiko salah parse oleh regex format Indonesia.
   - Menyesuaikan selektor kartu rumus ke struktur aktual (.formula-box / .v19-formula) dan membaca langsung ID DOM aktual (monoLernerVal, ocPhStateBox, ocGiniCatBox, apbnDYOpen, pppMisBox, adasYVal, adasRegimeVal, tayOutVal, okDuVal, mvPiVal).
   - Mengoreksi satuan perubahan pengangguran Hukum Okun pada badge vonis menjadi poin persentase (pp).
3. Sinkronisasi Jumlah Materi & Versi:
   - Seluruh label statis Flashcard/Istilah disinkronkan dari 50 -> 51 sesuai isi aktual array glossary (Makro 15, Mikro 11, Global 9, Moneter 7, Akuntansi 6, Fiskal 3; Kuis Pro tetap 36 soal; Cheat Sheet tetap 20 rumus).
   - Catatan: gambar og-image.png bawaan tetap memakai aset v1.9.1 (bertuliskan 50 Flashcard).
   - Metadata HTML, manifest.json (version: "1.9.2"), exportBackupJson() (version: '1.9.2'), indeks Ctrl+K, dan Service Worker (CACHE = 'myeconomy-v1-9-2') diperbarui serempak.

PEMBARUAN UTAMA DI v1.9.1 (dari v1.9.0)
1. Penyempurnaan Kartu Rumus (14 Formula Box Terpadu):
   - Seluruh kotak rumus di #sd (CS/PS/DWL, Monopoli, Pigouvian), #lanjutan (Elastisitas, Laffer), dan #opsic (Phillips, Gini, APBN, PPP, AD–AS, Aturan Taylor, Hukum Okun, Deflator PDB, MV=PY) kini memakai gaya blok emerald–emas yang seragam, judul rumus, legenda simbol rapi, dan scroll horizontal aman di layar kecil.
   - Seluruh notasi underscore mentah (t_Pigou, P_d, P_s, k_open, k_closed, S_PPP, Q_riil, g_Y, BEP_u, BEP_Rp, E_d) pada kotak rumus, label SVG Hukum Okun, serta tabel Cheat Sheet 20 Rumus diganti subskrip/superskrip HTML semantik.
   - Warna keterangan CS/PS/DWL di kartu rumus disesuaikan kontras tinggi (mode terang & gelap) + satuan label preset/SVG Monopoli & Eksternalitas dirapikan (Rp rb & unit).
2. Konsistensi Label, Mode Gelap, Mobile & Cetak:
   - Label antarmuka "Opsi C" diganti menjadi "Makro & Rumus" / "Makro Lanjutan" tanpa mengubah ID/hash URL (#opsic) maupun penyimpanan lokal.
   - Ditambahkan sinkronisasi beforeprint/afterprint otomatis (keluar sementara dari Mode Gelap saat mencetak) dan @media print hemat tinta untuk seluruh kartu rumus.
   - Penyempurnaan responsivitas mobile (≤640px) untuk padding kotak rumus, slider, dan tabel.
   - Versi metadata, manifest.json, cadangan JSON (version: 1.9.1), dan Service Worker (CACHE = 'myeconomy-v1-9-1') diperbarui.
   - Catatan: label UI masih menampilkan "50 Flashcard" (selaras dengan og-image.png); array glosarium di kode saat ini memuat 51 istilah dan Pencarian Global membaca panjang array secara dinamis.

PEMBARUAN UTAMA DI v1.9.0 (dari v1.8.0)
1. Modul Mikro Baru (#sd):
   - Surplus Konsumen (CS), Surplus Produsen (PS), Total Surplus & Deadweight Loss (DWL) lengkap arsiran SVG + contoh HET Rp 32.000 (DWL Rp 324.000).
   - Simulator Monopoli (MR = MC) & Indeks Lerner (L = (P−MC)/P) dengan grafik D/MR/MC, area laba & DWL (contoh kasus katering kompetitif vs platform tunggal).
   - Simulator Eksternalitas Negatif & Pajak Pigouvian (MSC = MPC + MEC; t = MEC) dengan contoh pabrik tekstil tepi sungai & internalisasi biaya ke HPP.
2. Modul Makro Baru (#opsic — kini 8 Tab):
   - Model AD–AS (Y = C + I + G + NX, SRAS, LRAS) lengkap preset Stagflasi, Stimulus Fiskal & Resesi.
   - Aturan Taylor (i = r* + π + 0,5(π−π*) + 0,5(y−y*)) + sinkronisasi BI-Rate/inflasi Beranda & catatan konteks RI.
   - Hukum Okun (Δu ≈ −α(g_Y − g*)) + sinkronisasi PDB/pengangguran Beranda & catatan sektor informal RI.
   - Deflator PDB ((PDB Nominal / PDB Riil) × 100) & Teori Kuantitas Uang (MV = PY; %ΔM + %ΔV ≈ π + %ΔY).
   - Cheat Sheet diperluas dari 11 → 20 Rumus (filter kategori Mikro, Moneter, Makro & Akuntansi + Salin/CSV/Cetak).
3. Penyeimbangan Materi Belajar:
   - Glosarium & Flashcard diperluas dari 37 → 50 kartu (kategori Akuntansi kini 6 istilah: Pos Moneter Valas, Historical Cost, Akrual vs Kas, DOL, Anuitas Efektif, Cash Conversion Cycle).
   - Kuis Pro diperluas dari 26 → 36 soal (hitungan DWL, Monopoli/Lerner, Pigouvian, AD–AS, Aturan Taylor, Hukum Okun, Deflator PDB, MV=PY, CCC & Historical Cost).
4. Bugfix v1.8.1 & Produktivitas:
   - @media print diperbaiki agar seluruh grafik SVG & kotak kartu kembali latar putih hemat tinta meski dicetak saat Mode Gelap.
   - Pemisah CSV dapat dipilih (default titik koma `;` rapi untuk Excel Indonesia; opsi koma `,` untuk Google Sheets).
   - Ditambahkan tombol Unduh PNG (resolusi 2x, latar putih) pada seluruh grafik SVG.
   - Ditambahkan viewport-fit=cover untuk HP ber-notch, peringatan QuotaExceededError localStorage, dan indikator tanggal cadangan JSON terakhir.
   - Pencarian Global Ctrl+K dilengkapi focus trap (Tab), scrollIntoView (↑↓), dan pemulihan fokus saat ditutup.
   - Badge versi historis (v1.5–v1.8) dirapikan menjadi label kategori; seluruh angka jumlah (50/36/20) disinkronkan.
   - Penyimpanan parameter simulator v1.9 (myeconomy_v1_9_state) ikut tercadang & dipulihkan di JSON backup (kompatibel mundur dengan v1.8).
5. Aset PWA & Kesiapan GitHub Pages:
   - Ditambahkan icon-maskable-192.png, icon-maskable-512.png ("purpose": "maskable"), og-image.png (1200×630), serta meta Open Graph & Twitter Card di <head>.
   - Service Worker dinaikkan ke CACHE = 'myeconomy-v1-9-0'.

PANDUAN UPLOAD KE GITHUB PAGES
1. Ekstrak folder `myeconomy/` dari ZIP ini.
2. Buat repository publik baru di GitHub (misalnya: `myeconomy`).
3. Unggah seluruh ISI folder `myeconomy/` ke root repository branch `main`:
   - index.html, manifest.json, sw.js, README.txt
   - icon-192.png, icon-512.png, icon-maskable-192.png, icon-maskable-512.png, og-image.png
4. Buka Settings → Pages → Build and deployment:
   - Source: Deploy from a branch
   - Branch: `main`, Folder: `/ (root)`, lalu klik Save.
5. Tunggu 1–2 menit hingga URL HTTPS `https://<username>.github.io/myeconomy/` aktif.
   Service Worker offline, tombol Install PWA, dan pratinjau tautan Open Graph aktif penuh melalui HTTPS.
