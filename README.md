# Klasifikasi Komentar Judi Online (Judol) pada YouTube dan TikTok Berbahasa Indonesia

Final Project Data Mining, kelas C, kelompok 01 (Hafidz Ridwan Cahya, Fajar Ramadhandi Hidayat, Muhammad Fawwaz D H).

Proyek ini mengklasifikasikan komentar YouTube dan TikTok menjadi `judol` atau `umum`. Komentar judol jauh lebih sedikit daripada komentar umum, jadi pertanyaan utamanya adalah soal ketidakseimbangan kelas:
- seberapa besar pengaruhnya terhadap deteksi judol;
- penanganan mana yang lebih efektif, pembobotan kelas atau SMOTE;
- apakah pilihan algoritma ikut berpengaruh.

Alurnya mengikuti CRISP-DM. Teks direpresentasikan dengan TF-IDF kata (1–2 gram), lalu dimodelkan dengan Logistic Regression dan LinearSVC. Metrik utamanya F1 kelas judol.

## Struktur

```
notebooks/
  00_scraping.ipynb            cara data dikumpulkan dan ringkasan data mentah
  01_data_understanding.ipynb  pemahaman masalah dan EDA
  02_data_preparation.ipynb    penggabungan, pembersihan, pelabelan, split
  03_modeling.ipynb            skenario S1–S5 dan evaluasi pada data uji
  04_evaluation.ipynb          analisis kesalahan dan perbandingan akhir
src/utils.py                   indikator heuristik judol yang dipakai beberapa notebook
scraping/                      kode scraping YouTube dan TikTok (arsip)
data/raw/                      data mentah hasil scraping
data/arsip_scraping/           file state scraping, bukan dataset
data/labeled/                  antrean dan hasil pelabelan
data/processed/                data bersih, data berlabel, train, test
results/tables/, figures/      semua tabel dan grafik hasil notebook
streamlit_app.py               dashboard hasil (menyusul)
contexts/                      catatan proyek untuk tim dan agent AI
docs/                          panduan final project dan berkas luaran
```

Notebook 00 sudah lengkap. Notebook 01–04 masih berupa kerangka yang diisi bertahap.

## Data

Komentar diambil pada 2 Desember 2026 dan tidak ditambah lagi setelahnya.

| File | Isi | Komentar |
|---|---|---|
| `data/raw/yt_comments_raw.csv` | Komentar YouTube, lewat YouTube Data API v3 | 11.094 |
| `data/raw/tt_comments_raw.csv` | Komentar TikTok, lewat Playwright tanpa login | 3.503 |
| `data/raw/yt_videos.csv`, `tt_videos.csv` | Daftar video beserta kueri asalnya | |
| `data/raw/yt_video_probes.csv`, `tt_video_probes.csv` | Catatan pemeriksaan video saat scraping | |

Rincian per platform ada di `results/tables/ringkasan_data_mentah.csv` dan `asal_data_mentah.csv`.

ID penulis dan kreator hanya disimpan sebagai hash. Folder `data/` tidak ikut di git, jadi file data diambil dari folder bersama tim lalu ditaruh di `data/raw/` dengan nama yang sama.

## Menjalankan

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Urutan pengerjaan:
1. `02_data_preparation` bagian A, untuk membuat dataset bersih dan antrean pelabelan.
2. Pelabelan oleh tim (manual dan dibantu LLM), hasilnya disimpan di `data/labeled/label_*.csv`.
3. `02_data_preparation` bagian B–C, untuk menghitung kappa dan membuat `train.csv` serta `test.csv`.
4. `01_data_understanding`.
5. `03_modeling`.
6. `04_evaluation`.

Notebook 00 hanya membaca data mentah, jadi bisa dijalankan kapan saja. Untuk menjalankan semua notebook sekaligus:

```powershell
jupyter nbconvert --to notebook --execute --inplace notebooks/0*.ipynb
```

Kode di `scraping/` tidak perlu dijalankan lagi. Kalau scraper dijalankan, file di `data/raw/` akan ditulis ulang; penjelasannya ada di `scraping/README.md`.
