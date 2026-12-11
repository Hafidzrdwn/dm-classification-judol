# Templat Temuan

Isi bagian A untuk setiap skenario segera setelah hasil CV-nya keluar. Isi kolom test setelah test dibuka (sekali, untuk semua skenario). Bagian B diisi di akhir dan menjadi bahan BAB IV–V.

Aturan pengisian:
- **Setiap angka disertai sumber file** (misalnya `results/tables/hasil_skenario.csv`). Jika angkanya belum ada, tulis `TIDAK DITEMUKAN`.
- Bandingkan hanya dengan pembanding yang berbeda **satu faktor**. Jangan menulis "meningkatkan" tanpa pembanding itu.
- Selisih yang lebih kecil dari std CV ditulis "tidak berbeda berarti", bukan "lebih baik".
- Angka indikator heuristik ditandai "indikator, bukan label".

---

## A. Temuan per skenario

### Skenario `<sX>`: `<nama singkat>`

**1. Pertanyaan.** RQ yang dijawab, dalam satu kalimat.

**2. Perlakuan dan pembanding.**

| | Isi |
|---|---|
| Perlakuan | |
| Pembanding | |
| Faktor yang diubah (hanya satu) | |
| Alasan dicoba (a/b/c/d) | |
| Hipotesis sebelum dijalankan | |

**3. Hasil** (sumber: `results/tables/hasil_skenario.csv`, `cm_<id>.csv`)

| Metrik (kelas judol kecuali disebut lain) | Pembanding CV (mean ± std) | Skenario CV (mean ± std) | Selisih | Test (setelah dibuka) |
|---|---|---|---|---|
| F1 judol (utama) | | | | |
| Recall judol | | | | |
| Precision judol | | | | |
| PR-AUC | | | | |
| Macro-F1 | | | | |
| Accuracy (acuan, + Dummy) | | | | |

Confusion matrix test (TN, FP, FN, TP):

**4. Perbandingan.**
- Apakah selisih F1 judol lebih besar dari std CV?
- Ke mana trade-off bergerak (recall naik berapa, precision turun berapa)?
- Apakah hasilnya sesuai hipotesis?

**5. Error analysis** (sumber: `results/tables/error_analysis_<id>.csv`; out-of-fold sebelum test dibuka, test sesudahnya)

| Pola | Porsi di FN/FP | Porsi di data pembanding | Contoh singkat (tanpa identitas) |
|---|---|---|---|
| | | | |

**6. Tafsir.** Apa artinya bagi deteksi judol (makna, bukan pengulangan angka)?

**7. Keputusan berikutnya.** Lanjut ke skenario mana dan kenapa (merujuk gerbang di spesifikasi §5.4)? Atau berhenti dengan alasan apa?

---

## B. Rangkuman akhir

### B.1 Jawaban per RQ

| RQ | Jawaban (1–2 kalimat) | Bukti (skenario + angka + file) |
|---|---|---|
| RQ1: dampak imbalance tanpa penanganan | | S1 vs Dummy |
| RQ2: algoritma vs data, dan trade-off-nya | | S2 vs S1, S3 vs S1, S2 vs S3 |
| RQ3: pengaruh pilihan algoritma | | S4 vs terbaik S2/S3 |
| RQ tambahan: normalisasi penyamaran (jika S5 dijalankan) | | S5 vs terbaik |

### B.2 Rekomendasi penanganan imbalance
Untuk data komentar media sosial berbahasa Indonesia dengan rasio judol ±`<rasio dari results>`, penanganan yang direkomendasikan adalah `<...>`, karena `<bukti>`. Kapan rekomendasi ini **tidak** berlaku: `<...>`.

### B.3 Temuan tambahan
- **Per platform** (sumber: `metrik_per_platform.csv`): perbedaan F1 judol YouTube vs TikTok, dengan catatan artefak cara sampling.
- **Kebocoran templat** (sumber: `kebocoran_templat.csv`): porsi judol test yang templatnya ada di train, dan F1 judol pada subset templat baru.
- **Validitas label** (sumber: `kappa.csv`): nilai kappa dan tafsirnya. Jika ada, presisi/recall indikator kata kunci terhadap label manual.

### B.4 Keterbatasan
Rujuk spesifikasi §7. Tambahkan keterbatasan yang muncul selama eksperimen, misalnya pelabelan terpotong cutoff atau kappa pada sampel overlap yang diperkaya.

### B.5 Saran penelitian lanjutan
Hanya saran yang didasari temuan, misalnya representasi karakter n-gram jika penyamaran dominan di FN, atau data YouTube berbasis jargon untuk memisahkan efek platform dari efek sampling.
