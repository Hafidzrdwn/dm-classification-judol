# Templat Temuan

Status: **terisi 2026-12-17** dari `results/` setelah test dibuka (Dummy + S1–S5). Templat kosong asli: struktur setiap skenario mengikuti butir 1–7 di bawah, dan rangkuman mengikuti B.1–B.5.

Isi bagian A untuk setiap skenario segera setelah hasil CV-nya keluar. Isi kolom test setelah test dibuka (sekali, untuk semua skenario). Bagian B diisi di akhir dan menjadi bahan BAB IV–V.

Aturan pengisian:
- **Setiap angka disertai sumber file** (misalnya `results/tables/hasil_skenario.csv`). Jika angkanya belum ada, tulis `TIDAK DITEMUKAN`.
- Bandingkan hanya dengan pembanding yang berbeda **satu faktor**. Jangan menulis "meningkatkan" tanpa pembanding itu.
- Selisih yang lebih kecil dari std CV ditulis "tidak berbeda berarti", bukan "lebih baik".
- Angka indikator heuristik ditandai "indikator, bukan label".

---

## A. Temuan per skenario

### Skenario `s1`: Baseline tanpa penanganan

**1. Pertanyaan.** RQ1.

**2. Perlakuan dan pembanding.** Perlakuan: TF-IDF 1-2 gram + LR tanpa penanganan. Pembanding: `dummy`. Faktor diubah: - (baseline). Alasan: a (RQ1). Hipotesis: accuracy dekat Dummy, recall judol jauh di bawah precision.

**3. Hasil** (sumber: `results/tables/hasil_skenario.csv`, `cm_s1.csv`)

| Metrik | Pembanding `dummy` CV | `s1` CV | Selisih | Test `s1` |
|---|---|---|---|---|
| F1 judol (utama) | 0,000 ± 0,000 | 0,129 ± 0,047 | +0,129 | 0,236 |
| Recall judol | 0,000 ± 0,000 | 0,070 ± 0,027 | +0,070 | 0,136 |
| Precision judol | 0,000 ± 0,000 | 0,920 ± 0,078 | +0,920 | 0,905 |
| PR-AUC | 0,062 ± 0,000 | 0,761 ± 0,019 | +0,699 | 0,740 |
| Macro-F1 | 0,484 ± 0,000 | 0,549 ± 0,024 | +0,066 | 0,604 |
| Accuracy (acuan; Dummy CV 0,9375) | 0,938 ± 0,000 | 0,942 ± 0,002 | +0,004 | 0,945 |

Confusion matrix test (`cm_s1.csv`): TN 2096, FP 2, FN 121, TP 19.

**4. Perbandingan.** Selisih F1 judol terhadap `dummy`: +0,129, std CV terbesar 0,047, jadi lebih besar dari std (berbeda berarti).

**5. Error analysis** (sumber: `results/tables/error_analysis_s1.csv`, test: `error_analysis_test_s1.csv`)

| Pola (OOF) | Porsi di kesalahan | Porsi di pembanding |
|---|---|---|
| FN tersamar (n kesalahan 520) | 51,7% | 50,8% |
| FN tiktok (n kesalahan 520) | 22,1% | 23,4% |

**6. Tafsir.** Dampak imbalance besar: model hanya menangkap sebagian kecil judol pada batas 0,5, padahal PR-AUC sudah tinggi. Masalahnya ada di keputusan yang condong ke mayoritas, bukan di kemampuan membedakan.

**7. Keputusan berikutnya.** Lanjut ke S2/S3 (recall rendah, sesuai tafsir kartu).

---

### Skenario `s2`: Pembobotan kelas

**1. Pertanyaan.** RQ2.

**2. Perlakuan dan pembanding.** Perlakuan: S1 + class_weight='balanced'. Pembanding: `s1`. Faktor diubah: pembobotan kelas. Alasan: a, d (level algoritma dicoba pertama). Hipotesis: recall naik, precision turun.

**3. Hasil** (sumber: `results/tables/hasil_skenario.csv`, `cm_s2.csv`)

| Metrik | Pembanding `s1` CV | `s2` CV | Selisih | Test `s2` |
|---|---|---|---|---|
| F1 judol (utama) | 0,129 ± 0,047 | 0,748 ± 0,040 | +0,619 | 0,772 |
| Recall judol | 0,070 ± 0,027 | 0,732 ± 0,049 | +0,662 | 0,786 |
| Precision judol | 0,920 ± 0,078 | 0,765 ± 0,032 | -0,155 | 0,759 |
| PR-AUC | 0,761 ± 0,019 | 0,791 ± 0,016 | +0,030 | 0,776 |
| Macro-F1 | 0,549 ± 0,024 | 0,866 ± 0,021 | +0,316 | 0,878 |
| Accuracy (acuan; Dummy CV 0,9375) | 0,942 ± 0,002 | 0,969 ± 0,004 | +0,028 | 0,971 |

Confusion matrix test (`cm_s2.csv`): TN 2063, FP 35, FN 30, TP 110.

**4. Perbandingan.** Selisih F1 judol terhadap `s1`: +0,619, std CV terbesar 0,047, jadi lebih besar dari std (berbeda berarti).

**5. Error analysis** (sumber: `results/tables/error_analysis_s2.csv`, test: `error_analysis_test_s2.csv`)

| Pola (OOF) | Porsi di kesalahan | Porsi di pembanding |
|---|---|---|
| FN tersamar (n kesalahan 150) | 58,7% | 50,8% |
| FP pendek (n kesalahan 125) | 33,6% | 27,3% |
| FP tiktok (n kesalahan 125) | 20,0% | 13,7% |

**6. Tafsir.** Pembobotan menggeser keputusan ke kelas judol dengan harga precision yang sepadan untuk moderasi.

**7. Keputusan berikutnya.** Dipilih sebagai penanganan terbaik (D-027), basis S4 dan S5.

---

### Skenario `s3`: SMOTE di dalam fold latih

**1. Pertanyaan.** RQ2.

**2. Perlakuan dan pembanding.** Perlakuan: imblearn Pipeline TF-IDF → SMOTE(k=5) → LR. Pembanding: `s1 (lalu s2)`. Faktor diubah: resampling. Alasan: a (level data vs algoritma). Hipotesis: belum pasti, titik sintetis di TF-IDF jarang.

**3. Hasil** (sumber: `results/tables/hasil_skenario.csv`, `cm_s3.csv`)

| Metrik | Pembanding `s1` CV | `s3` CV | Selisih | Test `s3` |
|---|---|---|---|---|
| F1 judol (utama) | 0,129 ± 0,047 | 0,741 ± 0,043 | +0,612 | 0,759 |
| Recall judol | 0,070 ± 0,027 | 0,701 ± 0,052 | +0,631 | 0,743 |
| Precision judol | 0,920 ± 0,078 | 0,785 ± 0,036 | -0,135 | 0,776 |
| PR-AUC | 0,761 ± 0,019 | 0,788 ± 0,020 | +0,027 | 0,780 |
| Macro-F1 | 0,549 ± 0,024 | 0,862 ± 0,023 | +0,313 | 0,872 |
| Accuracy (acuan; Dummy CV 0,9375) | 0,942 ± 0,002 | 0,969 ± 0,005 | +0,028 | 0,971 |

Confusion matrix test (`cm_s3.csv`): TN 2068, FP 30, FN 36, TP 104.

**4. Perbandingan.** Selisih F1 judol terhadap `s1`: +0,612, std CV terbesar 0,047, jadi lebih besar dari std (berbeda berarti).

**5. Error analysis** (sumber: `results/tables/error_analysis_s3.csv`, test: `error_analysis_test_s3.csv`)

| Pola (OOF) | Porsi di kesalahan | Porsi di pembanding |
|---|---|---|
| FN tersamar (n kesalahan 167) | 59,3% | 50,8% |
| FP pendek (n kesalahan 107) | 35,5% | 27,3% |

**6. Tafsir.** SMOTE sama efektifnya dengan pembobotan (selisih F1 vs S2 di bawah std), tidak memberi nilai tambah dan lebih rumit.

**7. Keputusan berikutnya.** Tidak dipilih; S2 lebih sederhana (D-027).

---

### Skenario `s4`: LinearSVC

**1. Pertanyaan.** RQ3.

**2. Perlakuan dan pembanding.** Perlakuan: TF-IDF + LinearSVC(class_weight='balanced'). Pembanding: `s2`. Faktor diubah: algoritma. Alasan: a (RQ3), d (arahan dosen). Hipotesis: perbedaan kecil.

**3. Hasil** (sumber: `results/tables/hasil_skenario.csv`, `cm_s4.csv`)

| Metrik | Pembanding `s2` CV | `s4` CV | Selisih | Test `s4` |
|---|---|---|---|---|
| F1 judol (utama) | 0,748 ± 0,040 | 0,783 ± 0,040 | +0,035 | 0,788 |
| Recall judol | 0,732 ± 0,049 | 0,701 ± 0,051 | -0,030 | 0,729 |
| Precision judol | 0,765 ± 0,032 | 0,888 ± 0,027 | +0,123 | 0,857 |
| PR-AUC | 0,791 ± 0,016 | 0,839 ± 0,013 | +0,048 | 0,837 |
| Macro-F1 | 0,866 ± 0,021 | 0,885 ± 0,021 | +0,019 | 0,887 |
| Accuracy (acuan; Dummy CV 0,9375) | 0,969 ± 0,004 | 0,976 ± 0,004 | +0,007 | 0,975 |

Confusion matrix test (`cm_s4.csv`): TN 2081, FP 17, FN 38, TP 102.

**4. Perbandingan.** Selisih F1 judol terhadap `s2`: +0,035, std CV terbesar 0,040, jadi tidak berbeda berarti.

**5. Error analysis** (sumber: `results/tables/error_analysis_s4.csv`, test: `error_analysis_test_s4.csv`)

| Pola (OOF) | Porsi di kesalahan | Porsi di pembanding |
|---|---|---|
| FN tersamar (n kesalahan 167) | 55,1% | 50,8% |
| FP tiktok (n kesalahan 49) | 30,6% | 13,7% |

**6. Tafsir.** Algoritma tidak mengubah F1 secara berarti (selisih di bawah std), tetapi menggeser trade-off ke precision; PR-AUC naik melebihi std.

**7. Keputusan berikutnya.** Selesai; LR tetap model utama karena bobot kata terbaca.

---

### Skenario `s5`: Normalisasi teks tersamar

**1. Pertanyaan.** RQ tambahan.

**2. Perlakuan dan pembanding.** Perlakuan: S2 + preprocessor NFKC + lower + gabung huruf berspasi. Pembanding: `s2`. Faktor diubah: preprocessing. Alasan: b (EDA: 50,8% judol train tersamar), c (FN S2 kelebihan tersamar). Hipotesis: recall judol naik pada subset tersamar.

**3. Hasil** (sumber: `results/tables/hasil_skenario.csv`, `cm_s5.csv`)

| Metrik | Pembanding `s2` CV | `s5` CV | Selisih | Test `s5` |
|---|---|---|---|---|
| F1 judol (utama) | 0,748 ± 0,040 | 0,799 ± 0,029 | +0,051 | 0,794 |
| Recall judol | 0,732 ± 0,049 | 0,816 ± 0,037 | +0,084 | 0,829 |
| Precision judol | 0,765 ± 0,032 | 0,784 ± 0,028 | +0,018 | 0,763 |
| PR-AUC | 0,791 ± 0,016 | 0,841 ± 0,011 | +0,049 | 0,807 |
| Macro-F1 | 0,866 ± 0,021 | 0,893 ± 0,015 | +0,027 | 0,890 |
| Accuracy (acuan; Dummy CV 0,9375) | 0,969 ± 0,004 | 0,974 ± 0,004 | +0,005 | 0,973 |

Confusion matrix test (`cm_s5.csv`): TN 2062, FP 36, FN 24, TP 116.

**4. Perbandingan.** Selisih F1 judol terhadap `s2`: +0,051, std CV terbesar 0,040, jadi lebih besar dari std (berbeda berarti).

**5. Error analysis** (sumber: `results/tables/error_analysis_s5.csv`, test: `error_analysis_test_s5.csv`)

| Pola (OOF) | Porsi di kesalahan | Porsi di pembanding |
|---|---|---|
| FN tersamar (n kesalahan 103) | 47,6% | 50,8% |
| FN pendek (n kesalahan 103) | 12,6% | 5,7% |
| FN tiktok (n kesalahan 103) | 34,0% | 23,4% |

**6. Tafsir.** Normalisasi menyatukan varian huruf bergaya sehingga contoh saling menguatkan. Sisa FN: kapital kecil, huruf dalam kotak, mention + pujian umum, nama situs polos.

**7. Keputusan berikutnya.** Skenario dengan F1 CV tertinggi; daftar dikunci (D-028), test dibuka sekali.

---

## B. Rangkuman akhir

### B.1 Jawaban per RQ

| RQ | Jawaban | Bukti |
|---|---|---|
| RQ1 | Dampak besar: tanpa penanganan model meloloskan sebagian besar judol meski accuracy tinggi; masalahnya di keputusan, bukan pemisahan kelas | S1 F1 CV 0,129, recall 0,070, PR-AUC 0,761; Dummy accuracy 0,9375 (`hasil_skenario.csv`) |
| RQ2 | Pembobotan kelas dan SMOTE setara; pembobotan dipilih karena lebih sederhana. Trade-off: precision turun ±15 poin untuk recall naik ±66 poin | S2 F1 0,748 ± 0,040, S3 0,741 ± 0,043 |
| RQ3 | Algoritma tidak mengubah F1 berarti, tetapi LinearSVC menggeser ke precision | S4 F1 0,783 ± 0,040, precision 0,888 vs S2 0,765 |
| RQ tambahan | Normalisasi menaikkan F1 berarti, terutama pada judol tersamar | S5 F1 0,799 ± 0,029; recall terdampak 0,691 → 0,840 (`recall_terdampak_normalisasi.csv`) |

### B.2 Rekomendasi penanganan imbalance
Untuk komentar media sosial berbahasa Indonesia dengan rasio judol sekitar 1 : 15,0 (`eda_berlabel_platform.csv`), rekomendasinya pembobotan kelas (`class_weight='balanced'`) ditambah normalisasi teks tersamar (S5, F1 test 0,794). SMOTE tidak diperlukan. Jika FP lebih mahal, LinearSVC (S4, precision test 0,857). Tidak berlaku untuk promosi tanpa teks judi (mention + pujian umum).

### B.3 Temuan tambahan
- **Per platform** (`metrik_per_platform.csv`): F1 test S5 YouTube 0,821, TikTok 0,706; judol TikTok test hanya 33, sehingga tidak stabil. Porsi judol TikTok lebih tinggi karena cara pengambilan video (kata kunci judol).
- **Kebocoran templat** (`kebocoran_templat.csv`): 14 dari 140 judol test (10,0%) templatnya ada di train; F1 S5 templat baru 0,782, templat lama 0,903.
- **Validasi silang per video** (`cv_per_video.csv`, `cv_per_video_platform.csv`, `fold_per_video.csv`; data latih saja, S2 dan S5):
  - Fold tetap seimbang: 102-123 judol per fold (22-32 TikTok).
  - F1 turun: S2 0,748 → 0,596 ± 0,087, S5 0,799 → 0,644 ± 0,075. Penurunan sekitar 0,15 melebihi std, jadi sebagian kemampuan model berasal dari pola khas per video.
  - Turun di kedua platform (S5 YouTube 0,812 → 0,661, TikTok 0,756 → 0,596).
  - S5 tetap di atas S2, tetapi selisihnya 0,048, di bawah std.
- **Validitas label** (`kappa.csv`): kappa semua kategori 0,949, biner 0,982 (hampir sempurna), pada overlap 150 yang diperkaya indikator. Indikator kata kunci (indikator, bukan label): presisi YouTube 0,825, TikTok 0,216; recall 0,778 / 0,360.

### B.4 Keterbatasan
- Pelabelan manual lalu dibantu LLM (Gemini) dengan pemeriksaan ulang; tidak ada penanda per baris, kappa hanya mencakup overlap manual yang diperkaya indikator.
- Judol TikTok di test sedikit, sehingga skor per platform tidak stabil.
- Split acak per komentar: komentar dari video yang sama bisa ada di train dan test. Diukur dengan validasi silang per video: F1 S5 untuk video baru sekitar 0,644, bukan 0,79. Skor test berlaku untuk video yang sudah dikenal.
- Normalisasi belum menangani huruf kapital kecil, huruf dalam kotak/lingkaran, dan homoglyph Sirilik.
- Tanpa tuning hyperparameter (di luar cakupan).

### B.5 Saran penelitian lanjutan
- Perluas normalisasi (kapital kecil, huruf kotak/lingkaran, pemetaan homoglyph), berdasar sisa FN S5.
- Coba n-gram karakter untuk nama situs yang terus berubah.
- Pakai informasi di luar teks (akun yang di-mention) untuk promosi tanpa kata judi.
- Perbanyak jumlah video di data latih, dan bandingkan skenario dengan split per video sejak awal.
- Data YouTube berbasis jargon untuk memisahkan efek platform dari efek cara pengambilan data.
