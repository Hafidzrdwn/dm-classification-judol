# Klasifikasi Komentar Judi Online (Judol) pada YouTube dan TikTok Berbahasa Indonesia

> **Studi Ketidakseimbangan Kelas (*Class Imbalance*) pada Deteksi Komentar Promosi Judi Online Berbahasa Indonesia**
>
> Final Project Data Mining — Kelas C, Kelompok 01 | Program Studi Sistem Informasi, UPN "Veteran" Jawa Timur

| Anggota | NPM | Fokus Utama |
| --- | --- | --- |
| Hafidz Ridwan Cahya | 23082010093 | Data Preparation, Modeling, Lingkungan |
| Fajar Ramadhandi Hidayat | 23082010099 | Data Understanding (EDA), Anotasi, Dashboard Streamlit |
| Muhammad Fawwaz Dhiaulhaq Hud | 23082010127 | Evaluation, Analisis Kesalahan, Laporan |

**Dashboard Interaktif:** [dm-classification-judol.streamlit.app](https://dm-classification-judol.streamlit.app/)

---

## Ringkasan Proyek

Kolom komentar media sosial di Indonesia semakin sering menjadi target spam promosi judi online (*judol*). Dalam kondisi nyata, komentar promosi tersebut hanya merupakan sebagian kecil dari seluruh komentar pengguna sehingga membentuk distribusi kelas yang sangat tidak seimbang (*imbalanced data*). Pelaku juga kerap menyamarkan nama situs dan kata kunci memakai huruf bergaya Unicode (misalnya `𝗠𝗔𝗫𝗪𝗜𝗡`), huruf mirip dari aksara Sirilik/Yunani, maupun spasi antarhuruf (`m a x w i n`).

Alih-alih sekadar mengejar skor akurasi tertinggi, penelitian ini menjadikan **ketidakseimbangan kelas sebagai objek kajian utama** melalui eksperimen terkontrol (satu faktor pembeda antar-skenario) mengikuti kerangka **CRISP-DM**:

1. **RQ1 (Dampak *Class Imbalance*):** Seberapa besar dampak ketidakseimbangan kelas terhadap deteksi komentar `judol` jika tidak ditangani?
2. **RQ2 (Level Algoritma vs Level Data):** Mana yang lebih efektif antara pembobotan kelas (`class_weight='balanced'`) dan *oversampling* (`SMOTE`), serta berapa besar *trade-off* antara *recall* dan *precision* yang harus dibayar?
3. **RQ3 (Pengaruh Algoritma):** Dengan penanganan ketidakseimbangan terbaik, apakah penggantian algoritma dari *Logistic Regression* ke *LinearSVC* memberi perbedaan yang berarti?
4. **RQ Tambahan (Normalisasi Teks Tersamar):** Apakah normalisasi teks tersamar (Unicode NFKC dan penggabungan huruf berspasi) meningkatkan kemampuan deteksi pada komentar yang disamarkan?

---

## Temuan Utama

Evaluasi dilakukan menggunakan *stratified 5-fold cross-validation* pada data latih (**8.949 komentar**, 559 `judol`), kemudian **data uji dibuka satu kali** (**2.238 komentar**, 140 `judol`) setelah daftar skenario dikunci. Seluruh angka bersumber langsung dari `results/tables/hasil_skenario.csv`.

| Skenario | Perlakuan | F1 Judol (5-Fold CV) | F1 Judol (Test) | Recall (Test) | Precision (Test) | PR-AUC (Test) | Accuracy (Test) |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Dummy** | Menebak kelas mayoritas (`umum`) | 0,000 ± 0,000 | 0,000 | 0,000 | 0,000 | 0,063 | 0,937 |
| **S1** | TF-IDF (1–2 gram) + *Logistic Regression* (tanpa penanganan) | 0,129 ± 0,047 | 0,236 | 0,136 | 0,905 | 0,740 | 0,945 |
| **S2** | S1 + `class_weight='balanced'` | 0,748 ± 0,040 | 0,772 | 0,786 | 0,759 | 0,776 | 0,971 |
| **S3** | S1 + `SMOTE(k=5)` di dalam *pipeline* | 0,741 ± 0,043 | 0,759 | 0,743 | 0,776 | 0,780 | 0,971 |
| **S4** | S2 dengan algoritma *LinearSVC* | 0,783 ± 0,040 | 0,788 | 0,729 | **0,857** | **0,837** | **0,975** |
| **S5** | **S2 + normalisasi teks tersamar (NFKC + spasi)** | **0,799 ± 0,029** | **0,794** | **0,829** | 0,763 | 0,807 | 0,973 |

**Poin penting hasil penelitian:**

- **Akurasi menyesatkan pada data timpang (RQ1):** Model *Dummy* sudah mencapai akurasi **0,937** tanpa menangkap satu pun komentar `judol`. Tanpa penanganan (S1), model meloloskan **121 dari 140** komentar `judol` pada data uji (*recall* 0,136), padahal PR-AUC sudah mencapai 0,740.
- **Pembobotan kelas setara dengan SMOTE dan lebih praktis (RQ2):** Selisih F1 CV antara S2 (0,748) dan S3 (0,741) berada jauh di bawah simpangan baku. Pembobotan kelas dipilih karena lebih sederhana, tidak menambah sampel sintetis pada matriks TF-IDF yang jarang, dan menaikkan *recall* CV hingga +0,662 dengan penurunan *precision* sekitar 0,155.
- **Penggantian algoritma menggeser titik operasi (RQ3):** *LinearSVC* (S4) tidak mengubah F1 secara berarti dibanding S2 (selisih CV +0,035 < std 0,040), tetapi menekan *False Positive* secara signifikan (hanya 17 FP pada data uji dengan *precision* 0,857).
- **Normalisasi teks tersamar memberi dampak terbesar (RQ Tambahan):** Menyatukan variasi huruf bergaya Unicode dan huruf berspasi menaikkan F1 CV S5 menjadi **0,799** (+0,051 > std) serta mendongkrak *recall* pada subset komentar yang terdampak normalisasi dari **0,691 → 0,840**.
- **Cek ketahanan terhadap video baru (*Grouped Cross-Validation*):** Saat dievaluasi menggunakan *StratifiedGroupKFold* berbasis `video_id` pada data latih (`results/tables/cv_per_video.csv`), F1 S5 turun dari **0,799** menjadi **0,644 ± 0,075**. Temuan ini menunjukkan bahwa skor data uji berlaku untuk video yang telah terwakili pada data latih, sedangkan generalisasi ke video baru memerlukan cakupan video latih yang lebih luas.

---

## Dataset dan Transparansi Pelabelan

Data dikumpulkan pada **2 Desember 2026** dan dibekukan tanpa penambahan data baru:

| Sumber | Metode Pengumpulan | Komentar Mentah | Video Berkomentar |
| --- | --- | :---: | :---: |
| YouTube | YouTube Data API v3 resmi (kueri topik umum + bertarget) | 11.094 | 78 |
| TikTok | Playwright mode tamu tanpa login (kueri jargon + topik umum) | 3.503 | 44 |
| **Total Mentah** | **Digabung (`platform` hanya sebagai metadata, bukan fitur)** | **14.597** | **122** |

**Alur pembersihan dan pelabelan:**

1. Pembuangan 71 teks kosong dan 1.364 duplikat ternormalisasi lintas platform (prioritas YouTube → TikTok) dilakukan **sebelum pelabelan dan pembagian data**, menyisakan **13.162 komentar unik**.
2. **Pelabelan oleh tiga anotator manusia (*LLM-assisted annotation* dengan verifikasi manusia):** Setiap anotator melabeli secara manual sekitar 1.500 komentar dari antreannya, melanjutkan sisa antrean dengan bantuan LLM (Gemini) melalui *few-shot prompting* berbekal contoh label manual dan panduan pelabelan, lalu **memeriksa ulang dan mengoreksi seluruh label usulan** sehingga seluruh label akhir telah diverifikasi manusia.
3. **Validasi kesepakatan (*Inter-Annotator Agreement*):** Sebanyak 150 komentar *overlap* (diperkaya indikator agar tidak didominasi kelas mayoritas) dilabeli manual penuh secara terpisah oleh dua anotator dengan anotator ketiga sebagai penengah netral, menghasilkan **Cohen's Kappa 0,949** (4 kategori) dan **0,982** (biner `judol`/`umum`). Seluruh 177 komentar berlabel `ragu` dibahas bersama (77 `judol`, 53 `umum`, 47 `buang`).
4. Setelah 1.975 komentar `buang` (non-Indonesia / tidak bermakna) dikeluarkan, terbentuk **11.187 komentar berlabel** dengan **699 `judol` (6,2%, rasio 1 : 15,0)**, lalu dibagi 80:20 secara *stratified* berdasarkan kombinasi `label + platform` (`SEED = 42`).

**Privasi:** Identitas akun hanya disimpan sebagai hash SHA-256 bersalt pada data mentah, dan dataset pemodelan tidak membawa kolom identitas maupun `platform`/`kueri_sumber` sebagai fitur.

---

## Struktur Repositori

```text
.
├── notebooks/
│   ├── 00_scraping.ipynb            # Arsip metode pengumpulan data & ringkasan data mentah
│   ├── 01_data_understanding.ipynb  # Business Understanding, EDA mentah, & EDA berlabel 2x2
│   ├── 02_data_preparation.ipynb    # Cleaning, deduplikasi, antrean, Cohen's Kappa, & split
│   ├── 03_modeling.ipynb            # Eksperimen Dummy & S1-S5 (5-fold CV) + evaluasi test set
│   └── 04_evaluation.ipynb          # Error analysis, per platform, templat, grouped CV, & fitur S5
├── src/
│   └── utils.py                     # Fungsi bersama: indikator heuristik, penanda teks, normalisasi S5
├── scraping/                        # Arsip kode pengumpulan data YouTube & TikTok
├── results/
│   ├── tables/                      # Seluruh tabel metrik, log cleaning, kappa, & error analysis (CSV)
│   └── figures/                     # Grafik EDA dan evaluasi (PNG)
├── data/                            # Tidak di-commit (dibagikan terpisah: raw/, labeled/, processed/)
├── docs/
│   └── luaran/                      # Berkas luaran Final Project (FP-DM-C-01-*)
├── streamlit_app.py                 # Dashboard visualisasi EDA dan hasil pemodelan
└── requirements.txt                 # Daftar pustaka Python terpin
```

---

## Cara Menjalankan

### 1. Menyiapkan Lingkungan Python

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Menjalankan Ulang Seluruh Notebook CRISP-DM

Letakkan file data mentah di `data/raw/` dan file label di `data/labeled/`, lalu jalankan notebook sesuai urutan ketergantungan data (`00 → 02 → 01 → 03 → 04`, karena EDA berlabel di `01` membaca `train.csv` hasil `02`):

```powershell
foreach ($nb in "00_scraping", "02_data_preparation", "01_data_understanding", "03_modeling", "04_evaluation") {
    jupyter nbconvert --to notebook --execute --inplace "notebooks/$nb.ipynb"
}
```

Seluruh proses acak memakai `SEED = 42` agar deterministik dan dapat direproduksi. File data mentah, file label tim, dan file diskusi tidak pernah ditimpa oleh kode.

### 3. Menjalankan Dashboard Streamlit secara Lokal

Dashboard hanya membaca tabel di `results/tables/` (tanpa memerlukan folder `data/` maupun berkas model):

```powershell
streamlit run streamlit_app.py
```

---

## Keterbatasan Penelitian

- **Validitas pelabelan:** Cohen's Kappa hanya mengukur kesepakatan pada 150 komentar *overlap* manual, bukan pada porsi komentar yang dibantu LLM; tidak tersedia penanda per baris untuk memisahkan porsi manual murni dan porsi berbantuan LLM.
- **Sampling terarah (*purposive*):** Video TikTok banyak dicari dengan kueri jargon judol sedangkan YouTube didominasi topik umum, sehingga perbandingan porsi antar-platform tidak mencerminkan prevalensi populasi dunia nyata.
- **Generalisasi ke video baru:** *Grouped cross-validation* per video menunjukkan F1 S5 turun dari 0,799 menjadi 0,644 ± 0,075 karena konsentrasi promosi pada sejumlah kecil video.
- **Cakupan normalisasi dan fitur:** Normalisasi S5 belum mencakup huruf kapital kecil (*small caps*), huruf dalam kotak/lingkaran, dan *homoglyph* Sirilik; komentar promosi berupa *mention* akun disertai pujian umum tanpa kata judi masih memerlukan sinyal di luar teks komentar.
