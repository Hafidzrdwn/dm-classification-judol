# Klasifikasi Komentar Judi Online (Judol) pada YouTube dan TikTok Berbahasa Indonesia

Final Project Data Mining, kelas C, kelompok 01, Program Studi Sistem Informasi UPN "Veteran" Jawa Timur.

| Anggota | NPM |
|---|---|
| Hafidz Ridwan Cahya | 23082010093 |
| Fajar Ramadhandi Hidayat | 23082010099 |
| Muhammad Fawwaz Dhiaulhaq Hud | 23082010127 |

Dashboard Streamlit: https://dm-classification-judol.streamlit.app/

Proyek ini mengklasifikasikan komentar YouTube dan TikTok menjadi `judol` (promosi judi online) atau `umum`. Komentar judol jauh lebih sedikit daripada komentar umum, sehingga ketidakseimbangan kelas dijadikan objek kajian:
- seberapa besar pengaruhnya terhadap deteksi judol;
- penanganan mana yang lebih efektif, pembobotan kelas atau SMOTE;
- apakah pilihan algoritma ikut berpengaruh;
- apakah normalisasi teks tersamar (huruf bergaya Unicode, huruf dipisah spasi) membantu.

Alurnya mengikuti CRISP-DM. Teks direpresentasikan dengan TF-IDF kata (1-2 gram), lalu dimodelkan dengan Logistic Regression dan LinearSVC. Metrik utamanya F1 kelas judol. Accuracy hanya acuan karena model yang selalu menebak `umum` pun sudah mencapai 0,937.

## Hasil singkat

Validasi silang 5 lipatan pada data latih (8.949 komentar, 559 judol), lalu data uji dibuka sekali (2.238 komentar, 140 judol).

| Skenario | Perlakuan | F1 judol CV | F1 judol uji | Recall uji | Precision uji |
|---|---|---|---|---|---|
| Dummy | Selalu menebak kelas mayoritas | 0,000 | 0,000 | 0,000 | 0,000 |
| S1 | TF-IDF + Logistic Regression tanpa penanganan | 0,129 ± 0,047 | 0,236 | 0,136 | 0,905 |
| S2 | S1 + pembobotan kelas | 0,748 ± 0,040 | 0,772 | 0,786 | 0,759 |
| S3 | S1 + SMOTE | 0,741 ± 0,043 | 0,759 | 0,743 | 0,776 |
| S4 | S2 dengan LinearSVC | 0,783 ± 0,040 | 0,788 | 0,729 | 0,857 |
| S5 | S2 + normalisasi teks tersamar | 0,799 ± 0,029 | 0,794 | 0,829 | 0,763 |

Angka di atas berasal dari `results/tables/hasil_skenario.csv`. Ringkasnya:
- tanpa penanganan, sebagian besar judol lolos meskipun accuracy tinggi;
- pembobotan kelas dan SMOTE tidak berbeda berarti, dan pembobotan kelas lebih sederhana;
- LinearSVC hanya menggeser keseimbangan ke precision;
- normalisasi teks tersamar memberi kenaikan terbesar.

Pada validasi silang per video, F1 S5 turun menjadi 0,644 ± 0,074 (`results/tables/cv_per_video.csv`). Jadi kinerja pada video yang belum pernah dilihat model lebih rendah daripada skor data uji. Pembahasan lengkapnya ada di laporan.

## Struktur

```
notebooks/
  00_scraping.ipynb            cara data dikumpulkan dan ringkasan data mentah
  01_data_understanding.ipynb  pemahaman masalah, EDA data mentah, dan EDA data berlabel
  02_data_preparation.ipynb    penggabungan, pembersihan, antrean pelabelan, kappa, label, split
  03_modeling.ipynb            skenario Dummy dan S1-S5, validasi silang, pengujian sekali pada data uji
  04_evaluation.ipynb          analisis kesalahan, metrik per platform, kebocoran templat, validasi per video
src/utils.py                   fungsi bersama: indikator heuristik judol, penanda teks tersamar,
                               normalisasi teks, serta penyimpan tabel dan grafik
streamlit_app.py               dashboard Streamlit untuk EDA dan hasil pemodelan
scraping/                      kode scraping YouTube dan TikTok (arsip)
data/raw/                      data mentah hasil scraping (tidak ikut git)
data/labeled/                  antrean dan hasil pelabelan (tidak ikut git)
data/processed/                data bersih, data berlabel, train, test (tidak ikut git)
data/arsip_scraping/           file state scraping, bukan dataset (tidak ikut git)
results/tables/, figures/      semua tabel dan grafik hasil notebook
docs/laporan/                  skrip pembuat laporan, kode diagram Mermaid, gambar pendukung
docs/luaran/                   berkas yang dikumpulkan (FP-DM-C-01-*)
```

## Data

Komentar diambil pada 2 Desember 2026 dan tidak ditambah lagi setelahnya.

| File | Isi | Komentar |
|---|---|---|
| `data/raw/yt_comments_raw.csv` | Komentar YouTube, lewat YouTube Data API v3 | 11.094 |
| `data/raw/tt_comments_raw.csv` | Komentar TikTok, lewat Playwright tanpa login | 3.503 |
| `data/raw/yt_videos.csv`, `tt_videos.csv` | Daftar video beserta kueri asalnya | |
| `data/raw/yt_video_probes.csv`, `tt_video_probes.csv` | Catatan pemeriksaan video saat scraping | |

Setelah teks kosong dan duplikat dibuang, tersisa 13.162 komentar untuk dilabeli. Pelabelan dikerjakan tiga anotator. Setiap anotator melabeli secara manual sekitar 1.500 komentar dari antreannya. Sisa antrean dilanjutkan dengan bantuan LLM (Gemini) lewat contoh label manual anotator itu, lalu semua label usulan diperiksa ulang dan dikoreksi oleh anotator yang sama. Sebanyak 150 komentar overlap dilabeli manual penuh oleh dua anotator untuk menghitung Cohen's Kappa (biner 0,982). Dataset berlabel akhir berisi 11.187 komentar, 699 di antaranya judol (6,2%).

ID penulis dan kreator hanya disimpan sebagai hash, dan dataset untuk pemodelan tidak membawa kolom identitas. Folder `data/` tidak ikut git, jadi file data diambil dari folder bersama tim lalu ditaruh di `data/raw/` dan `data/labeled/` dengan nama yang sama.

## Menjalankan

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Urutan menjalankan notebook:
1. `00_scraping`: ringkasan data mentah, bisa dijalankan kapan saja.
2. `02_data_preparation`: pembersihan, antrean, kappa, penggabungan label, dan pembagian data latih dan uji.
3. `01_data_understanding`: dijalankan setelah 02 karena EDA data berlabel membaca `train.csv`.
4. `03_modeling`.
5. `04_evaluation`.

Untuk menjalankan semuanya sekaligus:

```powershell
foreach ($nb in "00_scraping", "02_data_preparation", "01_data_understanding", "03_modeling", "04_evaluation") {
    jupyter nbconvert --to notebook --execute --inplace "notebooks/$nb.ipynb"
}
```

Semua proses acak memakai seed 42, sehingga hasilnya sama setiap kali dijalankan. Notebook tidak menulis ulang data mentah maupun file label. File diskusi tim (`ketidaksepakatan_overlap.csv`, `ragu_untuk_dibahas.csv`) hanya dibuat jika belum ada.

Kode di `scraping/` tidak perlu dijalankan lagi. Kalau scraper dijalankan, file di `data/raw/` akan ditulis ulang. Penjelasannya ada di `scraping/README.md`.

## Aplikasi Streamlit

Dashboard berisi metrik utama serta dua tab, EDA dan hasil pemodelan. Semua angka dan grafiknya dibangun dari tabel di `results/tables/`, jadi aplikasi tidak butuh folder `data/` dan tidak memuat model.

```powershell
streamlit run streamlit_app.py
```

Versi online di https://dm-classification-judol.streamlit.app/ di-deploy lewat Streamlit Community Cloud dari repositori ini, dengan `streamlit_app.py` sebagai file utama. Folder `results/` dan `requirements.txt` harus ikut di repositori.

## Laporan dan berkas luaran

Laporan dibuat dari skrip supaya angkanya selalu sama dengan `results/tables/`. Skrip ini membutuhkan `python-docx`, yang tidak termasuk `requirements.txt` karena hanya dipakai untuk menyusun dokumen.

```powershell
pip install python-docx
python docs/laporan/render_diagram.py   # diagram Mermaid ke PNG (butuh Playwright + Chromium)
python docs/laporan/buat_laporan.py     # docs/luaran/FP-DM-C-01-REPORT.docx
python docs/laporan/buat_luaran.py      # salinan DATASET dan KODEPROGRAM, READ-ME, LINKSTREAMLIT
```

Setelah DOCX dibuat, buka di Microsoft Word lalu tekan Ctrl+A, F9 untuk memperbarui daftar isi, nomor tabel dan gambar, serta rujukan silang. Cara lainnya adalah menjalankan `docs/laporan/perbarui_field.ps1`, yang sekaligus mengekspor PDF.

Berkas yang dikumpulkan ada di `docs/luaran/`:

| Berkas | Isi |
|---|---|
| `FP-DM-C-01-REPORT.pdf` | Laporan BAB I-V |
| `FP-DM-C-01-DATASET-1..11.csv` | Data mentah (1-4) dan file label tim (5-11) |
| `FP-DM-C-01-KODEPROGRAM-1..7` | Notebook 00-04, `src/utils.py`, `streamlit_app.py` |
| `FP-DM-C-01-READ-ME.pdf` | Isi setiap berkas dan cara menjalankannya |
| `FP-DM-C-01-LINKSTREAMLIT.pdf` | Tautan dashboard Streamlit |
