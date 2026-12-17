# Prompt: Menyederhanakan Arsitektur Proyek FP Data Mining (Judol YouTube & TikTok)

## 0. Konteks dan aturan kerja

Prompt ini dijalankan **setelah** prompt konsultasi dosen selesai, yaitu setelah dokumen (spec, AGENTS.md/CLAUDE.md, panduan tim, prompt bertahap) sudah diselaraskan dengan hasil konsultasi 11 Desember 2026. Semua keputusan, RQ, skenario, dan aturan teknis di dokumen-dokumen itu tetap berlaku. Prompt ini **hanya** mengubah struktur proyek, bukan arah penelitian.

### Masalah yang mau diselesaikan
Arsitektur proyek saat ini berbentuk "Python app" yang sangat modular. Akibatnya:
- sulit dijelaskan ke dosen,
- sulit diikuti anggota tim,
- terlalu berat untuk Final Project UAS dengan deadline 17 Desember 2026.

Targetnya: proyek yang sederhana, rapi, dan alurnya bisa dibaca seperti bab laporan CRISP-DM.

### Aturan kerja
- Prompt ini menggantikan larangan "jangan ubah notebook" dari prompt konsultasi. Di branch ini, kamu **boleh** mengubah, memindahkan, dan menghapus notebook serta kode.
- **Pindahkan, jangan tulis ulang dari nol.** Logika yang sudah berjalan (cleaning, pelabelan, normalisasi, hasil EDA) harus dipertahankan perilakunya. Yang berubah hanya tempatnya.
- **Jangan menambah fitur, analisis, atau skenario baru** selama refactor. Bagian yang belum dikerjakan cukup dibuatkan kerangka.
- **Jangan menyentuh data mentah.** File hasil scraping tidak boleh diubah, ditimpa, atau di-scrape ulang.
- **Git:** kerjakan hanya di branch baru. Commit per fase dengan pesan satu baris yang ringkas. Jangan push, dan jangan merge ke branch lain.
- Ikuti preferensi kode: bersih, self-explanatory, komentar seminimal mungkin. Penjelasan ditulis di **sel markdown notebook**, bukan di komentar kode.
- Jangan mengarang angka. Kalau sesuatu tidak bisa dipastikan, tanyakan ke aku.

---

## 1. Fase 0: pemeriksaan awal (wajib, sebelum apa pun)

1. Jalankan `git status` dan `git branch --show-current`.
2. **Berhenti dan lapor ke aku** jika salah satu kondisi ini terjadi:
   - masih berada di branch utama atau branch arsitektur lama,
   - working tree belum bersih,
   - hasil prompt konsultasi belum ter-commit.
3. Catat nama branch lama. Branch itu dipakai sebagai pembanding di Fase 4 (lewat `git show <branch-lama>:<path>` atau `git diff`).

---

## 2. Fase 1: audit arsitektur lama (read-only)

Buat peta lengkap kondisi saat ini.

### 2.1 Tabel inventaris file
Buat tabel untuk **setiap** file kode, notebook, konfigurasi, dan folder dengan kolom:
- path,
- fungsinya dalam satu kalimat,
- dipakai oleh siapa (import atau pemanggilan),
- **apakah dibutuhkan untuk UAS ini**: ya / tidak / sebagian.

### 2.2 Tanda over-engineering
Tunjukkan dengan bukti (path dan baris). Contoh tanda yang dicari:
- class hierarchy, abstract base class, factory/registry,
- sistem konfigurasi (YAML/JSON/env) untuk nilai yang cukup jadi variabel biasa,
- CLI/entrypoint, framework logging,
- packaging (`pyproject`, `setup.py`), Makefile, Docker,
- folder bersarang lebih dari 2 tingkat,
- modul yang hanya dipakai di satu tempat,
- wrapper tipis di atas fungsi pandas/sklearn,
- test suite atau CI yang tidak dibutuhkan UAS.

### 2.3 Inti logika yang wajib dipertahankan
Daftar aturan cleaning, normalisasi, pelabelan, kamus atau daftar kata, dan langkah lain yang menentukan hasil.

### 2.4 Angka acuan dari arsitektur lama
Ambil dari output yang sudah ada, atau jalankan ulang bagian lama yang ringan:
- jumlah baris di setiap tahap cleaning,
- distribusi kelas 2×2 (umum/judol × YouTube/TikTok),
- jumlah duplikat,
- angka EDA penting.

Angka-angka ini dipakai sebagai pembanding di Fase 4.

---

## 3. Fase 2: usulan arsitektur baru (kirim ke aku, tunggu persetujuan)

### 3.1 Prinsip desain
1. **Notebook adalah alur utama.** Satu notebook per tahap CRISP-DM. Urutan sel sama dengan urutan bab laporan.
2. **Notebook saling terhubung lewat file CSV, bukan objek Python.** Tidak ada pickle/joblib model di antara notebook. Prediksi dan hasil disimpan sebagai CSV.
3. **File `.py` hanya untuk fungsi yang dipakai di ≥ 2 notebook.** Maksimal 1–2 file, berisi fungsi biasa: tanpa class, tanpa konfigurasi, tanpa CLI. Kalau ternyata tidak ada fungsi yang dipakai bersama, jangan buat folder `src/` sama sekali.
4. **Nilai yang bisa diatur (seed, path, rasio split, daftar skenario) ditulis sebagai variabel di sel awal notebook**, bukan di file konfigurasi.
5. **Uji kesederhanaan:**
   - setiap file harus bisa dijelaskan dalam satu kalimat,
   - anggota tim bisa membuka satu notebook dan mengikuti alurnya tanpa membuka file lain,
   - kedalaman folder maksimal 2 tingkat.
6. **Satu notebook bisa dipegang satu anggota.** Ini mengurangi konflik merge `.ipynb` saat bekerja paralel.

### 3.2 Struktur target
Sesuaikan dengan isi repo. Setiap penyimpangan dari struktur ini wajib diberi alasan.

```
<root>/
├── README.md                        # ringkasan, struktur, cara menjalankan
├── AGENTS.md / CLAUDE.md            # aturan untuk AI agent
├── requirements.txt                 # hanya dependensi yang benar-benar dipakai
├── data/
│   ├── raw/                         # hasil scraping asli YouTube & TikTok (tidak pernah diubah)
│   └── processed/                   # dataset gabungan bersih, train.csv, test.csv
├── notebooks/
│   ├── 00_scraping.ipynb            # (jika ada) arsip proses scraping, tidak dijalankan ulang
│   ├── 01_data_understanding.ipynb  # business understanding singkat + EDA per platform (2×2)
│   ├── 02_data_preparation.ipynb    # penggabungan, cleaning, dedup, cek label, split stratified
│   ├── 03_modeling.ipynb            # skenario (kartu skenario + CV), evaluasi test sekali, simpan prediksi
│   └── 04_evaluation.ipynb          # tabel perbandingan, confusion matrix, error analysis, temuan & rekomendasi
├── src/
│   └── utils.py                     # (opsional) fungsi yang dipakai ≥ 2 notebook
├── results/
│   ├── tables/                      # hasil CV & test per skenario, prediksi test (CSV)
│   └── figures/                     # grafik untuk laporan
└── docs/                            # spec, catatan konsultasi, panduan tim, prompt bertahap, draf laporan
```

### 3.3 Alur data antar-notebook

| Notebook | Membaca | Menulis |
|---|---|---|
| 01 | `data/raw/` | `results/` (grafik EDA) |
| 02 | `data/raw/` | `data/processed/` |
| 03 | `data/processed/` | `results/tables/` |
| 04 | `results/tables/` | `results/figures/`, tabel temuan |

### 3.4 Pola isi setiap notebook
- **Sel pertama (markdown):** tujuan notebook, input, output, dan posisinya di CRISP-DM.
- **Sel kedua (kode):** import dan variabel global (`SEED = 42`, path relatif, dll.).
- **Setiap langkah mengikuti pola:**
  1. markdown "apa dan kenapa",
  2. kode singkat dengan satu tujuan per sel,
  3. markdown "hasil dan temuan" berisi angka nyata dari output.
- **Untuk 03:** setiap skenario dibuka dengan kartu skenario (pertanyaan, pembanding, satu faktor yang diubah, alasan, hipotesis). Semua skenario memakai satu fungsi evaluasi yang sama, agar split, seed, dan metriknya identik.
- **Bagian yang belum dikerjakan:** cukup heading, kartu skenario, dan `TODO`. Jangan isi dengan hasil palsu.
- **Syarat wajib:** setiap notebook harus lolos "Restart & Run All" dari atas ke bawah.

### 3.5 Isi laporan Fase 2 ke aku
- **A.** Ringkasan masalah arsitektur lama (dari audit).
- **B.** Struktur baru final, beserta alasan setiap penyimpangan dari struktur target.
- **C.** Tabel migrasi: setiap file lama → nasibnya:
  - pindah ke notebook X bagian Y,
  - digabung ke `utils.py`,
  - diarsipkan ke `docs/`,
  - dihapus (beserta alasannya).
- **D.** Daftar fungsi yang masuk `utils.py` (jika ada) dan notebook yang memakainya.
- **E.** Perubahan `requirements.txt`.
- **F.** Risiko refactor ini dan cara mencegahnya.
- **G.** Pertanyaan untukku.

**Tunggu persetujuanku sebelum lanjut ke Fase 3.**

---

## 4. Fase 3: eksekusi (setelah disetujui)

Kerjakan bertahap. Commit per langkah.

1. **Buat struktur folder baru.** Pindahkan data mentah ke `data/raw/` dengan `git mv` agar riwayatnya terjaga.
2. **Migrasikan logika ke notebook 01 dan 02**, sesuai tabel migrasi. Pertahankan aturan cleaning dan pelabelan apa adanya.
3. **Siapkan notebook 03 dan 04.** Isi bagian yang memang sudah dikerjakan sebelumnya. Bagian lain cukup kerangka (heading, kartu skenario dari spec, TODO).
4. **Buat `src/utils.py` hanya jika lolos prinsip 3.1 poin 3.**
5. **Hapus file lama** yang statusnya "dihapus" di tabel migrasi, dengan `git rm`.
6. **Bersihkan `requirements.txt`.**
7. **Perbarui dokumen** agar sesuai struktur baru:
   - **README:** ringkasan, struktur folder, urutan menjalankan notebook, deskripsi satu kalimat per file.
   - **AGENTS.md/CLAUDE.md:** struktur baru, prinsip 3.1, larangan menambah abstraksi tanpa alasan.
   - **Spec:** bagian arsitektur dan alur data.
   - **Prompt bertahap:** rujukan path dan notebook yang baru.
   - **Panduan tim:** pembagian kepemilikan notebook per anggota.

---

## 5. Fase 4: verifikasi

1. Jalankan semua notebook berurutan dari kondisi bersih. Gunakan `jupyter nbconvert --to notebook --execute --inplace`, mulai dari 01, lalu 02, dan notebook berikutnya yang sudah berisi kode. Semua harus lolos tanpa error.
2. **Uji kesamaan hasil.** Bandingkan angka acuan dari Fase 1 (bagian 2.4) dengan hasil arsitektur baru. Setiap selisih wajib dijelaskan penyebabnya. Kalau penyebabnya bug di arsitektur lama, laporkan ke aku dan jangan diam-diam "diperbaiki".
3. **Pastikan aturan teknis dari prompt konsultasi masih terpenuhi:**
   - `platform` bukan fitur,
   - dedup sebelum split,
   - split stratified label + platform,
   - fit TF-IDF dan resampling hanya di train/fold,
   - test set dipakai sekali.
4. **Pastikan uji kesederhanaan (3.1 poin 5) terpenuhi.**

---

## 6. Penutup (laporan akhir ke aku)

- Pohon folder **sebelum** dan **sesudah**.
- Jumlah file dan perkiraan baris kode **sebelum** dan **sesudah**.
- Hasil uji kesamaan dalam bentuk tabel angka acuan lama vs baru.
- Daftar commit di branch ini.
- **Naskah penjelasan arsitektur untuk dosen:** maksimal 5 kalimat sederhana yang menjelaskan alur proyek dari data mentah sampai temuan.
- Hal yang masih terbuka atau perlu keputusanku.
