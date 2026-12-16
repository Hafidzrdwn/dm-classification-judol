# Log Kemajuan Proyek

### 2026-12-12 | Penulisan ulang README dan markdown notebook
- **Selesai:**
  - README utama dan `scraping/README.md` ditulis ulang supaya ringkas dan tanpa rujukan ke `docs/`. Penjelasan bahwa scraper menulis ulang seluruh file mentah juga diperbaiki.
  - Markdown kelima notebook ditulis ulang dengan bahasa yang lebih natural. Kartu S1–S5 isinya tetap, tetapi tanpa rujukan dokumen dan tanpa angka audit.
  - Notebook 00 kini menyimpan `results/tables/ringkasan_data_mentah.csv` dan `asal_data_mentah.csv`. Angka di markdown-nya diisi dari kedua file itu: 14.597 komentar; YouTube mode all 4.858 (56 video) dan mode targeted 6.236 (22 video); TikTok proyek 3.227 (27 video) dan rekan 276 (17 video).
  - Aturan gaya tulisan ditambahkan ke AGENTS §5.
- **File:** `README.md`, `scraping/README.md`, `notebooks/0*.ipynb`, `results/tables/{ringkasan,asal}_data_mentah.csv`, `AGENTS.md`, `docs/Blueprint_Proyek.md` (§6.1), `docs/PROMPTS.md`
- **Status verifikasi:** lolos.
  - `jupyter nbconvert --execute` pada 5 notebook berjalan tanpa error.
  - Tidak ada rujukan `docs/` di notebook maupun README.
  - Hash data mentah tetap 11/11.
- **Berikutnya:** P3.

### 2026-12-11 | Refactor arsitektur sederhana (prompt refactor, D-021, D-022)
- **Selesai:**
  - Kode aplikasi lama dihapus (config dataclass, CLI orkestrasi, Makefile, pyproject, tests, paket kosong, `app/`, `models/`, `reports/`). Semuanya masih ada di riwayat `main`.
  - Indikator judol dipindah ke `src/utils.py` (`detect_signals`). Hasilnya identik dengan versi lama pada 14.597 komentar dan 122 ringkasan video.
  - Kode scraping diarsipkan di `scraping/`:
    - TikTok dipindah apa adanya; hanya import dan path yang diubah.
    - YouTube direkonstruksi dari log sesi 2 Des (D-021). Skema 4 file dan 82 kueri video cocok dengan data.
  - Data mentah diberi nama ulang ke `data/raw/yt_*`/`tt_*`, dan file state dipindah ke `data/arsip_scraping/`. Hash SHA-256 identik untuk 11/11 file, dan `data/archive/` yang kosong dihapus.
  - Lingkungan: dipasang `imbalanced-learn==0.14.2`, `notebook==7.6.6`, `ipykernel==7.4.0`, `nbconvert==7.18.0`. `requirements.txt` dibersihkan.
  - Notebook 00 (arsip scraping) dan kerangka 01–04 dibuat, termasuk kartu S1–S5 di 03.
  - Dokumen diselaraskan: README, AGENTS §4, spesifikasi §3.1/§6/§7/§10, PROMPTS, TODO_NOTEBOOK, PANDUAN_TIM, DECISIONS.
- **File:** `src/utils.py`, `scraping/**`, `notebooks/0*.ipynb`, `requirements.txt`, `.gitignore`, `.env.example`, `results/{tables,figures}/.gitkeep`, `data/arsip_scraping/.gitkeep`, dokumen di atas; penghapusan file lama.
- **Status verifikasi:** lolos.
  - `jupyter nbconvert --execute` pada 5 notebook berhasil, tanpa error.
  - Uji kesamaan indikator, hash data, import 21 modul arsip, dan `--help` kedua CLI semuanya lolos.
- **Berikutnya:** P3 (02 bagian A: gabung, cleaning, dedup, antrean pelabelan).

### 2026-12-11 | Keputusan bentuk dataset luaran
- **Selesai:** orchestrator memilih dataset luaran per platform, apa adanya (D-020): `FP-DM-C-01-DATASET-1..4` + file label. Spesifikasi §10.1/§10.3, README, dan TODO disesuaikan.
- **Ditunda atas arahan orchestrator:** setup lingkungan, refactor, dan P3. Orchestrator membenahi pondasi proyek sesuai revisi dosen terlebih dahulu.
- **File:** `docs/Blueprint_Proyek.md`, `README.md`, `docs/TODO_NOTEBOOK.md`, `docs/DECISIONS.md`
- **Status verifikasi:** lolos (dokumen saja).
- **Berikutnya:** menunggu arahan orchestrator.

### 2026-12-11 | Penggabungan data TikTok rekan dan penamaan luaran
- **Selesai:**
  - Komentar dan daftar video TikTok rekan digabung ke `data/raw/comments_raw.csv` dan `videos.csv` secara append-only (D-019).
    - Komentar 3.227 → 3.503 (+276; 35 kembar dilewati).
    - Video 27 → 44 (+17).
    - Handle kreator diganti `creator_hash` dan URL diubah ke format `@_`.
  - Folder `judol-classification-dm/` dihapus. Recycle Bin diblokir sandbox, jadi dihapus permanen; kodenya masih ada di remote GitHub repo tersebut.
  - Angka audit dihitung ulang dengan definisi yang sama (indikator, **bukan label**):
    - 14.597 mentah → 14.526 setelah buang kosong → 13.162 setelah dedup.
    - Judol (indikator) 886 (6,73%, ±1 : 13,9). TikTok 381 dari 2.849 (13,37%), YouTube 505 dari 10.313 (4,90%).
  - **Kelas C, kelompok 01** ditemukan di `..\FP_DM\src\modus\config.py`, sehingga semua luaran berawalan `FP-DM-C-01-`.
- **Bentuk `DATASET.csv` masih terbuka.** Masalah handle sudah selesai. Opsinya:
  - **(A)** File per platform apa adanya: `DATASET-1` YouTube, `DATASET-2` TikTok, ditambah file `videos` dan label.
  - **(B)** Satu file mentah gabungan: semua baris kedua platform ditumpuk tanpa dibuang apa pun, ditambah `platform`/`kueri_sumber`, dengan label manual sebagai file kedua.
  - Rekomendasi: B, karena hanya satu file yang dimuat kode.
- **File:**
  - Data: `data/raw/comments_raw.csv`, `data/raw/videos.csv` (hanya ditambah baris).
  - Dokumen: `docs/Blueprint_Proyek.md` (§3.1–3.3, §4, §5, §7, §10), `AGENTS.md`, `README.md`, `docs/DECISIONS.md` (D-019), `docs/PROMPTS.md` (P2, P3), `docs/TODO_NOTEBOOK.md`, `docs/PANDUAN_TIM.md`.
- **Status verifikasi:** lolos.
  - Uji kering lalu jalan sungguhan; prefiks byte kedua file tidak berubah.
  - Jumlah baris cocok; ID unik; semua `video_id` komentar ada di `videos.csv`; semua `comment_id` 19 digit; tidak ada handle tersimpan.
  - Backup file sebelum penggabungan dan zip folder rekan (tanpa `.env`) ada di scratchpad sesi.
- **Berikutnya:** keputusan bentuk dataset, refactor, P3.

### 2026-12-11 | Cek kepatuhan terhadap Panduan FP resmi
- **Selesai.** `docs/Panduan Final Project Data Mining [UPDATED].pdf` dibaca dan dicocokkan dengan dokumen proyek. Hasilnya:
  - **Sesuai:** task klasifikasi; sumber scraping diperbolehkan; bukan data sintetis (SMOTE hanya di Pipeline); BAB I–V; alasan preprocessing/algoritma/metrik; larangan leakage; BAB IV tidak mengulang BAB III; matriks penilaian; denda telat −10.
  - **Diperbaiki:**
    - Streamlit ternyata **wajib** (B.4), sehingga ditetapkan versi minimal yang hanya membaca `results/` (D-018), dengan Fajar sebagai pemilik.
    - Kode scraping wajib ikut luaran karena semua proses di laporan harus bisa ditelusuri ke kode.
    - Kode yang lebih dari satu file butuh READ-ME.
    - Luaran dan penamaan dipetakan di spesifikasi §10.
- **Terbuka:**
  - **Kelas dan nomor kelompok: TIDAK DITEMUKAN.**
  - **Bentuk `DATASET.csv` belum diputuskan.** Panduan meminta dataset mentah sebelum Data Preparation yang cocok dengan kode load. File mentah `tt_rekan` memuat handle kreator TikTok (`channel_id` 311/311 baris, `video_url` 22/22 video). Opsinya:
    - **(A) Kumpulkan file per sumber apa adanya** (`DATASET-1..n`). Paling mentah, tetapi jumlah filenya banyak dan `tt_rekan` melanggar privasi kecuali kolomnya dibuang.
    - **(B) Satu file mentah gabungan:** semua baris ketiga sumber ditumpuk tanpa dibuang apa pun (teks kosong dan duplikat tetap ada), kolom identitas dibuang, ditambah `sumber`/`platform`/`kueri_sumber`. File ini dibuat di tahap pengumpulan data (`00_scraping`), sedangkan label manual menjadi file kedua. Hanya satu file yang dimuat notebook 01/02, privasi aman, dan Data Understanding/Preparation tetap bisa dilakukan penuh.
    - Rekomendasi: B.
- **File:** `docs/Blueprint_Proyek.md` (§2.4, §6, §6.1, §8, §10), `AGENTS.md`, `README.md`, `docs/DECISIONS.md` (D-018), `docs/PANDUAN_TIM.md`, `docs/PROMPTS.md` (P17 Streamlit baru, Laporan jadi P18), `docs/TODO_NOTEBOOK.md`.
- **Status verifikasi:** lolos untuk dokumen. Fakta handle dicek read-only pada file mentah rekan, tanpa menampilkan nilainya.
- **Berikutnya:** keputusan bentuk dataset dan kelas/nomor kelompok, lalu refactor dan P3.

### 2026-12-11 | Audit dan revisi dokumen setelah konsultasi dosen
- **Selesai.** Menjalankan `prompt/prompt_konsultasi_dosen_fp_datmin.md`:
  - Fase 1: laporan audit read-only.
  - Fase 2: revisi dokumen, disetujui orchestrator ("revisi semua … execute now").
- **Kasus final.** Biner `judol` vs `umum`, YouTube + TikTok digabung, imbalance sebagai objek penelitian, RQ1–RQ3 + RQ tambahan bersyarat, skenario S1–S5, metrik utama F1 judol (D-012, D-013).
- **Rencana tim selesai disusun:** dedup sebelum split + pengukuran kebocoran templat (D-014), pelabelan manual dengan antrean acak, kappa overlap 150, dan cutoff Minggu 21:00 (D-015).
- **Data dibekukan:** `yt` + `tt` + `tt_rekan`; data FP_DM tidak dipakai; scraping ulang TikTok dibatalkan (D-016).
- **Struktur:** struktur target berbasis notebook (D-017).
- **Temuan audit** (indikator, **bukan label**):
  - 14.321 baris mentah → 12.926 setelah buang teks kosong dan duplikat ternormalisasi (tanpa `tt_rekan`).
  - Judol (indikator) 6,85% (±1 : 13,6): TikTok 14,58%, YouTube 4,90%.
  - 44,9% baris YouTube-judol (indikator) punya kembaran; 8,4% templat residual setelah dedup exact.
  - 554 komentar bersinyal kuat (huruf bergaya/homoglyph/nama situs).
  - **Belum ada label sama sekali.** Pelabelan menjadi jalur kritis.
- **File:**
  - Ditulis ulang: `docs/Blueprint_Proyek.md` (spesifikasi teknis), `AGENTS.md`, `README.md`.
  - Ditambah: `docs/DECISIONS.md` (status entri lama + D-012–D-017), `docs/PANDUAN_TIM.md`, `docs/PROMPTS.md`, `docs/TEMPLATE_TEMUAN.md`, `docs/TODO_NOTEBOOK.md`.
  - Data, kode, notebook, dan `prompt/` **tidak diubah**.
- **Status verifikasi:** sebagian. Ini tugas dokumen; angka audit berasal dari skrip profil read-only di scratchpad (di luar repo), dan tidak ada notebook yang dijalankan.
- **Berikutnya:**
  - Konfirmasi status Streamlit.
  - Pulihkan atau init git.
  - Jalankan prompt refactor.
  - Pasang `imbalanced-learn`/`jupyter`/`ipykernel`.
  - P3 (02 bagian A + antrean) Sabtu pagi.

### 2026-12-03 | S2: Hasil run TikTok pertama dengan query jargon (live)
> Diperbarui 11 Des: rencana run lanjutan di entri ini **dibatalkan**, karena data dibekukan (D-016).

- Selesai: Orchestrator menjalankan `python scripts/01_scrape.py` (selesai ±03:23 WIB; berhenti di batas 60 video/run). Isi `data/raw/` sekarang: 811 kandidat, 80 video diprobe (20 dari run kode lama + 60 baru), 27 video lolos (2 lama + 25 baru), 3.227 komentar (601 lama + 2.626 baru). Dianalisis read-only.
- Temuan (indikator probe, BUKAN label): 437 komentar ter-flag, tetapi hanya 129 bersinyal kuat (nama situs, angka/huruf bergaya). Sumber terbaik `mahjong ways` (82 kuat dari 174 komentar), `gacor`, `maxwin`. Dua query memberi positif palsu: `deposit` membawa video deposito bank (777 komentar, 125 ter-flag, hanya 2 kuat), `jackpot` membawa video game/Roblox berbahasa asing (±331 dari 921 komentar diperkirakan non-Indonesia). `bandar` 9 diprobe, 0 lolos. Kandidat hashtag `maxwin`/`gacor`/`rtp` (148) belum dikunjungi karena urutan sumber menaruh hashtag setelah topik pembanding. 10 video menyumbang 74% komentar ter-flag. ±17% teks duplikat exact; 63 teks kosong; ±20% tanpa kata (emoji/mention saja).
- File: `data/raw/*` (tidak diubah)
- Status verifikasi: lolos (read-only; skema 14 kolom sesuai, URL `@_`, `author_hash` lengkap, tanpa `comment_id` duplikat).
- Berikutnya: Menunggu keputusan orchestrator: buang `deposit`/`jackpot`/`bandar`, tambah varian query yang terbukti, urutkan sumber per kategori (jargon + hashtag jargon dulu), lalu run lanjutan. Filter bahasa dan teks kosong dikerjakan di S5, bukan di data mentah.

### 2026-12-03 | S2 ulang: Adopsi pendekatan rekan tim (query jargon judol + endpoint komentar)
- Selesai: Repo rekan tim `judol-classification-dm` dipelajari (read-only). Komentar kini diambil dari endpoint `/api/comment/list/` lewat `context.request` di sesi browser yang sama: tidak lagi membuka halaman video atau scroll panel, 50 komentar per halaman, paginasi `cursor`; permintaan yang ditolak membuat video dilewati dan dicoba lagi di run berikutnya. Ada warm-up homepage saat browser dibuka. Query default diganti ke jargon judol + nama game slot + 3 topik umum pembanding; hashtag `maxwin`, `gacor`, `rtp`. `min_comment_count` 50 → 20. Selector ikon/panel komentar dihapus dari config. Proxy dan UA palsu dari repo rekan tim sengaja tidak diambil (D-011). Pemilihan video yang dikunjungi kini hanya dari sumber run ini, diurutkan menurut urutan sumber di config (jargon dulu), lalu menurut jumlah komentar. Akibatnya 538 kandidat topik umum dari run orchestrator sebelumnya (02:46–02:56, kode lama: 20 video diprobe, 2 lolos, 601 komentar; file `data/raw/` tidak diubah) tidak menyerobot antrean.
- File: `src/scraping/tiktok_browser.py`, `src/scraping/tiktok_collector.py`, `src/scraping/scrape_state.py`, `src/config.py`, `tests/test_tiktok_browser.py` (baru), `tests/test_tiktok_collector.py`, `README.md`, `docs/Blueprint_Proyek.md`, `docs/DECISIONS.md`
- Status verifikasi: lolos. `pytest` 34/34; `ruff check` dan `ruff format --check` lolos. Smoke test live (output ke folder sementara, bukan `data/raw/`): 79 kandidat, 8 video diprobe, 6 lolos, 1.461 komentar tersimpan, 147 ter-flag indikator (±10%, bukan label).
- Berikutnya: Orchestrator menjalankan `python scripts/01_scrape.py` ke `data/raw/`; kirim ringkasan log/`video_probes.csv`, lalu lanjut S3 (EDA).

### 2026-12-03 | S2 ulang: Pivot objek ke TikTok (scraper Playwright)
- Selesai: Objek studi kasus dialihkan ke TikTok (D-008). Data YouTube dipindah ke `data/archive/youtube/`; kode YouTube dihapus (`api_retry`, `youtube_client`, `video_discovery`, `collector`, `video_catalog`, `targeted*`, test terkait). Scraper baru: `tiktok_browser.py` (Playwright berjendela, tangkap respons halaman, deteksi CAPTCHA → tunggu manusia/berhenti), `tiktok_parsing.py`, `tiktok_collector.py` (discovery pencarian + hashtag → satu kunjungan per video → probe 60 komentar → simpan jika lolos), `scrape_state.py`, `privacy.py`; `judol_probe.py` diperkuat (homoglyph, akhiran nama situs, angka bergaya). Skema mentah 14 kolom. `append_new_rows` dipindah ke `src/utils/io.py`. `google-api-python-client` dihapus dari `requirements.txt`; `playwright==1.65.3` di `requirements-scrape.txt`. AGENTS.md, Blueprint, README, DECISIONS (D-008–D-010), `.env.example`, `.gitignore` diperbarui.
- File: `src/config.py`, `src/utils/io.py`, `src/scraping/{tiktok_browser,tiktok_parsing,tiktok_collector,scrape_state,privacy,judol_probe}.py`, `scripts/01_scrape.py`, `tests/test_{judol_probe,tiktok_parsing,tiktok_collector}.py`, `requirements*.txt`, `.env.example`, `.gitignore`, `AGENTS.md`, `README.md`, `docs/*`
- Status verifikasi: lolos. `pytest` 30/30; `ruff check` dan `ruff format --check` lolos. Uji kelayakan live: headless → CAPTCHA; berjendela → pencarian, hashtag, dan komentar termuat. Smoke test live end-to-end (output ke folder sementara, bukan `data/raw/`): 65 kandidat ditemukan, 3 video dibuka, masing-masing 60 komentar terbaca, skor 0–0,017 sehingga tidak ada yang lolos; CAPTCHA muncul sekali dan hilang sendiri dalam ±9 detik.
- Berikutnya: Orchestrator menjalankan `python scripts/01_scrape.py`. Pantau `video_probes.csv`; jika video viral besar (puluhan ribu komentar) konsisten berskor rendah karena urutan relevansi, pertimbangkan batas atas jumlah komentar atau sampel probe lebih dalam.

### 2026-12-03 | S2b: Hasil run bertarget pertama (live)
- Selesai: Orchestrator menjalankan `--mode targeted` (selesai 2026-12-03 02:06 WIB, tanpa quotaExceeded). 1.281 kandidat (686 search + 595 perluasan 14 channel); 476 kandidat berkomentar ≥100; 470 di-probe (semua status ok); 22 lolos ambang (hiburan 11, edukasi 9, gaming 2; musik/olahraga/berita 0) dan di-harvest. Kuota: 2.610 unit (targeted) + 89 unit (harvest). Total `comments_raw.csv` = 11.094 baris (run-1 4.858 + bertarget 6.236).
- Temuan (indikator probe, BUKAN label): komentar ter-flag 61 di run-1 vs 308 di data bertarget. Detektor melewatkan banyak promosi: 140 komentar berhuruf matematis tidak ter-flag (nama situs tanpa angka kembar seperti `ML138`, `PULAUWIN`, `DEWADORA`; homoglyph Sirilik seperti `DОRА77`; varian `gacir`). Ada komentar berbahasa Rusia. 7 video lolos ambang punya >500 komentar sehingga terpotong cap 500.
- File: `data/raw/videos.csv`, `data/raw/comments_raw.csv`, `data/raw/video_probes.csv`, `data/raw/_targeted_candidates.csv`, `data/raw/_targeted_checkpoint.json`, `data/raw/_scrape_checkpoint.json`
- Status verifikasi: lolos (dibaca dan dianalisis read-only; tidak ada file data yang diubah).
- Berikutnya: Menunggu keputusan orchestrator: perbaiki detektor probe dan jalankan run bertarget ke-2 dengan query yang difokuskan ke niche yang terbukti.

### 2026-12-03 | S2b: Scraper bertarget probe-then-harvest untuk video kaya spam judol
- Selesai: Mode `--mode targeted` di `scripts/01_scrape.py`: discovery dengan filter `search.list` (`order`, `videoDuration`, `eventType`), statistik video via `videos.list`, probe 1 halaman komentar per kandidat dengan skor indikator judol (`judol_probe.py`), perluasan channel terbaik via `playlistItems.list`, lalu harvest penuh video lolos ambang ke `videos.csv`/`comments_raw.csv` (append). Skor probe tercatat di `data/raw/video_probes.csv`. Keyword hanya untuk memilih video (D-006); append disetujui (D-007).
- File: `src/config.py`, `src/scraping/judol_probe.py`, `src/scraping/video_catalog.py`, `src/scraping/video_discovery.py`, `src/scraping/targeted.py`, `src/scraping/targeted_selection.py`, `src/scraping/targeted_state.py`, `scripts/01_scrape.py`, `tests/test_targeted_scraping.py`, `README.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`
- Status verifikasi: sebagian. `pytest -v` 27/27 passed (termasuk end-to-end dengan service tiruan); `ruff check .` dan `ruff format --check .` lolos; `01_scrape.py --help` ok. Run live ke YouTube Data API **belum** dijalankan (menunggu orchestrator, memakai kuota).
- Berikutnya: Orchestrator menjalankan `python scripts/01_scrape.py --mode targeted`, lalu cek `video_probes.csv` (berapa video lolos ambang) sebelum lanjut S3.

### 2026-12-03 | S2: Run-1 scraping live (uji coba)
- Selesai: Orchestrator menjalankan scraper default pada 2026-12-02 (sekitar 18:32-18:33 UTC): 12 query × 5 video = 60 video, maksimal 150 komentar/video, tanpa video yang dilewati; checkpoint mencatat 1.304 unit kuota.
- File: `data/raw/videos.csv`, `data/raw/comments_raw.csv`, `data/raw/_scrape_checkpoint.json`
- Status verifikasi: sebagian (data ada; jumlah baris komentar belum dihitung; perintah persis tidak tercatat, kemungkinan `--per-query 5`).
- Berikutnya: Tambah data bertarget (S2b) karena run-1 dinilai minim komentar judol.

### 2026-11-30 | S2: Implementasi scraper YouTube Data API v3
- Selesai: Menambahkan `ScrapingConfig` dan query default 6 kategori di `src/config.py`; membangun modul modular `src/scraping/api_retry.py`, `src/scraping/video_discovery.py`, `src/scraping/youtube_client.py`, `src/scraping/collector.py`, CLI `scripts/01_scrape.py`, serta 6 unit test *mock* di `tests/test_scraping.py`.
- File: `src/config.py`, `src/scraping/api_retry.py`, `src/scraping/video_discovery.py`, `src/scraping/youtube_client.py`, `src/scraping/collector.py`, `scripts/01_scrape.py`, `tests/test_scraping.py`, `README.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md`
- Status verifikasi: lolos uji *mock* dan statis (`pytest -v` 12/12 passed; `ruff check .` passed; `ruff format --check .` 25 files formatted; `scripts/01_scrape.py --help` & `run_all.py --stage scrape --dry-run` ok); scraping live ke YouTube Data API belum dijalankan.
- Berikutnya: Jalankan scraping awal ke YouTube Data API v3 (perhatikan kuota `search.list` = 100 unit/call) lalu lanjut ke S3 (`notebooks/01_data_understanding.ipynb` & modul EDA).

### 2026-11-26 | S1: Setup repositori, environment, dan konfigurasi awal
- Selesai: Inisialisasi Git, pembuatan `.venv` (Python 3.14.3), instalasi & pinning 14 pustaka inti + `ruff`/`pytest`, scaffolding direktori sesuai `AGENTS.md`, pembuatan `src/config.py`, `src/utils/`, `scripts/run_all.py`, `Makefile`, `pyproject.toml`, `README.md`, `docs/DECISIONS.md`, dan `tests/test_config.py`.
- File: `.gitignore`, `.env.example`, `requirements.txt`, `requirements-dev.txt`, `pyproject.toml`, `Makefile`, `README.md`, `src/config.py`, `src/utils/logging.py`, `src/utils/io.py`, `scripts/run_all.py`, `tests/test_config.py`, `docs/DECISIONS.md`, `docs/PROGRESS.md`
- Status verifikasi: lolos (`pytest -v` 6/6 passed; `ruff check .` passed; `ruff format --check .` 18 files formatted; `scripts/run_all.py --stage all --dry-run` ok; 14 library import ok)
- Berikutnya: Lanjut ke S2 (implementasi scraper YouTube Data API v3 di `src/scraping/` dan `scripts/01_scrape.py`) setelah `.env` diisi API key & salt.
