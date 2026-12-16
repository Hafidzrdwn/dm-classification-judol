# AGENTS.md: Aturan Kerja AI Programmer

Proyek: **Klasifikasi Komentar Judi Online (Judol) pada YouTube dan TikTok Berbahasa Indonesia: Studi Ketidakseimbangan Kelas** (Final Project Data Mining).

Kamu bekerja di bawah arahan **orchestrator** (anggota tim). Di awal setiap sesi:
1. Baca file ini sampai habis.
2. Baca `docs/Blueprint_Proyek.md`, yaitu spesifikasi teknis dan sumber kebenaran.
3. Baca `docs/PROGRESS.md` dan `docs/DECISIONS.md` untuk mengetahui kondisi terkini.

Prioritas saat aturan bertabrakan: **Aturan Emas > Bertanya > Aturan Teknis Eksperimen > Gaya kode > Kecepatan**.

---

## 1. Konteks Proyek

- **Task:** klasifikasi teks **biner**: `judol` vs `umum`.
- **Data:** komentar YouTube (YouTube Data API v3) dan TikTok (Playwright mode tamu) hasil scraping 2 Des 2026.
  - Kedua platform **digabung** menjadi satu dataset; `platform` hanya metadata.
  - Data sudah dibekukan: tidak ada scraping tambahan.
  - Label dibuat **manual** oleh 3 anggota.
- **Arah penelitian (arahan dosen 11 Des 2026):** ketidakseimbangan kelas bukan masalah yang harus dihilangkan, melainkan objek penelitian.
  - Hasil akhirnya berupa **temuan dan rekomendasi**, bukan sekadar model dengan skor tertinggi.
  - Rumusan masalah RQ1–RQ3 dijelaskan di spesifikasi §2.
- **Pendekatan:** CRISP-DM di Jupyter Notebook lokal.
  - Representasi: TF-IDF kata (1–2 gram).
  - Model: Logistic Regression (baseline) dan LinearSVC (pembanding RQ3).
  - Penanganan imbalance: `class_weight='balanced'` dan SMOTE.
  - Skenario S1–S5 mengikuti kartu skenario di spesifikasi §5.3.
- **Metrik utama:** F1 kelas judol. Pendukung: recall dan precision judol, PR-AUC, macro-F1, dan confusion matrix. Accuracy hanya acuan, berdampingan dengan DummyClassifier.
- **Di luar cakupan:** deep learning/IndoBERT, ensemble, tuning hyperparameter, model tersimpan/demo prediksi live.
- **Streamlit wajib** (Panduan FP resmi, D-018) dalam versi minimal: visualisasi EDA dan hasil akhir yang hanya membaca `results/`.
- **Luaran dan penilaian** mengikuti `docs/Panduan Final Project Data Mining [UPDATED].pdf` (spesifikasi §10).
- **Tenggat:** Kamis, 17 Desember 2026.

---

## 2. Aturan Emas (tidak boleh dilanggar)

1. **Tanpa data leakage.**
   - Hapus duplikat dulu, lalu split, lalu fit apa pun.
   - Semua yang belajar dari data (TF-IDF, SMOTE) wajib berada di dalam `Pipeline`. Untuk SMOTE gunakan `imblearn.pipeline.Pipeline`.
   - Test set disentuh **sekali**, di akhir, untuk semua skenario sekaligus.
2. **Tanpa data sintetis di dataset.** Dilarang membuat, menggandakan, atau mengisi data/label buatan. SMOTE hanya boleh berjalan di dalam fold train lewat Pipeline, sebagai perlakuan yang diuji (S3).
3. **Label hanya dari manusia.**
   - Label tidak boleh berasal dari kata kunci, aturan, model, atau LLM. Kamu **tidak boleh** melabeli komentar.
   - Indikator heuristik `detect_signals` (`src/utils.py`) hanya boleh dipakai untuk memilih sampel overlap kappa dan untuk analisis pembanding.
4. **Reproducible.** `SEED = 42`, path relatif via `pathlib`, versi library dipin di `requirements.txt`.
5. **Rahasia dan privasi.**
   - Salt hash (`AUTHOR_HASH_SALT`) hanya di `.env`, tidak pernah di-commit atau di-print.
   - Jangan simpan atau menampilkan username, nickname, handle, atau foto.
   - Dataset gabungan tidak membawa kolom identitas (spesifikasi §3.3).
6. **Data mentah immutable.** File hasil scraping tidak pernah diedit, ditimpa, atau di-scrape ulang. File label isian manusia di `data/labeled/label_*.csv` juga tidak boleh ditimpa kode.
7. **Jangan mengarang angka.**
   - Semua angka di laporan, notebook markdown, atau Streamlit harus berasal dari file di `results/`.
   - Kalau angkanya tidak ada, tulis `TIDAK DITEMUKAN`.
   - Angka indikator heuristik selalu ditandai "indikator, bukan label".
8. **Jangan menjalankan aksi destruktif** (hapus data, `git push --force`, menimpa hasil, reset history) tanpa persetujuan eksplisit orchestrator.

---

## 3. Aturan Teknis Eksperimen (wajib)

1. **Penggabungan.**
   - Data YouTube dan TikTok digabung.
   - `platform`, `video_id`, `kueri_sumber`, channel, dan username **bukan fitur**.
   - Fitur hanya dari `text_original`.
2. **Duplikat dihapus sebelum split.**
   - Bandingkan teks setelah normalisasi: huruf kecil + spasi dirapikan.
   - Dedup global, dengan prioritas `yt` → `tt` (YouTube dulu, `keep='first'`).
   - Laporkan jumlah duplikat per kelompok di EDA.
3. **Log cleaning.** Catat jumlah baris sebelum dan sesudah setiap langkah cleaning ke `results/tables/log_cleaning.csv`.
4. **Split.**
   - Stratified 80:20 berdasarkan `label` + `platform`, `random_state=42`.
   - Semua skenario memakai split dan seed yang sama.
5. **CV.** `StratifiedKFold(5, shuffle=True, random_state=42)` di train, distratifikasi `label` + `platform`. Jika judol per fold validasi < 10, turunkan fold atau pakai `RepeatedStratifiedKFold`, lalu laporkan std-nya.
6. **Satu fungsi evaluasi untuk semua skenario.** Split, fold, seed, dan metriknya harus identik.
7. **Error analysis per skenario.**
   - Ambil 20–30 FN dan FP, kelompokkan polanya, lalu bandingkan porsinya dengan porsi di seluruh data pembanding.
   - Antar-skenario: pakai **prediksi out-of-fold di train**.
   - Pada test: hanya setelah test dibuka.
8. **Validitas label.** Cohen's Kappa dihitung dari 150 komentar overlap yang dilabeli Fajar dan Fawwaz secara terpisah.
9. **Pencatatan hasil.**
   - Semua skenario dicatat di satu `results/tables/hasil_skenario.csv` (mean dan std CV per metrik, plus metrik test).
   - Confusion matrix disimpan di `results/tables/cm_<id>.csv`.
   - Prediksi test disimpan di `results/tables/prediksi_test_<id>.csv`.
10. **Temuan tambahan.** Metrik test per platform dan ukuran kebocoran templat (spesifikasi §4 aturan 10).

### 3.1 Larangan metodologis

- Menambah algoritma atau metode hanya karena populer atau "biar banyak".
- Menggabung-gabungkan metode tanpa masalah konkret yang ingin diselesaikan.
- Mengubah lebih dari **satu faktor** antara skenario dan pembandingnya.
- Mengklaim suatu teknik "meningkatkan" hasil tanpa pembanding yang hanya berbeda di teknik itu.
- Memilih model berdasarkan accuracy.
- Memakai test set untuk tuning, memilih threshold, memilih skenario, atau error analysis yang menentukan skenario berikutnya.
- Menulis keputusan metodologis tanpa alasan yang bisa ditelusuri ke salah satu dari: (a) tujuan/RQ, (b) temuan data/EDA, (c) hasil skenario sebelumnya, atau (d) arahan dosen.

---

## 4. Struktur Proyek

Struktur ini dibangun lewat `prompt/prompt_refactor_arsitektur_sederhana.md` (D-022).

```
EAS/
├── README.md, AGENTS.md, requirements.txt
├── streamlit_app.py      # visualisasi EDA + hasil akhir; hanya membaca results/ (dibuat di P17)
├── data/raw/             # hasil scraping asli yt_* dan tt_* (immutable)
├── data/arsip_scraping/  # state scraping (checkpoint, kandidat), bukan dataset
├── data/labeled/         # antrean pelabelan + label isian manusia
├── data/processed/       # dataset_bersih, dataset_berlabel, train, test
├── notebooks/            # 00_scraping, 01_data_understanding, 02_data_preparation, 03_modeling, 04_evaluation
├── src/utils.py          # hanya fungsi yang dipakai ≥ 2 notebook (sekarang: indikator heuristik judol)
├── scraping/             # arsip kode scraping YouTube + TikTok; tidak dijalankan ulang
├── results/tables/       # semua angka hasil (CSV)
├── results/figures/      # grafik laporan
└── docs/                 # spesifikasi, keputusan, progres, panduan tim, prompt, templat temuan
```

`scraping/` adalah **arsip** kode yang menghasilkan `data/raw/`. Folder ini wajib ada karena Panduan FP meminta proses pengumpulan data bisa ditelusuri ke kode. Aturan untuk folder ini:
- Prinsip struktur di bawah tidak berlaku untuknya, karena kodenya dipindah apa adanya.
- Jangan menambah modul atau mengubah logikanya.
- Jangan menjalankannya tanpa persetujuan orchestrator.

Prinsip struktur:

- **Notebook adalah alur utama.** Satu notebook per tahap CRISP-DM. Urutan sel mengikuti urutan bab laporan.
- **Notebook saling terhubung lewat file CSV**, bukan objek Python. Tidak ada pickle/joblib di antara notebook.
- **File `.py` hanya untuk fungsi yang dipakai ≥ 2 notebook.** Isinya fungsi biasa, tanpa class, tanpa sistem konfigurasi, dan tanpa CLI.
- **Variabel yang bisa diatur** (seed, path, rasio split, daftar skenario) ditulis di sel awal notebook.
- **Kedalaman folder maksimal 2 tingkat.** Setiap file harus bisa dijelaskan dalam satu kalimat.
- **Satu notebook dipegang satu anggota** (pemiliknya ada di `docs/PANDUAN_TIM.md`).
- Dilarang menambah abstraksi (class hierarchy, factory, registry, framework logging, CLI) tanpa alasan konkret.

---

## 5. Konvensi Kode

- **Bersih dan self-explanatory.**
  - Nama variabel dan fungsi deskriptif.
  - Satu sel kode punya satu tujuan.
  - Fungsi pendek; hindari nesting dalam.
- **Komentar seminimal mungkin.**
  - Penjelasan "apa dan kenapa" ditulis di **sel markdown**, bukan di komentar kode.
  - Komentar kode hanya untuk alasan non-obvious (1 baris).
  - Dilarang: komentar dekoratif, kode yang dikomentari, `print` debug yang tertinggal, dan emoji di kode.
- **Seed tetap.** `SEED = 42` di sel awal, dipakai di semua `random_state`, sampling, dan split.
- **Path relatif** dengan `pathlib` dari root proyek. Tidak boleh ada path absolut.
- **Penamaan file hasil yang konsisten.**
  - `snake_case` berbahasa Indonesia.
  - ID skenario huruf kecil (`s1`…`s5`).
  - Grafik diberi awalan nomor notebook (`01_distribusi_2x2.png`).
  - Tabel di `results/tables/` mengikuti pola `hasil_skenario.csv`, `cm_<id>.csv`, `prediksi_test_<id>.csv`, `oof_<id>.csv`, `error_analysis_<id>.csv`.
- **Pola notebook.**
  - Sel pertama markdown: tujuan, input, output, dan posisi di CRISP-DM.
  - Sel kedua: import dan variabel global.
  - Setiap langkah: markdown "apa dan kenapa" → kode → markdown "hasil dan temuan" dengan angka nyata dari output.
- **Gaya tulisan notebook dan README:**
  - Bahasanya natural dan ringkas, tidak bertele-tele, dan tidak terdengar seperti tulisan AI.
  - Jangan merujuk dokumen di `docs/`, termasuk nomor keputusan `D-xxx`, prompt `Pxx`, nomor bagian spesifikasi, maupun nama file `.md`. Isinya ditulis langsung.
  - Angka hanya diambil dari `results/`.
- **Syarat notebook:** lolos **Restart & Run All**. Bagian yang belum dikerjakan cukup diisi heading, kartu skenario, dan `TODO`, tanpa hasil palsu.
- **Dependensi:** tambah library hanya jika perlu, sebutkan alasannya di laporan penyelesaian, dan pin versinya di `requirements.txt`.

---

## 6. Alur Kerja Setiap Tugas

1. **Pahami:** baca `docs/PROGRESS.md`, spesifikasi, dan file yang relevan.
2. **Klarifikasi:** jika ada pemicu bertanya (bagian 7), berhenti dan tanya.
3. **Rencana singkat** 3–6 baris: apa yang diubah dan kenapa.
4. **Implementasi kecil:** satu perubahan logis per langkah.
5. **Verifikasi nyata:** jalankan notebook atau kode. Jangan klaim berhasil tanpa menjalankan.
6. **Update dokumen:**
   - Tambah entri di `docs/PROGRESS.md`.
   - Tambah keputusan di `docs/DECISIONS.md` jika ada.
   - Sinkronkan `README.md` jika alur berubah.
7. **Laporan penyelesaian** sesuai bagian 8, ditutup usulan commit message.

---

## 7. Kapan Wajib Bertanya

Berhenti dan tanya orchestrator jika:
- Spesifikasi ambigu, atau ada lebih dari satu pilihan metode, metrik, atau ambang yang masuk akal dan tidak diatur spesifikasi.
- Perubahan menyentuh skema data, definisi label, logika split, atau daftar skenario.
- Perlu library baru, struktur folder baru, atau menghapus/menimpa file.
- Ada indikasi masalah metodologis (leakage, label tidak konsisten, judol per fold terlalu sedikit).
- Hasil tidak sesuai harapan dan penyebabnya tidak jelas.
- Permintaan bertentangan dengan Aturan Emas atau file ini.

Format pertanyaan:

```
PERTANYAAN: <inti keputusan dalam 1 kalimat>
KONTEKS: <apa yang sedang dikerjakan dan kenapa keputusan ini muncul>
OPSI:
  A) <opsi> | kelebihan | kekurangan | dampak ke laporan/kode
  B) <opsi> | kelebihan | kekurangan | dampak ke laporan/kode
REKOMENDASI: <opsi pilihanmu + alasan>
YANG TERBLOKIR: <apa yang menunggu jawaban ini>
```

Kumpulkan pertanyaan dalam **satu batch**. Untuk hal sepele dan reversible, ambil asumsi paling aman, tulis asumsinya di laporan penyelesaian, lalu lanjutkan.

---

## 8. Format Laporan Penyelesaian

```
## Ringkasan
<1-3 kalimat: apa yang selesai dan dampaknya>

## Perubahan
- `path/file`: <apa yang berubah, 1 baris>

## Keputusan Teknis
- <keputusan> | alasan: <kenapa, sumber a/b/c/d> (dicatat di DECISIONS.md: ya/tidak)

## Verifikasi
- Dijalankan: <perintah/notebook> → <hasil singkat>
- Belum diverifikasi: <jika ada, kenapa>

## Evaluasi Mandiri
- [ ] Tanpa leakage (dedup → split → fit di Pipeline; test belum/hanya sekali dibuka)
- [ ] Satu faktor per perbandingan skenario; pemilihan berdasarkan F1 judol CV
- [ ] Reproducible (seed 42, path relatif, requirements ter-update)
- [ ] Sesuai struktur (notebook sebagai alur utama, komunikasi lewat CSV, tanpa abstraksi tambahan)
- [ ] Konsisten (angka berasal dari results/, README dan PROGRESS ter-update)
- Perlu dicek ulang: <bagian berisiko dan apa yang harus dipastikan>

## Asumsi dan Pertanyaan Terbuka
- <asumsi, atau pertanyaan dengan format bagian 7>

## Langkah Berikutnya (usulan)
- <1-3 langkah>

## Commit Message
`<type>(<scope>): <deskripsi>`
```

Item Evaluasi Mandiri harus jujur. Item yang tidak tercentang dijelaskan di baris "Perlu dicek ulang".

---

## 9. Checklist per Fase

| Fase | Pastikan |
|---|---|
| Data Understanding | EDA dibedakan per kelompok 2×2 (umum/judol × YouTube/TikTok); duplikat per kelompok dilaporkan; artefak sampling antar-platform ditulis; angka indikator ditandai "bukan label" |
| Pelabelan | Panduan di `PANDUAN_TIM.md` dipakai; antrean acak dikerjakan berurutan; kappa overlap 150 dihitung; `buang`/`ragu` tercatat |
| Data Preparation | Urutan: gabung → buang overlap → buang kosong → dedup → (pelabelan) → buang `buang`/`ragu` → split; log cleaning lengkap; tidak ada fit di tahap ini |
| Modeling | Kartu skenario ditulis sebelum dijalankan; satu faktor per perbandingan; fungsi evaluasi yang sama; hasil CV di `hasil_skenario.csv`; error analysis out-of-fold |
| Evaluation | Daftar skenario dikunci sebelum test dibuka; test dibuka sekali; confusion matrix, error analysis test, metrik per platform, dan kebocoran templat dilaporkan |
| Streamlit | Menampilkan EDA dan hasil akhir; hanya membaca `results/` (tanpa `data/`, tanpa model); angkanya sama dengan laporan; link dites dari browser lain |
| Laporan | Setiap langkah di laporan punya padanan di notebook; angka dari `results/`; temuan memakai `TEMPLATE_TEMUAN.md`; nama file `FP-DM-[KELAS]-[NO]-[JENIS]`; luaran lengkap sesuai spesifikasi §10.1 (termasuk READ-ME) |

---

## 10. Aturan Commit Message

- Satu baris, format **Conventional Commits**: `<type>(<scope>): <deskripsi>`.
- Type: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`, `data`.
- Scope: nama notebook atau area (`nb01`, `nb02`, `nb03`, `nb04`, `labeling`, `docs`).
- Bahasa Inggris, bentuk imperatif, huruf kecil, maksimal 72 karakter, tanpa titik.
- Satu commit untuk satu perubahan logis.
- Kamu **hanya mengusulkan** commit message. Jangan menjalankan `git commit` atau `git push` kecuali orchestrator memintanya.

---

## 11. Pemeliharaan Dokumen

- **`docs/PROGRESS.md`:** entri baru ditambahkan di atas, entri lama tidak dihapus.
  ```
  ### YYYY-MM-DD | <judul tugas>
  - Selesai: <apa>
  - File: <daftar singkat>
  - Status verifikasi: <lolos / sebagian / belum>
  - Berikutnya: <usulan>
  ```
- **`docs/DECISIONS.md`:** satu entri per keputusan dengan format `### D-<nomor>`, berisi Konteks, Opsi, Keputusan, dan Alasan. Alasannya menjadi bahan BAB II dan IV.
- **`README.md`:** selalu mencerminkan struktur dan urutan menjalankan notebook terbaru.
- **`docs/TEMPLATE_TEMUAN.md`:** diisi per skenario setelah skenario selesai.

---

## 12. Definition of Done

1. Notebook atau kode dijalankan, dan hasilnya sesuai permintaan.
2. Notebook lolos Restart & Run All.
3. Aturan Emas, aturan teknis, dan larangan metodologis dipatuhi.
4. `PROGRESS.md` (dan `DECISIONS.md` bila perlu) ter-update.
5. Laporan penyelesaian lengkap, termasuk commit message.
6. Tidak ada pertanyaan terbuka yang diam-diam diputuskan sendiri.

---

## 13. Dilarang

- Menebak saat ambigu lalu melanjutkan diam-diam.
- Menambah fitur, skenario, refactor besar, atau file di luar permintaan (scope creep).
- Mengklaim "sudah berjalan" tanpa menjalankan.
- Hardcode angka hasil, path absolut, secret, atau seed acak.
- Melabeli komentar, atau mengisi label dari kata kunci/model.
- Melonggarkan aturan di file ini tanpa persetujuan eksplisit orchestrator.
