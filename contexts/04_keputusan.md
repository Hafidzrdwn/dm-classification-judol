# Keputusan Teknis Proyek

> **Status per 17 Desember 2026.** Keputusan yang berlaku adalah **D-012–D-033**.
> - **D-015 diubah oleh D-023:** pelabelan akhirnya dilakukan tiga anotator, manual lalu dibantu LLM dengan pemeriksaan ulang, bukan manual penuh. D-025 mencatat alasan overlap hanya dilabeli dua anotator. Antrean acak, overlap, dan kappa tetap berlaku; cutoff tidak terjadi karena antrean selesai.
> - **D-024** memindahkan dokumen proyek dari `docs/` ke `contexts/`. Path di entri lama sudah diarahkan ke lokasi baru (pemetaannya di `00_INDEX.md`).
> - **D-001–D-004** (arsitektur paket `src/`, `Makefile`/`run_all.py`, lokasi `reports/`) sudah digantikan struktur notebook (D-017, D-022). Entri lama tetap disimpan sebagai riwayat.
> - **D-005–D-011** (scraping) menjelaskan cara data dikumpulkan dan menjadi bahan BAB II. Pengumpulan data sudah selesai dan dibekukan (D-016).
> - **D-008 sebagian tidak berlaku lagi:** data YouTube kini dipakai lagi (D-012).
>
> Label "S1–S10" pada entri lama merujuk prompt versi lama, bukan skenario eksperimen S1–S5.

### D-001: Struktur subpaket modular mengikuti AGENTS.md
- Konteks: `contexts/02_spesifikasi.md` menyebut beberapa nama file datar di `src/` (seperti `src/scrape_youtube.py` dan `src/prepare.py`), sedangkan `AGENTS.md` memecah `src/` ke dalam subpaket berlapis (`utils`, `scraping`, `labeling`, `preprocessing`, `modeling`, `evaluation`) dengan entry point tipis di `scripts/`.
- Opsi yang dipertimbangkan:
  1. Mengikuti nama file datar pada `02_spesifikasi.md`.
  2. Mengikuti arsitektur subpaket berlapis pada `AGENTS.md` dan mengorkestrasi lewat `scripts/`.
- Keputusan: Menggunakan arsitektur subpaket modular sesuai `AGENTS.md` (disetujui orchestrator).
- Alasan: Memisahkan tanggung jawab antar-fase CRISP-DM secara tegas, mencegah import terbalik antar-lapisan, dan menjaga ukuran file tetap ringkas (<300 baris).

### D-002: Pemisahan requirements.txt dan requirements-dev.txt
- Konteks: Proyek membutuhkan library analisis/deploy (termasuk Streamlit Community Cloud) sekaligus tooling verifikasi lokal (`ruff`, `pytest`), serta dipasang di Windows dengan Python 3.14.3.
- Opsi yang dipertimbangkan:
  1. Mem-pin seluruh hasil `pip freeze` (termasuk sub-dependensi spesifik OS) ke satu `requirements.txt`.
  2. Mem-pin 14 dependensi utama di `requirements.txt` dan memisahkan `ruff` + `pytest` di `requirements-dev.txt`.
- Keputusan: Memisahkan `requirements.txt` (14 library inti terpin versi aktual) dan `requirements-dev.txt`.
- Alasan: Menjaga reproduktibilitas versi library inti sekaligus menghindari konflik paket khusus Windows saat deploy ke Streamlit Community Cloud (Linux).

### D-003: Orkestrasi ganda Makefile dan scripts/run_all.py
- Konteks: `AGENTS.md` mencantumkan `Makefile`, sedangkan `make` belum terpasang di Windows PowerShell lokal dan `02_spesifikasi.md` membolehkan `Makefile` atau `run_all.py`.
- Opsi yang dipertimbangkan:
  1. Hanya menyediakan `Makefile`.
  2. Hanya menyediakan `scripts/run_all.py`.
  3. Menyediakan keduanya (`Makefile` + `scripts/run_all.py`).
- Keputusan: Menyediakan `Makefile` dan `scripts/run_all.py` sekaligus (disetujui orchestrator).
- Alasan: Pengguna Windows dapat langsung menjalankan pipeline lewat `python scripts/run_all.py` tanpa menginstal `make`, sementara dokumentasi dan kompatibilitas target `make` tetap terjaga.

### D-004: Lokasi standar artefak evaluasi di reports/tables/ dan konfigurasi pyproject.toml
- Konteks: `AGENTS.md` menyiapkan subdirektori `reports/figures/` dan `reports/tables/`, serta mewajibkan `pytest` dan `ruff`.
- Opsi yang dipertimbangkan:
  1. Menaruh CSV hasil langsung di `reports/` tanpa konfigurasi tool terpusat.
  2. Menaruh tabel hasil (`cv_results.csv`, `test_metrics.json`, `indobert_preds.csv`) di `reports/tables/` dan menambahkan `pyproject.toml`.
- Keputusan: Memusatkan path output tabel di `reports/tables/` pada `src/config.py` dan menambah `pyproject.toml` untuk setting `pytest` dan `ruff`.
- Alasan: Menjaga direktori `reports/` rapi sesuai `AGENTS.md` serta memastikan `pytest` dan `ruff` berjalan konsisten di Windows maupun CI tanpa manipulasi `PYTHONPATH` manual.

### D-005: Pemisahan modul scraping, penanganan textOriginal, dan checkpoint inkremental
> **Tidak berlaku lagi** sejak D-008 (objek pindah ke TikTok; kode YouTube dihapus). Prinsip teks asli utuh, hash identitas, dan checkpoint inkremental tetap dipakai.
- Konteks: Pengumpulan data YouTube Data API v3 membutuhkan ketahanan terhadap `quotaExceeded`, `commentsDisabled`, error transien, pengambilan *replies*, privasi penulis, dan batasan panjang file (<300 baris).
- Opsi yang dipertimbangkan:
  1. Menyatukan seluruh logic API, retry, discovery, comment pagination, dan checkpoint dalam satu file besar `src/scrape_youtube.py`.
  2. Memecah menjadi `api_retry.py`, `video_discovery.py`, `youtube_client.py`, dan `collector.py` di `src/scraping/` dengan entry point CLI tipis di `scripts/01_scrape.py`.
- Keputusan: Memilih opsi modular di `src/scraping/`, mengambil `textOriginal` dengan `textFormat="plainText"`, mengambil `replies` inline plus paginasi `comments.list` jika terpotong, menyimpan `channel_id` milik video dan `author_hash` milik pengomentar (`SHA-256` + salt), serta menyimpan progres di `data/raw/_scrape_checkpoint.json` secara inkremental per query/video.
- Alasan: Memenuhi batasan ukuran modul `AGENTS.md`, mencegah kehilangan kuota saat terputus, menjaga keutuhan teks asli tanpa HTML/normalisasi dini, dan menghindari pengumpulan PII (`authorDisplayName`/foto).

### D-006: Sampling bertarget dua tahap (probe lalu harvest) via API resmi
> **Implementasi YouTube tidak berlaku lagi** sejak D-008. Prinsip "keyword hanya untuk memilih video, bukan label/fitur" tetap berlaku dan diteruskan di D-010.
- Konteks: Run-1 (60 video dari query umum, 150 komentar/video) diperkirakan menghasilkan sedikit komentar `judol` karena video dipilih tanpa memeriksa apakah kolom komentarnya diserbu spam, sedangkan target Blueprint `judol` ≥1.000.
- Opsi yang dipertimbangkan:
  1. Menambah query umum saja (boros `search.list` 100 unit, hasil tetap acak).
  2. `commentThreads.list` dengan `searchTerms` keyword: hanya mengambil komentar yang cocok keyword.
  3. Scraping browser (Playwright/Chromium mode tamu) tanpa API.
  4. Probe-then-harvest: kumpulkan banyak kandidat murah (`search.list` dengan filter `order`/`videoDuration`/`eventType`, perluasan channel via `playlistItems.list`, statistik via `videos.list`), cek 1 halaman komentar per video (1 unit), lalu harvest penuh hanya video dengan kepadatan indikator judol tertinggi.
- Keputusan: Opsi 4 (disetujui orchestrator).
- Alasan: Opsi 2 membuat kelas `judol` identik dengan "komentar yang mengandung keyword" sehingga model hanya mempelajari keyword (sirkular, varian tersamar tak terambil). Opsi 3 melanggar ToS YouTube (akses otomatis di luar API), menghindari pemblokiran secara sengaja, menambah dependensi, dan melemahkan klaim sumber data resmi di laporan. Opsi 4 memakai keyword **hanya untuk memilih video**; seluruh komentar video terpilih diambil apa adanya dan label tetap manual (Aturan Emas #3). Indikator (NFKC, leetspeak, huruf diulang, huruf berspasi, pola nama situs `huruf+angka-kembar`/`4d`, simbol Mathematical Alphanumeric) **tidak boleh** dipakai sebagai label maupun fitur model. Konsekuensi yang wajib ditulis di Batasan/BAB II: sampling purposive, sehingga prevalensi kelas di dataset bukan prevalensi YouTube; seluruh calon video yang dicek dan skornya terekam di `data/raw/video_probes.csv` sebagai jejak audit.

### D-007: Hasil run bertarget di-append ke file mentah yang sama
- Konteks: Aturan Emas #6 menyatakan `data/raw/` immutable, sedangkan `merge_and_save_csv` menulis ulang `videos.csv`/`comments_raw.csv` saat menambah baris baru.
- Opsi yang dipertimbangkan:
  1. File terpisah per run (`*_targeted.csv`) yang digabung saat load.
  2. Append ke `videos.csv` dan `comments_raw.csv` yang sudah ada (baris lama tidak diubah, hanya baris baru ditambahkan).
- Keputusan: Opsi 2 (keputusan eksplisit orchestrator; run-1 dianggap uji coba).
- Alasan: Satu file mentah lebih sederhana untuk dikumpulkan dan di-load. Asal-usul baris tetap bisa ditelusuri lewat kolom `query` di `videos.csv` (query bertarget atau `channel_uploads:<channel_id>`) dan `video_probes.csv`. File berawalan `_` (`_targeted_candidates.csv`, `_targeted_checkpoint.json`) adalah state internal untuk resume, bukan dataset.
- Pembaruan (D-008): prinsip append-only tetap berlaku untuk data TikTok via `append_new_rows` (`src/utils/io.py`); asal-usul baris ditelusuri lewat kolom `source` (`search:<query>`/`hashtag:<tag>`) dan `video_probes.csv`; state internal kini `_candidates.csv` dan `_scrape_checkpoint.json`.

### D-008: Objek studi kasus dialihkan dari YouTube ke TikTok
- Konteks: Run uji coba YouTube (82 video, 11.094 komentar) memberi indikasi kepadatan judol rendah (perkiraan indikator ~400–500 sebelum label, di bawah target ≥1.000). Pemantauan Komdigi menempatkan TikTok sebagai platform dengan sebaran spam judol terbesar (35%) dan YouTube 10%.
- Opsi yang dipertimbangkan:
  1. Tetap YouTube dan memperbaiki sampling bertarget.
  2. TikTok via Research API resmi.
  3. Hybrid: YouTube utama + set uji TikTok yang dikumpulkan manual.
  4. TikTok via scraping halaman web dengan Playwright.
- Keputusan: Opsi 4 (keputusan eksplisit orchestrator, dengan persetujuan dosen untuk tugas non-komersial).
- Alasan: Objek dengan sebaran spam terbesar memperkuat relevansi BAB I. Research API (opsi 2) saat dicek hanya tersedia untuk institusi akademik non-profit di AS/Eropa dan butuh persetujuan berminggu-minggu, tidak masuk jadwal. Konsekuensi yang wajib ditulis di laporan: data bukan dari API resmi, ada risiko pelanggaran ketentuan layanan TikTok, sehingga batas etis di D-009 dipegang ketat. Kode YouTube dihapus (orchestrator memilih hapus tanpa snapshot git); data YouTube dipindah ke `data/archive/youtube/` dan tidak dipakai pipeline.

### D-009: Playwright berjendela, tanpa pengelabuan anti-bot, CAPTCHA diselesaikan manusia
- Konteks: Uji kelayakan 3 Desember 2026: mode headless langsung mendapat puzzle CAPTCHA dan komentar tidak termuat; mode berjendela memuat pencarian (12 video/halaman), hashtag (30 video/halaman), dan komentar (20/halaman) tanpa CAPTCHA pada uji awal.
- Opsi yang dipertimbangkan:
  1. Headless + teknik stealth (penyamaran sidik jari, rotasi proxy, pemecah CAPTCHA, pemalsuan tanda tangan request).
  2. Memanggil endpoint internal TikTok langsung dengan request buatan sendiri.
  3. Browser berjendela yang membaca respons yang dimuat halaman itu sendiri, dengan jeda sopan; CAPTCHA ditunggu untuk diselesaikan manusia atau scraper berhenti.
- Keputusan: Opsi 3.
- Alasan: Opsi 1 dan 2 berarti mengakali proteksi platform; ini tidak etis dan rapuh. Opsi 3 berperilaku seperti pengguna biasa, tidak memalsukan apa pun, dan berhenti jika diblokir. URL video memakai `@_/video/<id>` (diuji: TikTok mengarahkan ke video yang benar) sehingga handle kreator tidak perlu disimpan. Identitas pengomentar/kreator hanya disimpan sebagai `author_hash`/`creator_hash` (SHA-256 + salt). Library baru: `playwright==1.65.3` di `requirements-scrape.txt` agar deploy Streamlit tidak ikut berat.

> **Pembaruan (D-011):** opsi 2 kini dipakai dalam bentuk terbatas untuk komentar saja: endpoint komentar ternyata tidak memakai tanda tangan, dan permintaan dikirim dari dalam sesi browser yang sama. Batas lain tetap: tanpa stealth, proxy, UA palsu, atau pemecah CAPTCHA.

### D-010: Satu kunjungan per video — probe 60 komentar lalu simpan jika lolos
- Konteks: Tanpa API tidak ada kuota, tetapi setiap kunjungan halaman memakan waktu dan menambah risiko pembatasan. TikTok web mengurutkan komentar berdasarkan relevansi, sehingga spam ber-like rendah cenderung tidak berada di urutan teratas.
- Opsi yang dipertimbangkan:
  1. Dua tahap seperti D-006 (probe semua, lalu kunjungi ulang yang lolos).
  2. Satu kunjungan: baca komentar sampai ukuran sampel probe, beri skor; jika lolos, lanjut scroll sampai batas maksimal, jika tidak, tinggalkan.
- Keputusan: Opsi 2, sampel probe 60 komentar (3 halaman), ambang sama dengan D-006 (≥3 komentar ter-flag dan ≥3%), maks 500 komentar per video.
- Alasan: Setengah jumlah kunjungan dibanding opsi 1. Indikator diperkuat berdasarkan temuan data YouTube (huruf Sirilik/Yunani mirip Latin, akhiran nama situs `toto/togel/hoki/win/slot/bet`, angka bergaya unicode, varian `gacir`); tetap **hanya** untuk memilih video, bukan label atau fitur. Komentar video yang tidak lolos tidak disimpan; skornya tercatat di `video_probes.csv` sebagai jejak audit.
- Pembaruan (D-011): sampel probe kini 2 halaman endpoint (50 per halaman); `min_comment_count` diturunkan dari 50 ke 20 karena video padat judol hasil query jargon umumnya kecil (±30–110 komentar).

### D-011: Mengadopsi pendekatan rekan tim — query jargon judol + endpoint komentar dalam sesi
- Konteks: Run percobaan D-010 dengan query topik umum (video lucu, prank, hashtag hiburan) memberi skor probe 0–1,7% sehingga tidak ada video yang lolos. Repo rekan tim (`judol-classification-dm`, eksperimen terpisah) berhasil mendapat komentar judol. Analisis read-only datanya (22 video, 311 komentar) menunjukkan seluruh 14 komentar ter-flag berasal dari **satu** video hasil query `maxwin`; semua query topik umum 0. Jadi faktor penentunya adalah **query**, bukan teknik scraping. Rekan tim juga menemukan bahwa endpoint `/api/comment/list/` bisa diminta langsung tanpa tanda tangan dan tanpa membuka halaman video.
- Opsi yang dipertimbangkan:
  1. Menyalin implementasi rekan tim apa adanya: headless, User-Agent Chrome ditetapkan manual, `urllib` di luar browser, proxy opsional `TIKTOK_PROXY`, URL video memuat handle kreator, simpan semua komentar tanpa probe.
  2. Mengambil dua idenya yang terbukti (query jargon judol dan endpoint komentar) ke arsitektur yang ada: endpoint diminta lewat `context.request` dari sesi browser yang sama, tanpa proxy dan tanpa UA palsu, dengan privasi `@_`/hash dan gate probe tetap berlaku.
- Keputusan: Opsi 2.
- Alasan: Uji kelayakan live (3 Desember 2026): query `maxwin`/`rtp` menghasilkan video dengan 12–15 komentar ter-flag dari ±31–35 komentar. Smoke test end-to-end dengan kode baru (query `maxwin`, `scatter`, hashtag `gacor`; output ke folder sementara, bukan `data/raw/`): 79 kandidat, 8 video diprobe, 6 lolos, 1.461 komentar tersimpan, 147 ter-flag indikator (bukan label); semua URL `@_`, `author_hash` terisi, tanpa ID duplikat. Tanpa membuka halaman video, CAPTCHA halaman video tidak lagi muncul dan proses jauh lebih cepat. Proxy tidak diambil karena fungsinya menghindari pembatasan IP; UA manual tidak perlu karena permintaan memakai browser sendiri. Pencarian TikTok memblokir kata eksplisit (`slot`, `judol`, `slot gacor`), sedangkan jargon (`maxwin`, `rtp`, `gacor`, `scatter`) lolos. Keterbatasan yang wajib ditulis: endpoint hanya mengembalikan sebagian komentar (mis. 127 dari 6.800 yang tercatat); sampling makin purposive, jadi prevalensi `judol` di dataset jauh di atas prevalensi TikTok. Topik umum tetap disertakan sebagai pembanding, dan kelas `normal` tetap melimpah karena ±90% komentar di video terpilih tidak ter-flag.

### D-012: Kembali ke klasifikasi biner judol vs umum, YouTube + TikTok digabung
- Konteks: Konsultasi dosen 11 Desember 2026 menetapkan kasus final, yaitu klasifikasi biner komentar `judol` vs `umum` dari YouTube dan TikTok, digabung menjadi satu dataset. Rancangan sebelumnya:
  - 3 kelas, hanya TikTok (D-008), macro-F1, 5 model + IndoBERT.
  - Proyek terpisah `..\FP_DM`: modus penipuan, 7 kelas.
- Opsi yang dipertimbangkan:
  1. Mempertahankan 3 kelas TikTok.
  2. Biner, YouTube + TikTok digabung, `platform` sebagai metadata.
- Keputusan: Opsi 2.
- Alasan:
  - Arahan dosen (d).
  - Data mendukung (b): kedua file mentah sudah ada (YouTube 11.094 dan TikTok 3.227 baris). Rasio indikator judol berbeda jauh, 6,76% vs 13,54% (indikator, bukan label), sehingga platform layak dibandingkan sebagai temuan.
  - Kelas `spam_lain` digabung ke `umum`, karena pertanyaan penelitian berfokus pada judol.
  - D-008 sebagian tidak berlaku lagi: data YouTube kini dipakai.
  - `platform` tidak dijadikan fitur. Alasannya: cara pengumpulan berbeda (TikTok lewat jargon judol, YouTube lewat topik umum), sehingga platform bisa menjadi jalan pintas yang mencerminkan cara sampling, bukan isi komentar.

### D-013: Ketidakseimbangan kelas sebagai objek penelitian; skenario S1–S5 dan metrik
- Konteks: Arahan dosen: imbalance tidak dipaksa hilang. Hasil akhirnya berupa temuan dan rekomendasi. Minimal 2 skenario, target 3–4. Satu faktor per perbandingan.
- Opsi yang dipertimbangkan:
  1. Langsung membandingkan banyak model/teknik sekaligus.
  2. Skenario berjenjang dari RQ, masing-masing hanya berbeda satu faktor dari pembandingnya.
- Keputusan: Opsi 2. Skenarionya:
  - S1: TF-IDF + LR tanpa penanganan, dibandingkan dengan Dummy (RQ1).
  - S2: `class_weight='balanced'` (RQ2).
  - S3: SMOTE di dalam fold (RQ2).
  - S4: LinearSVC + penanganan terbaik (RQ3, jika waktu cukup).
  - S5: normalisasi NFKC + huruf dispasi (bersyarat).
  - Metrik utama F1 judol; pendukung recall/precision judol, PR-AUC, macro-F1. Accuracy hanya acuan berdampingan dengan Dummy.
  - Hyperparameter default dan sama di semua skenario.
- Alasan:
  - Tujuan/RQ (a) dan arahan dosen (d).
  - Data (b): judol (indikator) ±6,85% setelah dedup, sehingga accuracy menyesatkan (Dummy ±93%).
  - SMOTE layak karena proxy ±567 judol per fold-train, jauh di atas `k_neighbors=5`.
  - Random undersampling ditolak karena membuang ±11 ribu komentar umum asli.
  - S5 bersyarat karena didasari 554 komentar bersinyal kuat (huruf bergaya/homoglyph) yang memecah token TF-IDF. Syaratnya pola ini terkonfirmasi pada data berlabel.
  - Penyesuaian threshold bukan skenario. Hanya dipakai jika recall dan precision sangat timpang, dan dipilih dari prediksi out-of-fold di train.

### D-014: Dedup sebelum split, split stratified label + platform, dan pengukuran kebocoran templat
- Konteks: Audit 11 Des menemukan beberapa hal (indikator, bukan label):
  - 44,9% baris YouTube-judol berada dalam kelompok duplikat (YouTube-umum 7,4%).
  - Setelah dedup exact, 8,4% judol masih berbagi templat yang hanya beda @mention/angka.
  - Rancangan lama memakai near-duplicate cluster + StratifiedGroupKFold.
- Opsi yang dipertimbangkan:
  1. Dedup exact setelah normalisasi sederhana (huruf kecil + spasi), lalu split stratified label + platform (aturan dosen).
  2. Menambah near-duplicate clustering + group split.
- Keputusan: Opsi 1, ditambah **pengukuran** kebocoran templat sebagai temuan:
  - porsi judol di test yang templatnya juga ada di train;
  - F1 judol pada subset templat baru.
  - Templat = NFKC + huruf kecil, @mention dibuang, angka → 0, tanda baca dibuang.
- Alasan:
  - Aturan dosen (d).
  - Opsi 2 mengubah logika split di luar aturan dan menambah kompleksitas yang belum terbukti dibutuhkan.
  - Pengukuran tetap menjawab risiko duplikat (b) secara jujur tanpa melanggar aturan.
  - Dedup global dengan prioritas `yt` → `tt` → `tt_rekan` (39 teks muncul di kedua platform).
  - Dedup dilakukan **sebelum pelabelan** agar tenaga pelabel tidak terbuang pada teks kembar.

### D-015: Strategi pelabelan: manual penuh, antrean acak, kappa overlap, cutoff
- Konteks:
  - Belum ada label sama sekali, padahal label adalah jalur kritis menuju tenggat 17 Des.
  - Panduan dosen: label dari kata kunci harus divalidasi, dan label manual lebih kuat.
  - Sampel acak indikator TikTok banyak positif palsu (deposito bank, "campaign RTP", "jackpot" berbahasa asing). Jadi indikator **tidak** layak menjadi label.
- Opsi yang dipertimbangkan:
  1. Label manual penuh ±12.926 komentar.
  2. Label dari indikator + validasi kappa.
  3. Subset manual.
- Keputusan: Opsi 1, dengan pengaman cutoff:
  - Antrean diacak (seed 42), dibagi tiga per platform, dikerjakan berurutan, dan indikator disembunyikan.
  - 150 overlap dilabeli Fajar dan Fawwaz terpisah untuk Cohen's Kappa. Sampel overlap ±50% berindikator agar kappa tidak didominasi kelas umum.
  - Status `buang` (bahasa asing/tidak bermakna) dan `ragu`.
  - **Cutoff Minggu 13 Des 21:00.** Komentar yang sudah dilabeli saat cutoff adalah sampel acak, sehingga opsi 3 otomatis menjadi fallback tanpa bias.
  - Jika cutoff memotong antrean, 150 baris overlap (diperkaya indikator) dikeluarkan dari dataset model tetapi tetap dipakai untuk kappa.
- Alasan:
  - Aturan Emas label manusia dan arahan dosen (d).
  - Data (b): indikator tidak andal di TikTok.
  - Antrean acak menjaga rasio imbalance alami walaupun pelabelan tidak selesai, sehingga RQ1 tetap valid.
  - Perbandingan indikator vs label manual dicatat sebagai temuan opsional (aturan 8).

### D-016: Data dibekukan; sumber yang dipakai
- Konteks:
  - PROGRESS 3 Des berencana scraping ulang TikTok.
  - Rekan tim punya 311 komentar TikTok (`judol-classification-dm`), 35 di antaranya beririsan dengan data EAS.
  - Folder `..\FP_DM` berisi data YouTube untuk kasus penipuan.
- Opsi yang dipertimbangkan:
  1. Scraping ulang/tambahan.
  2. Bekukan data yang ada, ditambah komentar rekan yang tidak beririsan.
  3. Ditambah data FP_DM.
- Keputusan: Opsi 2. Sumber datanya:
  - `yt` (11.094 baris);
  - `tt` (3.227);
  - `tt_rekan` (276 setelah membuang irisan `comment_id`, tanpa kolom identitas).
  - Data FP_DM tidak dipakai. Scraping ulang TikTok dibatalkan.
- Alasan:
  - Tenggat 17 Des. Jumlah data sudah cukup untuk RQ (proxy ±709 judol di train).
  - Data FP_DM berasal dari populasi video yang berbeda (kanal penipuan).
  - `tt_rekan` kecil, tetapi tetap komentar asli dari platform yang sama. Prioritasnya terakhir saat dedup, dan kolomnya dipetakan ke skema gabungan tanpa identitas.

### D-017: Struktur target berbasis notebook; `data/labeled/` dipertahankan
- Konteks:
  - Prompt refactor (`contexts/prompts/prompt_refactor_arsitektur.md`) menargetkan notebook 00–04, `results/tables`, `results/figures`, dan `src/utils.py` opsional.
  - Kode sekarang berupa paket `src/` berlapis untuk scraping; `run_all.py`/`Makefile` merujuk skrip yang tidak ada.
- Opsi yang dipertimbangkan:
  1. Mempertahankan paket `src/` + `scripts/`.
  2. Notebook sebagai alur utama, dengan komunikasi antar-notebook lewat CSV.
- Keputusan: Opsi 2, dikerjakan oleh prompt refactor (bukan di tugas dokumen ini):
  - `data/labeled/` dipertahankan untuk antrean dan file label isian manusia.
  - Data YouTube dipindah dari `data/archive/youtube/` ke `data/raw/` saat refactor, dengan isi tidak diubah.
- Alasan:
  - Arahan dosen (d): Jupyter Notebook lokal, satu notebook per tahap CRISP-DM, dan alur laporan bisa ditelusuri ke sel.
  - Label manusia bukan turunan kode, sehingga harus terpisah dari `processed/` yang bisa dibuat ulang.

### D-018: Streamlit wajib dalam versi minimal yang hanya membaca `results/`
- Konteks:
  - Revisi 11 Des sempat menandai Streamlit "menunggu konfirmasi", karena arahan konsultasi menaruh dashboard/deployment di luar cakupan.
  - Panduan FP resmi (`docs/Panduan Final Project Data Mining [UPDATED].pdf`) bagian B.4 menyatakan: "Hasil EDA dan hasil akhir analisis/modeling **wajib** ditampilkan melalui aplikasi Streamlit", dengan link dikumpulkan dalam PDF terpisah.
  - Bobot Streamlit 10, ditambah 5 untuk kelengkapan (dataset, file Python, dan link Streamlit).
- Opsi yang dipertimbangkan:
  1. Tanpa Streamlit.
  2. Streamlit lengkap dengan demo prediksi live (model tersimpan).
  3. Streamlit minimal: halaman ringkasan, EDA, hasil skenario, dan temuan, yang hanya membaca CSV/grafik di `results/`.
- Keputusan: Opsi 3. Pemiliknya Fajar (`contexts/07_panduan_tim.md`), di-deploy ke Streamlit Community Cloud.
- Alasan:
  - Opsi 1 melanggar luaran wajib panduan resmi (d) dan kehilangan hingga 15 poin.
  - Opsi 2 melampaui syarat panduan (yang hanya meminta visualisasi EDA dan hasil akhir) serta arahan konsultasi. Opsi ini juga butuh model tersimpan, padahal antar-notebook dilarang memakai pickle.
  - Membaca `results/` menjamin angka Streamlit identik dengan laporan, sesuai kriteria konsistensi panduan.
  - Folder `data/` tidak dibaca, karena tidak di-commit dan berisi teks pengguna.

### D-019: Data TikTok rekan tim digabung ke file TikTok proyek; folder rekan dihapus
- Konteks:
  - D-016 memakai komentar rekan tim (`judol-classification-dm`, 311 baris; 35 `comment_id` beririsan dengan data proyek) sebagai sumber ketiga `tt_rekan`.
  - Orchestrator meminta (11 Des) agar data itu disatukan dengan file TikTok proyek tanpa duplikasi, lalu folder rekan dihapus.
  - File mentah rekan memuat handle kreator TikTok: `channel_id` di 311/311 baris dan `video_url` di 22/22 video.
- Opsi yang dipertimbangkan:
  1. Mempertahankan tiga sumber terpisah.
  2. Menambahkan baris rekan yang belum ada ke `data/raw/comments_raw.csv` dan `videos.csv`, append-only seperti D-007.
- Keputusan: Opsi 2 (keputusan eksplisit orchestrator). Hasilnya:
  - Ditambahkan 276 komentar dan 17 video. 35 komentar kembar (teksnya identik 100%) dan video yang sudah ada dilewati.
  - Pemetaan kolom:
    - `video_title` → `video_desc`;
    - handle → `creator_hash` (SHA-256 dengan salt proyek; handle tidak disimpan);
    - `video_url` → `https://www.tiktok.com/@_/video/<id>`;
    - `source` → `rekan:search:<query>`;
    - `video_category` dari query: maxwin → jargon_judol, berita viral → berita, sepak bola indonesia → olahraga, musik indonesia → musik, game mobile legend → gaming, film terbaru → hiburan, kesehatan → edukasi.
  - Kolom yang tidak tersedia dibiarkan kosong: `parent_comment_id`, `comment_count`, `play_count`, waktu terbit video.
  - Baris ditulis sebagai teks tambahan di akhir file. Byte lama terverifikasi tidak berubah (SHA-256 prefiks sama). `comment_id` dan `video_id` unik, dan tidak ada handle yang tersimpan.
  - Folder `judol-classification-dm/` dihapus. Kodenya masih ada di remote GitHub repo tersebut.
- Alasan:
  - Arahan orchestrator (d).
  - Satu file per platform menyederhanakan dedup (prioritas `yt` → `tt`), log cleaning, dan bentuk dataset luaran.
  - Asal baris tetap bisa dilacak lewat awalan `rekan:` pada `source`.
  - Privasi lebih baik daripada file rekan asli, karena handle diganti hash.
  - Konsekuensinya, angka audit dihitung ulang (spesifikasi §3.2): 14.597 mentah → 13.162 setelah dedup. Judol (indikator) tetap 886, karena ke-14 komentar berindikator rekan seluruhnya termasuk 35 yang kembar.
- Pembaruan untuk entri lama:
  - D-014: prioritas dedup kini `yt` → `tt`.
  - D-016: sumber `tt_rekan` kini menjadi bagian dari `tt`.

### D-020: Dataset luaran dikumpulkan per platform, apa adanya
- Konteks:
  - Panduan FP B.2 meminta dataset mentah sebelum Data Preparation (csv/xml/json) yang sesuai dengan kode load.
  - Setelah D-019, file mentahnya: komentar YouTube, komentar TikTok, dua file `videos`, dan file label manual.
- Opsi yang dipertimbangkan:
  1. File per platform apa adanya.
  2. Satu file mentah gabungan yang dibuat di tahap pengumpulan data, ditambah file label.
- Keputusan: Opsi 1 (keputusan orchestrator, 11 Des). Isinya:
  - `FP-DM-C-01-DATASET-1` komentar YouTube, `-2` komentar TikTok, `-3`/`-4` daftar video, dan file label dengan nomor berikutnya.
  - Isinya byte-identik dengan file yang dimuat notebook; hanya namanya yang diganti.
  - READ-ME memetakan nama luaran ke path di kode.
- Alasan:
  - Paling setia pada definisi "mentah" di panduan (d). Penggabungan platform tetap menjadi langkah pertama Data Preparation di notebook 02, sehingga bisa ditelusuri.
  - Tidak ada handle di file luaran:
    - TikTok: identitas sudah di-hash (D-019).
    - YouTube: hanya menyimpan `channel_id` milik video (D-005), bukan identitas pengomentar.

### D-021: Kode scraping YouTube direkonstruksi dari log sesi dan diarsipkan bersama kode TikTok di `scraping/`
- Konteks:
  - Panduan FP meminta semua proses di laporan, termasuk pengumpulan data, bisa ditelusuri ke kode yang dikumpulkan.
  - Kode scraping YouTube (`api_retry`, `youtube_client`, `video_discovery`, `video_catalog`, `collector`, `targeted*`) dihapus dari repo saat pivot ke TikTok (D-008) tanpa snapshot. Commit lama ada di `.git` yang sudah dibuang.
  - Data YouTube kembali dipakai (D-012), sehingga kodenya dibutuhkan lagi.
- Opsi yang dipertimbangkan:
  1. Memulihkan `.git` lama dari Recycle Bin.
  2. Merekonstruksi dari log sesi pengembangan Claude 2 Des.
  3. Cukup mendokumentasikan di notebook 00 dan mengakuinya sebagai keterbatasan.
- Keputusan: Opsi 2 (keputusan orchestrator, 11 Des).
  - Seluruh operasi tulis/edit file di log diputar ulang sampai saat file dihapus, lalu dirapikan ulang dengan `ruff format`, sama seperti alur aslinya.
  - Konfigurasi era YouTube diambil dari pembacaan file terakhir sebelum bagian YouTube dihapus.
  - Kodenya disimpan di `scraping/youtube/`, berdampingan dengan kode TikTok yang dipindah apa adanya ke `scraping/tiktok/`.
  - `scraping/file_io.py` dipakai bersama: versi era YouTube adalah subset dari versi sekarang.
  - `scraping/youtube/judol_probe.py` sengaja dipertahankan dalam versi lama, karena itulah indikator yang dipakai saat video YouTube dipilih.
- Alasan:
  - Kebutuhan keterlacakan dari panduan (d). Opsi 2 tidak bergantung pada file yang mungkin sudah hilang.
  - Kecocokan rekonstruksi dengan data sudah diuji:
    - skema kolom keempat file YouTube (`comments`, `videos`, `video_probes`, kandidat) sama persis dengan header data mentah;
    - seluruh 82 nilai `query` di `yt_videos.csv` cocok dengan daftar kueri di konfigurasi hasil rekonstruksi (60 video mode `all`, 22 video mode `targeted`);
    - semua import antar-modul ter-resolve, pyflakes bersih, dan CLI `--help` berjalan.
  - Keterbatasan (dicatat di spesifikasi §7): ini versi terakhir sebelum dihapus, sehingga perubahan kecil di tengah sesi scraping tidak bisa dipastikan.

### D-022: Hasil refactor arsitektur: struktur akhir, nama data mentah, dan isi `src/utils.py`
- Konteks: Prompt refactor arsitektur sederhana. Kode lama berbentuk aplikasi (17 class/dataclass, config 261 baris, CLI, test suite) yang hanya melayani scraping yang sudah dibekukan, sedangkan alur analisis (notebook) belum ada.
- Opsi yang dipertimbangkan:
  1. Mempertahankan paket `src/` + `scripts/` dan menambah notebook di atasnya.
  2. Notebook sebagai alur utama, `src/utils.py` hanya untuk fungsi bersama, dan kode scraping sebagai arsip terpisah.
- Keputusan: Opsi 2 (disetujui orchestrator, 11 Des). Rinciannya:
  - **Dihapus** (tetap ada di riwayat `main`): `src/config.py`, `src/utils/`, paket kosong `src/{labeling,preprocessing,modeling,evaluation}`, `scripts/`, `tests/`, `Makefile`, `pyproject.toml`, `requirements-dev.txt`, `requirements-scrape.txt`, `app/`, `models/`, `reports/`.
  - **Data mentah** di `data/raw/` diberi awalan platform:
    - YouTube: `yt_comments_raw.csv`, `yt_videos.csv`, `yt_video_probes.csv`;
    - TikTok: `tt_comments_raw.csv`, `tt_videos.csv`, `tt_video_probes.csv`.
    File state resume dipindah ke `data/arsip_scraping/`. File dipindah biasa (bukan `git mv`, karena `data/` tidak dilacak git), dan isinya byte-identik (SHA-256 sebelum = sesudah, 11/11 file).
  - **`src/utils.py`** berisi `detect_signals` dan fungsi bantunya, dengan konstanta indikator sebagai variabel modul dan hasil berupa dict. Fungsi ini dipakai notebook 01 (EDA indikator), 02 (sampel overlap), dan 04 (penanda teks tersamar).
  - **`requirements.txt`**:
    - ditambah `imbalanced-learn`, `notebook`, `ipykernel`, `nbconvert`;
    - dibuang `emoji`, `plotly`, `joblib`, `rapidfuzz`, `datasketch`, `shap`;
    - `python-dotenv`, `playwright`, dan `google-api-python-client` pindah ke `scraping/requirements.txt`.
  - **Notebook**: 00 (arsip scraping, `JALANKAN_SCRAPING = False`) dan kerangka 01–04 sesuai prompt P1–P16. Kartu skenario S1–S5 disalin dari spesifikasi §5.3.
- Alasan:
  - Arahan dosen (d): notebook lokal per tahap CRISP-DM dan alur yang bisa ditelusuri.
  - Kebutuhan keterlacakan kode pengumpulan data (d, D-021).
  - Logika indikator tidak berubah: hasil `src/utils.detect_signals` identik dengan `judol_probe` lama pada seluruh 14.597 komentar mentah, begitu juga ringkasan probe untuk 122 video. Dengan begitu, angka audit indikator di spesifikasi §3.2 tetap berlaku.

### D-023: Pelabelan oleh tiga anotator, manual lalu dibantu LLM dengan pemeriksaan ulang; semua label dipakai
*(Diperbarui 2026-12-17 setelah klarifikasi pengguna. Sebelumnya tertulis "manual + LLM" seolah-olah LLM pelabel terpisah dan hasilnya tidak diperiksa.)*
- Konteks:
  - Pelabelan selesai 17 Des 2026, di hari tenggat. Sumber: dari pengguna, 2026-12-17.
  - **Anotatornya tiga orang** (Hafidz, Fajar, Fawwaz). LLM bukan anotator keempat, tetapi alat bantu setiap anotator.
  - Prosesnya per anotator, pada antreannya sendiri:
    1. Melabeli manual minimal sekitar 1.500 komentar. Pengerjaannya tidak selalu berurutan: kadang melompat, mulai dari bawah, atau mengisi bagian tengah.
    2. Membuka web Gemini (model "Neon", effort high), mengunggah CSV yang sudah dilabeli manual dan panduan pelabelan (`07_panduan_tim.md` §3), lalu memberi prompt berisi jumlah baris yang sudah dan belum dilabeli. Gemini diminta mempelajari pola dari label manual dan melabeli baris yang kosong (*few-shot in-context learning*).
    3. **Memeriksa ulang dan mengoreksi semua label usulan Gemini.**
  - Tidak ada penanda per baris yang membedakan label langsung dan label yang awalnya diusulkan Gemini.
  - Overlap 150 dilabeli manual penuh dan terpisah: Fawwaz 4 menit 48 detik, Fajar 5 menit 12 detik.
  - Hal ini menyimpang dari Aturan Emas 3 versi lama ("label hanya dari manusia, tidak dari LLM") dan dari D-015 (manual penuh).
- Nama teknik untuk laporan:
  - *LLM-assisted annotation* dengan verifikasi manusia (*human-in-the-loop*).
  - LLM memberi label awal (*pre-annotation*) lewat *few-shot prompting*, dengan contoh dari label manual anotator dan pedoman anotasi.
- Opsi yang dipertimbangkan:
  1. Hanya memakai baris manual. Tidak bisa dilakukan, karena tidak ada penanda dan urutannya tidak berurutan.
  2. Memakai semua label, mengubah Aturan Emas 3, dan menulis teknik pelabelan dengan jujur di laporan.
  3. Memakai semua label, tetapi memvalidasi label LLM terhadap label manusia lebih dulu.
- Keputusan: Opsi 2 (keputusan orchestrator).
- Alasan dan konsekuensi:
  - Tenggat hari ini (d), dan opsi 1 tidak bisa dijalankan (b).
  - Setiap label akhirnya disetujui anotator manusia, jadi label tetap berasal dari manusia, dengan LLM sebagai alat bantu.
  - Aturan Emas 3 diubah: agent tetap tidak boleh membuat atau mengubah label. Teknik wajib ditulis jujur, dan tidak boleh ditulis bahwa label dibuat tanpa bantuan LLM.
  - **Keterbatasan yang wajib disebut di laporan:**
    - Kappa hanya mengukur kesepakatan dua anotator pada overlap yang dilabeli manual penuh, bukan pada bagian yang dibantu LLM.
    - Label usulan LLM bisa memengaruhi keputusan pemeriksa (*anchoring/automation bias*).
    - Tidak ada penanda per baris, sehingga porsi bagian manual vs bantuan LLM tidak bisa dianalisis.
  - Antrean selesai penuh, sehingga cutoff D-015 tidak terjadi. Sesuai spesifikasi §3.5, 150 baris overlap ikut ke dataset model dengan label final.
  - Waktu overlap (sekitar 2 detik per komentar) dicatat apa adanya.

### D-024: Dokumen proyek dipindah ke `contexts/` sebagai memori lintas model
- Konteks: Pengguna ingin bisa berganti model AI atau agent (Claude Code, Antigravity, dan lainnya) tanpa kehilangan pemahaman proyek. Pengguna juga ingin `docs/` hanya berisi panduan FP dan berkas yang dikumpulkan. Contoh polanya ada di `agent_references/` (proyek lain milik pengguna). Sumber: dari pengguna, 2026-12-17.
- Opsi yang dipertimbangkan (dipilih pengguna lewat wawancara):
  1. Memindahkan file apa adanya.
  2. Memindahkan dan merapikan: diberi nomor, ditambah INDEX dan arsitektur, isi tidak hilang.
  3. Merombak total menjadi beberapa file ringkas.
- Keputusan: Opsi 2.
  - `contexts/00_INDEX`, `01_proyek`, `02_spesifikasi` (dulu Blueprint), `03_arsitektur`, `04_keputusan` (dulu DECISIONS), `05_log_sesi` (dulu PROGRESS), `06_catatan_dosen`, `07_panduan_tim`, `08_todo`, `09_template_temuan`, dan `prompts/` (PROMPTS + isi folder `prompt/`).
  - `docs/` berisi Panduan FP + `luaran/`.
  - `AGENTS.md` memuat **aturan**, `contexts/` memuat **fakta**. `CLAUDE.md` mengimpor AGENTS.md, dan `GEMINI.md` ditujukan untuk Antigravity.
  - Format keputusan D-xxx dipertahankan. Log tetap terbaru di atas, ditambah nama model/agent di judul entri.
  - Memori bawaan tool (auto memory Claude, Knowledge Items) tidak dipakai lagi.
  - Laporan akhir memakai DOCX → PDF dengan aturan bahasa dan format yang diadaptasi dari referensi (AGENTS.md §14).
- Alasan:
  - Permintaan orchestrator (d).
  - Satu folder memori yang terbaca semua model mencegah konteks hilang saat berganti agent.
  - Memisahkan aturan dari fakta mencegah duplikasi yang bisa saling bertentangan.

### D-025: Overlap kappa dilabeli dua anotator, anotator ketiga netral
- Konteks: Pengguna menanyakan kenapa overlap 150 komentar hanya dilabeli Fajar dan Fawwaz, padahal anotatornya tiga. Alasannya belum pernah tercatat sejak D-015. Sumber: dari pengguna, 2026-12-17.
- Opsi yang dipertimbangkan (alasan):
  1. Hafidz sebagai pihak netral.
  2. Beban kerja.
  3. Keduanya.
- Keputusan: Opsi 1. Hafidz menyiapkan sampel overlap dan menghitung kappa, sehingga sengaja tidak ikut menilai. Saat perbedaan label dibahas, Hafidz berperan sebagai penengah netral (*adjudicator*).
- Nama teknik untuk laporan:
  - *Double annotation* pada subset data untuk mengukur *inter-annotator agreement* (IAA).
  - Ukurannya Cohen's Kappa, yang memang dirancang untuk tepat dua penilai. Untuk tiga penilai atau lebih biasanya dipakai Fleiss' Kappa.
  - Ketidaksepakatan diselesaikan lewat *adjudication* oleh anotator ketiga bersama kedua penilai, menghasilkan `label_overlap_final.csv`.
  - Sampel overlap diperkaya indikator (sekitar 50% berindikator, D-015) supaya kappa tidak didominasi kelas umum. Teknik ini disebut *stratified/enriched sampling* untuk IAA.
- Alasan: jawaban orchestrator (d). Cohen's Kappa dengan dua penilai adalah praktik standar IAA, dan pemisahan peran penghitung dan penilai menjaga netralitas diskusi.

### D-026: Semua komentar `ragu` dibahas tim, tidak otomatis dibuang; keputusan overlap ditulis langsung di file ketidaksepakatan
- Konteks:
  - Spesifikasi §3.4 menyatakan `ragu` dibahas, dan yang tetap ragu diperlakukan sebagai `buang`. Agent menawarkan opsi membuang semua `ragu` langsung karena waktu mepet.
  - Ada 177 komentar `ragu`: Fajar 109, Fawwaz 32, Hafidz 35, dan 1 dari overlap yang sama-sama `ragu` (`results/tables/ringkasan_ragu.csv`).
  - Untuk overlap, tim mengisi `label_final` langsung di `ketidaksepakatan_overlap.csv`, lalu meminta agent membuat `label_overlap_final.csv`. Sumber: dari pengguna, 2026-12-17.
- Opsi yang dipertimbangkan:
  1. Membuang semua `ragu` dan mencatat jumlahnya.
  2. Membahas semua `ragu` lalu memutuskan labelnya.
- Keputusan: Opsi 2 (keputusan orchestrator: "semua harus dibahas dan diputuskan, jangan asal dibuang, takutnya datanya berharga").
  - Notebook 02 C mengekspor semua `ragu` ke `data/labeled/ragu_untuk_dibahas.csv` (dengan catatan pelabel, kolom `label_final` kosong). Tim mengisi `judol`/`umum`/`buang`, dan P5 baru berjalan setelah semuanya terisi.
  - `label_overlap_final.csv` diturunkan notebook dari `label_final` di `ketidaksepakatan_overlap.csv`, sehingga bisa dibuat ulang dan ditelusuri.
  - File diskusi hanya ditulis jika belum ada, supaya isian tim tidak tertimpa saat notebook dijalankan ulang.
- Alasan:
  - Arahan orchestrator (d).
  - Data (b): `ragu` paling banyak berasal dari TikTok, dan catatannya sering menyebut kode referral, mention janggal, dan tautan, yaitu kasus tepi promosi judol yang justru relevan bagi penelitian.
  - Hasil keputusan overlap: 3 `buang`, 1 `judol` (`results/tables/keputusan_overlap.csv`).
- Pelaksanaan (2026-12-17): tim menyimpan hasil pembahasan sebagai file terpisah `data/labeled/ragu_untuk_dibahas_answered.csv` (dari pengguna). Notebook 02 C membacanya. Hasilnya judol 77, umum 53, buang 47 (`results/tables/keputusan_ragu.csv`). Dari 35 `ragu` Hafidz, 27 menjadi judol, sedangkan `ragu` Fajar/Fawwaz terbagi hampir rata.

### D-027: Setelah S1–S3, S2 dipilih sebagai penanganan terbaik; S4 dan S5 dijalankan; threshold tidak disesuaikan
- Konteks: hasil CV di `results/tables/hasil_skenario.csv`:
  - S1: F1 judol 0,129 ± 0,047 (recall 0,070, precision 0,920, PR-AUC 0,761);
  - S2: F1 0,748 ± 0,040 (recall 0,732, precision 0,765);
  - S3: F1 0,741 ± 0,044 (recall 0,701, precision 0,785).

  Cek cepat OOF S2 (agent, belum di notebook): recall judol tersamar 0,69 vs tidak tersamar 0,78, dan judol tersamar mengisi 58,7% FN dibanding 50,8% di judol train.
- Opsi: terbaik S2 atau S3; S4 jalan/lewati; S5 jalan/lewati; threshold tetap atau varian baru.
- Keputusan (dari pengguna, 2026-12-17, semua sesuai rekomendasi):
  - **S2 terbaik**, karena selisih F1 0,0075 jauh di bawah std, jadi dipilih yang lebih sederhana.
  - **S4 = TF-IDF + LinearSVC(class_weight='balanced')**, dibanding S2.
  - **S5 = S2 + `preprocessor` NFKC + lower + gabung huruf tunggal berspasi**, dibanding S2. Metrik subset: recall judol pada komentar yang teksnya berubah oleh normalisasi (`recall_terdampak_normalisasi.csv`). Keterbatasan: huruf kapital kecil (ᴍᴀxᴡɪɴ) dan homoglyph Sirilik tidak tertangani NFKC, dan tidak ditambah agar sesuai kartu.
  - **Threshold 0,5 dipertahankan**, karena recall/precision S2 seimbang.
- Alasan: aturan pemilihan di spesifikasi §5.4 (c); RQ3 (a); temuan EDA tersamar 50,8% + pola FN (b, c).

### D-028: Daftar skenario final dikunci (Dummy + S1–S5); error analysis OOF sebelum test dibuka
- Konteks:
  - Hasil CV di `hasil_skenario.csv`: S4 F1 0,783 ± 0,040 (precision 0,888, PR-AUC 0,839); S5 F1 0,799 ± 0,029 (recall 0,816).
  - Recall judol terdampak normalisasi naik 0,691 → 0,840 (`recall_terdampak_normalisasi.csv`).
  - Agent menawarkan opsi S6 (S5 + LinearSVC).
- Opsi: kunci Dummy + S1–S5, atau tambah S6. Untuk urutan: test dulu, atau error analysis OOF dulu.
- Keputusan (dari pengguna, 2026-12-17):
  - **Dummy + S1–S5, tanpa S6.**
  - Urutan: pengguna meminta yang lebih baik ("gausah berpatokan sama tenggat"), jadi agent memilih **error analysis OOF (notebook 04 A) dulu, baru test**, sesuai urutan rancangan.
  - Model utama untuk dilaporkan tetap LR (S2/S5). Tafsir S4: selisih F1 di bawah std, sehingga algoritma tidak berpengaruh berarti pada F1, tetapi menggeser trade-off ke precision.
- Alasan:
  - (a) semua RQ terjawab tanpa skenario baru;
  - (c) S6 akan menjadi skenario yang dipilih setelah melihat hasil, di luar rancangan;
  - urutan rancangan §5.4 dan aturan 6 (error analysis yang menentukan arah tidak memakai test).

### D-029: Bentuk aplikasi Streamlit (direvisi 2026-12-17, lihat Revisi di akhir)
- Konteks: catatan dosen "Streamlit minimal 2: EDA, deskripsi, chart dengan informasi eksplisit, hasil pemodelan; kreatif dan jelas tapi tidak berlebihan" (`06_catatan_dosen.md`), Panduan FP B.4, D-018, dan prompt P17.
- Opsi:
  1. Grafik baru interaktif.
  2. Memakai PNG `results/figures/` yang sama dengan laporan, ditambah tabel, metrik, dan pilihan skenario.
- Keputusan (agent, mengikuti P17; pengguna meminta Streamlit dikerjakan):
  - Satu file `streamlit_app.py`, 4 halaman lewat `st.sidebar.radio`.
  - Grafik dari PNG `results/figures/`, supaya identik dengan laporan. Angka tabel, metrik, dan teks dihitung dari CSV `results/tables/`, tanpa angka hasil hardcode.
  - Jawaban RQ disusun di aplikasi dari CSV, bukan dibaca dari `09_template_temuan.md`, karena aplikasi tidak boleh merujuk `contexts/` (AGENTS §7.3).
  - File yang hilang ditampilkan "TIDAK DITEMUKAN".
  - Selectbox memakai nama skenario sebagai opsi (bukan `format_func`) agar bisa diuji `AppTest`.
- Alasan: arahan dosen (d), konsistensi angka laporan–Streamlit (Aturan Emas 7), dan larangan menampilkan cara kerja berbasis contexts.
- **Revisi (2026-12-17, koreksi pengguna):** versi 4 halaman dengan banyak teks ditolak pengguna ("terlalu banyak teks, bukan dashboard; penjelasan harusnya di laporan").
  - Diganti dashboard satu halaman: judul, 5 metrik utama, tab **EDA** dan **Hasil pemodelan**.
  - Tab EDA: alur data, porsi judol per platform, serta teks tersamar, mention, dan duplikat per kelompok 2×2.
  - Tab Hasil pemodelan: F1 CV ± std + uji, recall/precision uji, confusion matrix pilih skenario, F1 per platform, dan tabel lengkap di expander.
  - Chart interaktif Altair (tooltip) dibangun dari CSV `results/tables/`, bukan PNG; label angka langsung di batang dengan format Indonesia; sumbu-x disembunyikan; warna platform tetap.
  - Setiap chart hanya diberi satu baris keterangan. Jawaban RQ, kebocoran templat, pola kesalahan, rekomendasi, dan keterbatasan dipindah ke laporan.
  - Sumber: arahan dosen (d) dan preferensi pengguna.

### D-030: Gaya notebook: markdown minimal, penjelasan di komentar kode
- Konteks: pengguna menyiapkan presentasi ke dosen yang kritis (2026-12-17). Pengguna meminta notebook tidak banyak teks, alur kerja langkah demi langkah, dan komentar kode yang singkat ("keep it simple dan informatif, tidak berkalimat-kalimat atau berparagraf").
- Opsi:
  1. Judul + temuan singkat.
  2. Hampir tanpa markdown.
- Keputusan (pengguna, 2026-12-17): opsi 1.
  - Sel pertama ringkas; heading pendek per langkah.
  - Temuan 1-2 baris berangka di titik penting.
  - Kartu skenario diringkas menjadi satu baris (RQ · perlakuan · pembanding · faktor).
  - Komentar kode satu baris pendek berbahasa Indonesia.
  - Penjelasan panjang pindah ke laporan.
  - AGENTS.md §7.1 dan §7.2 diubah atas permintaan.
- Alasan: preferensi orchestrator. Notebook harus mudah ditunjukkan dan dipahami tim saat presentasi.

### D-031: Cek ketahanan dengan validasi silang per video
- Konteks:
  - Persiapan presentasi: risiko kritik "komentar satu video ada di train dan test, model menghafal video".
  - Kebocoran templat hanya mengukur templat yang sama persis.
- Opsi:
  1. Cukup argumen.
  2. Cek StratifiedGroupKFold per video untuk S2 dan S5, di data latih saja.
- Keputusan (pengguna, 2026-12-17): opsi 2, ditaruh di notebook 04 B setelah kebocoran templat.
  - Ini **cek ketahanan, bukan skenario**: tidak memilih skenario dan tidak menyentuh data uji.
  - Split utama tetap acak stratified (arahan dosen).
  - `normalisasi_teks` dipindah ke `src/utils.py` (dipakai 03 dan 04).
- Hasil (`cv_per_video.csv`): F1 S2 0,748 → 0,596 ± 0,087, S5 0,799 → 0,644 ± 0,075. Fold tetap seimbang (`fold_per_video.csv`).
- Koreksi: agent sebelumnya beralasan split per video membuat fold timpang karena judol TikTok hanya dari 8 video. Ternyata salah; fold berisi 22-32 judol TikTok.
- Alasan: (b) konsentrasi judol per video di EDA, (d) kejujuran temuan untuk dosen. Dicatat sebagai keterbatasan generalisasi ke video baru.

### D-032: Laporan akhir dibuat dari skrip, bukan menyunting draf tim
- Konteks: draf tim (`docs/draft_fp_datmin.docx`) memakai penomoran manual, margin 2,54 cm, NPM salah, banyak `TIDAK DITEMUKAN`, dan klaim latar belakang tanpa sumber terverifikasi.
- Opsi: (1) menyunting draf; (2) membuat ulang laporan dengan python-docx dari skrip yang membaca `results/tables/`.
- Keputusan (pengguna, 2026-12-17: skrip dan Mermaid di `docs/laporan/`, tangkapan layar Streamlit lokal, nama + NPM dari contexts dengan nama lengkap Fawwaz dari draf): opsi 2.
  - Format: TNR 12, spasi 1,5, margin 4-3-3-3, heading Word bernomor otomatis (BAB I, 1.1, 1.1.1). Teks heading 2 dan indentasi baris pertama paragraf sama-sama di 1,0 cm; nomor heading 3 lurus dengan teks heading 2, teksnya di 2,25 cm (permintaan pengguna soal indentasi lurus).
  - Caption SEQ bernomor per bab, rujukan silang REF, daftar isi/tabel/gambar otomatis, persamaan OMML bernomor, hyperlink aktif, sitasi APA.
  - Klaim JawaPos dan "126.180 konten" dari draf dibuang karena sumbernya tidak dapat diverifikasi. Sumber berita dan DOI dicek terbuka sebelum dikutip.
- Alasan: (a) Panduan F menuntut angka dan proses dapat ditelusuri; skrip menjamin angka laporan sama dengan `results/`.

### D-033: Isi dan kemasan luaran dataset dan kode program
- Konteks: Panduan B.2 meminta dataset mentah sebelum Data Preparation, B.3 meminta semua file Python + READ-ME. Notebook 02 membaca file label tim, dan notebook bergantung pada `src/utils.py`.
- Keputusan (pengguna, 2026-12-17):
  - `DATASET-1..4` = data mentah (`yt/tt_comments_raw`, `yt/tt_videos`); `DATASET-5..11` = `label_{hafidz,fajar,fawwaz}`, `label_overlap_{fajar,fawwaz}`, `ketidaksepakatan_overlap`, `ragu_untuk_dibahas_answered`. File `*_video_probes` tidak disertakan karena tidak dibaca notebook.
  - `KODEPROGRAM-1..5.ipynb` = notebook 00-04, `-6.py` = `src/utils.py`, `-7.py` = `streamlit_app.py`. Arsip `scraping/` cukup dirujuk lewat link repo di READ-ME.
  - READ-ME dibuat agent (PDF), berisi pemetaan nama luaran ke path asli, susunan folder, versi pustaka, dan urutan menjalankan.
  - Semua salinan byte-identik (dicek md5 di `docs/laporan/buat_luaran.py`).
- Alasan: (d) Panduan B.2-B.3 dan kriteria "kode dapat dijalankan"; tanpa file label notebook 02-04 tidak bisa dijalankan ulang.

### D-034: Standar perbaikan bertahap — pengayaan EDA/interpretasi bebas leakage, istilah teknis internasional, README portofolio, acuan laporan UAS Audit, dan batas tahun jurnal ≥ 2022
- Konteks: Review menyeluruh pengguna pada 17 Des 2026 menyoroti bahasa laporan/README/notebook yang kaku akibat terjemahan literal ("regresi logistik", "matriks kebingungan", "validasi silang", "lipatan"), diagram CRISP-DM dengan panah vertikal keliru, README yang menampakkan skrip generator laporan (`docs/laporan/`), serta laporan yang kurang mendalam secara teori/praktikal.
- Opsi yang dipertimbangkan:
  1. Tuning ulang model dan menambah skenario baru pada data uji.
  2. Mempertahankan seluruh skor eksperimen S1–S5 dan data uji (nol risiko *test-set leakage*), memperkaya analisis deskriptif pada `train.csv`, menyelaraskan istilah baku internasional, membersihkan eksposur skrip laporan dari repo/README, memperbaiki diagram, dan merombak laporan mengikuti standar UAS Audit (`reference_audit/`).
- Keputusan (pengguna, 2026-12-17): Opsi 2, dikerjakan bertahap (Step 1–4):
  - **Tanpa tuning ulang / tanpa mengubah hasil S1–S5** agar tidak melanggar aturan "test dibuka sekali".
  - **Pengayaan analisis bebas leakage (Step 1):** audit nilai kosong data mentah (`kualitas_data_mentah.csv`), *top 15 n-gram* per kelas pada `train.csv` (`top_ngram_kelas.csv`, `01_top_ngram_kelas.png`), dan 15 fitur pendorong `judol` vs `umum` dari koefisien *Logistic Regression* S5 pada `train.csv` (`fitur_terpenting_s5.csv`, `04_fitur_terpenting_s5.png`).
  - **Standar istilah teknis:** gunakan istilah baku internasional (dimiringkan di laporan sesuai EYD: *Logistic Regression*, *LinearSVC*, *confusion matrix*, *cross-validation*, *fold*, *False Negative*, *False Positive*, *trade-off*, *loss function*, *preprocessing*, *hyperparameter tuning*, *deep learning*, *overlap*, *game*, *browser*).
  - **README & repo bersih:** `README.md` ditulis ulang bergaya portofolio tanpa menyebut `docs/laporan/` maupun skrip pembuat laporan; `reference_audit/` dan `docs/laporan/` ditambahkan ke `.gitignore`.
  - **Laporan akhir (Step 3):** mengikuti standar `reference_audit/AGENTS.md` (*aligned grid* 1,15 cm, bahasa mengalir mendalam berbasis teori/praktikal, tanpa meninggalkan skrip generator laporan di repositori) dengan syarat tambahan **jurnal/artikel ilmiah minimal tahun 2022** (buku & sumber internet kredibel boleh lebih lama; semua sumber diverifikasi dapat diakses).
- Alasan: (a, d) memenuhi Panduan FP bagian D & F (bebas *data leakage*, kualitas interpretasi & laporan, konsistensi), (b) analisis fitur S5 mengungkap pola bot pujian palsu (`editingnya` +3,66) dan nama situs (`garudahoki` +8,46) yang memperkuat pembahasan BAB IV.

