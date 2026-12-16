# Kode Scraping (arsip)

Folder ini berisi kode yang menghasilkan file di `data/raw/`. Kodenya disimpan supaya cara pengumpulan data bisa ditelusuri, tetapi tidak perlu dijalankan lagi karena data sudah final sejak 2 Desember 2026. Ringkasan cara kerjanya juga ada di `notebooks/00_scraping.ipynb`.

| Isi | Keterangan |
|---|---|
| `youtube/` | Scraper YouTube Data API v3. **Mode all** mencari video dari kueri topik umum. **Mode targeted** memeriksa sampel komentar banyak video dulu, lalu hanya memanen video yang lolos ambang indikator judol. |
| `tiktok/` | Scraper TikTok dengan Playwright tanpa login. Video dicari lewat jargon judol dan hashtag, lalu diperiksa dan dipanen dengan cara yang sama. |
| `file_io.py` | Fungsi baca/tulis CSV dan JSON serta logger, dipakai kedua scraper. |

File yang dihasilkan:
- `data/raw/{yt,tt}_comments_raw.csv`, `_videos.csv`, dan `_video_probes.csv`;
- file state (checkpoint dan kandidat video) di `data/arsip_scraping/`.

## Kalau tetap ingin menjalankan

- Pasang kebutuhannya dengan `pip install -r scraping/requirements.txt`, lalu `python -m playwright install chromium`.
- Isi `.env` mengikuti `.env.example`:
  - `AUTHOR_HASH_SALT` dipakai untuk meng-hash ID penulis dan kreator;
  - `YOUTUBE_API_KEY` khusus untuk YouTube.

  Kalau salah satunya kosong, scraper langsung berhenti.
- Jalankan dari root proyek, misalnya `python -m scraping.youtube.jalankan_scraping --help` atau `python -m scraping.tiktok.jalankan_scraping --help`.
- **Scraper menulis ulang seluruh file mentah.** Isi file dibaca, komentar baru ditambahkan, lalu semuanya disimpan kembali. Akibatnya:
  - format baris lama bisa ikut berubah;
  - komentar baru di-hash dengan salt yang mungkin berbeda dari data lama.

  Jadi jangan jalankan scraper ke `data/raw/` yang dipakai analisis.

## Asal kode

- **TikTok:** dipindah apa adanya dari struktur proyek sebelumnya. Yang berubah hanya import dan path file.
  - Pemeriksaan indikator judolnya sekarang memakai `src/utils.py`.
  - Hasil `src/utils.py` sudah dicek sama persis dengan versi lama pada seluruh 14.597 komentar mentah.
- **YouTube:** kode aslinya sempat terhapus saat proyek beralih ke TikTok, lalu disusun ulang dari log sesi pengembangan.
  - Kecocokannya sudah dicek: kolom keempat file keluarannya sama dengan header data mentah, dan semua 82 kueri di `yt_videos.csv` ada di pengaturannya.
  - Ini versi terakhir sebelum kode dihapus, jadi perubahan kecil selama scraping berlangsung tidak bisa dipastikan.
  - `youtube/judol_probe.py` sengaja dibiarkan versi lama, karena versi itulah yang dipakai saat memilih video YouTube.
