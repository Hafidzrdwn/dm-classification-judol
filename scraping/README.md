# Arsip Kode Scraping

Folder ini menyimpan kode yang menghasilkan data mentah di `data/raw/`, supaya proses pengumpulan data bisa ditelusuri (Panduan FP).

- Data sudah dibekukan sejak 2 Des 2026 (D-016), jadi kode ini **tidak dijalankan ulang**.
- Notebook `notebooks/00_scraping.ipynb` menjelaskan alurnya dan memuat sakelar `JALANKAN_SCRAPING = False`.

| Folder | Sumber | Menghasilkan |
|---|---|---|
| `youtube/` | YouTube Data API v3 (kunci API dari `.env`) | `data/raw/yt_comments_raw.csv`, `yt_videos.csv`, `yt_video_probes.csv` |
| `tiktok/` | Playwright mode tamu (tanpa login) | `data/raw/tt_comments_raw.csv`, `tt_videos.csv`, `tt_video_probes.csv` |
| `file_io.py` | Dipakai kedua scraper | Fungsi baca/tulis CSV-JSON dan logger |

File state untuk melanjutkan scraping (checkpoint, kandidat video) ada di `data/arsip_scraping/`, terpisah dari dataset.

## Cara menjalankan (hanya untuk penelusuran)

Jalankan dari root proyek:

```bash
pip install -r scraping/requirements.txt
python -m playwright install chromium
python -m scraping.youtube.jalankan_scraping --help
python -m scraping.tiktok.jalankan_scraping --help
```

Isi `.env` mengikuti `.env.example`:
- `AUTHOR_HASH_SALT` dipakai untuk meng-hash ID penulis dan kreator;
- `YOUTUBE_API_KEY` hanya dibutuhkan scraper YouTube.

Menjalankan scraper akan **menambah** baris ke file mentah. Karena itu, jangan jalankan lagi tanpa persetujuan tim.

## Catatan asal-usul kode

- **TikTok:** dipindah apa adanya dari `src/scraping/` dan `scripts/01_scrape.py`. Hanya baris import dan path file yang diubah.
  - Logika indikator judolnya sekarang meng-import `src/utils.py`.
  - Hasil `src/utils.py` identik dengan versi lama pada seluruh 14.597 komentar mentah.
- **YouTube:** kode aslinya terhapus dari repo saat pivot ke TikTok (D-008), lalu **direkonstruksi** dari log sesi pengembangan 2 Des 2026 (D-021).
  - Caranya: memutar ulang seluruh operasi tulis/edit file, lalu dicocokkan dengan pembacaan file terakhir.
  - Ini versi terakhir sebelum dihapus. Kalau ada perubahan kecil di tengah sesi scraping, perubahan itu tidak bisa dipastikan.
  - Kecocokannya diuji: skema kolom keempat file YouTube sama persis dengan header data mentah.
  - `youtube/judol_probe.py` sengaja dipertahankan dalam versi lama, karena itulah indikator yang dipakai saat video YouTube dipilih. Versi ini belum mengenali homoglyph Sirilik/Yunani maupun angka bergaya.
