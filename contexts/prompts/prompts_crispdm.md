# Prompt Bertahap untuk AI Programmer (urutan CRISP-DM)

Cara pakai:
1. Di awal setiap sesi, tempel **P0**, lalu prompt tahap yang sedang dikerjakan.
2. Satu prompt menghasilkan satu bagian notebook.
3. Pemilik notebook (lihat `07_panduan_tim.md`) menjalankan prompt dan memeriksa **Kriteria selesai** sebelum menandai tahap itu selesai di `05_log_sesi.md`.

Prasyarat sebelum P2/P3: struktur folder target sudah dibuat dengan `contexts/prompts/prompt_refactor_arsitektur.md`, dan lingkungan sudah siap (`08_todo.md` bagian 3).

## Urutan eksekusi

Urutan bab mengikuti CRISP-DM. Urutan kerja menyesuaikan kebutuhan pelabelan:

| Hari | Prompt |
|---|---|
| Jum 11 | P0, refactor, lingkungan |
| Sab 12 | P3 → (label overlap) → P4; paralel P1, P2 |
| Min 13 | Pelabelan; P7 (kerangka saja) |
| Sen 14 | P5 → P6; P8 → P9 → P10, masing-masing diikuti P11; lalu P12 |
| Sel 15 | P13, P14 (bersyarat), P15, P16; P17 halaman 1–2 |
| Rab 16 | P17 halaman 3–4 + deploy, P18 |

---

## P0: Master prompt (tempel di setiap sesi)

```
Kamu AI programmer untuk FP Data Mining: klasifikasi biner komentar judol vs umum,
YouTube + TikTok digabung, ketidakseimbangan kelas sebagai objek penelitian.
Sebelum menulis kode, baca AGENTS.md, contexts/02_spesifikasi.md, contexts/05_log_sesi.md,
dan contexts/04_keputusan.md. Patuhi Aturan Emas (AGENTS.md §2), aturan teknis (§3),
dan larangan metodologis (§3.1).
Kerjakan HANYA tahap yang kuminta di bawah. Notebook harus lolos Restart & Run All.
Angka di markdown harus berasal dari output sel.
Jika ada pemicu bertanya (AGENTS.md §7), berhenti dan tanya dengan format di sana.
Tutup dengan laporan penyelesaian (AGENTS.md §8).
```

---

## Business Understanding

### P1: Bagian pembuka notebook 01 + draf BAB I *(Fajar)*

```
Isi bagian "Business Understanding" di awal notebooks/01_data_understanding.ipynb.
Bagian ini hanya berisi sel markdown, tanpa kode. Isinya diambil dari spesifikasi §1–2:
masalah (spam judol di kolom komentar, sumber §12), tujuan, RQ1–RQ3 + RQ tambahan
bersyarat, alasan task klasifikasi, ukuran keberhasilan (RQ terjawab dengan pembanding
adil, bukan skor tertinggi), dan batasan (§7). Jangan menambah angka yang tidak ada
di spesifikasi.
```

Kriteria selesai:
- [ ] RQ di notebook sama persis dengan spesifikasi §2.2.
- [ ] Setiap angka latar belakang memiliki nomor sumber §12.
- [ ] Batasan menyebut artefak sampling antar-platform dan pembekuan data.

---

## Data Understanding

### P2: EDA data mentah per platform, tanpa label *(Fajar)*

```
Lanjutkan notebooks/01_data_understanding.ipynb, bagian A "Data mentah".
Baca kedua sumber mentah di data/raw/ (YouTube dan TikTok), tanpa mengubah file.
Catatan: file TikTok berisi dua asal scraper. Baris dari scraper rekan ditandai dengan
source videos berawalan "rekan:"; tampilkan jumlahnya terpisah.
Per platform, tampilkan:
- jumlah baris/kolom, tipe, rentang waktu terbit dan scraping, jumlah video, sumber/query;
- teks kosong; duplikat exact dan duplikat ternormalisasi (huruf kecil + spasi dirapikan);
- porsi balasan; distribusi panjang teks;
- konsentrasi komentar per video (top-10 video);
- porsi huruf/angka bergaya Unicode dan homoglyph; perkiraan kasar komentar non-Indonesia;
- porsi indikator judol dari `detect_signals` (`src/utils.py`).
Tandai setiap angka indikator dengan "indikator, bukan label".
Tulis satu paragraf tentang artefak sampling: TikTok dicari lewat jargon judol,
YouTube lewat topik umum.
Simpan grafik ke results/figures/01_*.png dan tabel ringkas ke results/tables/eda_mentah.csv.
Setiap temuan ditulis 1–2 kalimat beserta artinya untuk preparation.
```

Kriteria selesai:
- [ ] Angka mentah cocok dengan file: YouTube 11.094, TikTok 3.503 baris (3.227 scraper proyek + 276 scraper rekan).
- [ ] Tidak ada kolom identitas (handle/channel/author) yang ditampilkan.
- [ ] Semua angka indikator diberi tanda "bukan label".
- [ ] Paragraf artefak sampling ada.

### P6: EDA berlabel 2×2 *(Fajar, setelah P5)*

```
Isi bagian B "Data berlabel" di notebooks/01_data_understanding.ipynb.
Data: data/processed/dataset_berlabel.csv dan train.csv.
Tampilkan:
(1) distribusi kelas 2×2 (umum/judol × YouTube/TikTok), dalam jumlah dan persen,
    beserta rasio imbalance per platform dan total;
(2) duplikat per kelompok 2×2. Duplikat sudah dibuang sebelum pelabelan, jadi setiap
    duplikat diberi label wakilnya, yaitu baris yang dipertahankan dengan teks ternormalisasi sama;
(3) panjang teks, porsi teks tersamar, dan porsi mention per kelompok;
(4) konsentrasi judol per video;
(5) porsi buang/ragu per platform, dari log_cleaning.csv;
(6) opsional: presisi/recall indikator detect_signals terhadap label tim per platform
    ("indikator, bukan label").
Angka yang dipakai untuk gerbang S5 (porsi judol tersamar) dihitung dari train.csv saja.
Simpan 01_distribusi_2x2.png dan results/tables/eda_2x2.csv.
```

Kriteria selesai:
- [ ] Total 2×2 sama dengan jumlah baris `dataset_berlabel.csv`.
- [ ] Duplikat per kelompok dilaporkan.
- [ ] Angka gerbang S5 berasal dari train saja.
- [ ] Interpretasi menyebut artefak sampling.

---

## Data Preparation

### P3: Gabung, cleaning, dedup, dan antrean pelabelan *(Hafidz)*

```
Buat notebooks/02_data_preparation.ipynb bagian A.

Langkah:
1. Baca data/raw/yt_comments_raw.csv + yt_videos.csv dan tt_comments_raw.csv + tt_videos.csv,
   lalu petakan ke skema gabungan (spesifikasi §3.3):
   - comment_id dan video_id dibaca sebagai string;
   - platform (youtube/tiktok);
   - kueri_sumber diambil dari file videos: YouTube → kolom query, TikTok → kolom source;
   - is_reply, published_at, text_original.
   Kolom identitas lain dibuang.
2. Gabung dengan urutan YouTube, lalu TikTok.
3. Buang teks kosong atau yang hanya berisi spasi.
4. Buang duplikat ternormalisasi secara global (huruf kecil + spasi dirapikan), keep='first'.
   Hitung duplikat per platform.
5. Catat setiap langkah ke results/tables/log_cleaning.csv dengan kolom:
   langkah, platform, baris_sebelum, baris_sesudah, dibuang.
6. Simpan data/processed/dataset_bersih.csv.
7. Sampel overlap 150 komentar (random_state=42): 75 berindikator detect_signals dan
   75 tidak. Di setiap setengahnya, komposisi platform proporsional.
   Simpan sebagai data/labeled/antrean_overlap.csv.
8. Sisanya diacak (seed 42) dan dibagi tiga rata per platform, lalu diberi nomor urut
   acak dan disimpan sebagai data/labeled/antrean_hafidz.csv, antrean_fajar.csv, dan
   antrean_fawwaz.csv. Kolomnya: urutan, comment_id, platform, text_original, label, catatan
   (label dan catatan kosong). Nilai indikator TIDAK ikut disimpan.
Jangan menimpa file label_*.csv yang sudah ada. Jangan fit apa pun.
```

Kriteria selesai:
- [ ] Jumlah baris di log sama dengan audit: 14.597 mentah → 14.526 setelah buang kosong → 13.162 setelah dedup. Jika berbeda, selisihnya dijelaskan di markdown.
- [ ] Tidak ada teks ternormalisasi yang kembar di `dataset_bersih.csv`.
- [ ] Gabungan antrean tiga orang + overlap = `dataset_bersih.csv`; setiap `comment_id` muncul tepat sekali.
- [ ] Tidak ada kolom identitas atau indikator di file antrean.
- [ ] `comment_id` TikTok 19 digit utuh (tidak berubah ke notasi ilmiah).

### P4: Kappa overlap *(Hafidz, setelah Fajar dan Fawwaz menyetor overlap)*

```
Isi notebooks/02_data_preparation.ipynb bagian B "Validitas label".
Baca data/labeled/label_overlap_fajar.csv dan label_overlap_fawwaz.csv.
Validasi: 150 baris, comment_id sesuai antrean_overlap, label dalam {judol, umum, buang, ragu},
tidak ada yang kosong.
Hitung Cohen's Kappa (sklearn.metrics.cohen_kappa_score):
  (1) semua kategori apa adanya;
  (2) biner, hanya baris yang dilabeli judol/umum oleh keduanya.
Buat tabel silang antar-pelabel.
Simpan results/tables/kappa.csv (jenis, n, kappa, persen_setuju) dan kappa_silang.csv.
Tulis baris yang tidak disepakati ke data/labeled/ketidaksepakatan_overlap.csv
(comment_id, text_original, label_fajar, label_fawwaz, label_final kosong).
Tafsirkan kappa dengan skala Landis & Koch. Sebutkan bahwa sampel overlap diperkaya
indikator ±50%.
```

Kriteria selesai:
- [ ] `kappa.csv` berisi dua baris (semua kategori dan biner).
- [ ] Baris yang tidak disepakati sudah diekspor untuk dibahas manusia. Kode tidak menulis `label_*.csv`.
- [ ] Hasil diskusi disimpan manusia sebagai `label_overlap_final.csv` (kolom `comment_id`, `label_final`), hanya untuk baris yang tidak disepakati.

### P5: Gabung label, cutoff, dan split *(Hafidz, Senin pagi setelah cutoff)*

```
Isi notebooks/02_data_preparation.ipynb bagian C.
1. Baca label_hafidz/fajar/fawwaz.csv. Validasi: comment_id ada di antreannya,
   label valid, tidak ada id ganda.
   Label overlap: pakai label yang disepakati keduanya; untuk yang tidak disepakati,
   pakai label_final dari label_overlap_final.csv.
2. Hitung baris yang belum dilabeli per pelabel. Tentukan status: lengkap atau terpotong cutoff.
   Jika terpotong, keluarkan 150 baris overlap dari dataset model (spesifikasi §3.5).
3. Keluarkan baris yang belum berlabel, lalu baris buang/ragu (dihitung per platform).
   Catat semuanya di log_cleaning.csv.
4. Simpan data/processed/dataset_berlabel.csv (kolom dataset_bersih + label + pelabel).
5. Split train/test 80:20 stratified pada label + platform, random_state=42.
   Simpan train.csv dan test.csv, serta results/tables/distribusi_split.csv (2×2 per split).
6. Cek perkiraan judol per fold validasi (judol train / 5). Jika < 10, berhenti dan tanya.
```

Kriteria selesai:
- [ ] Tidak ada `comment_id` yang ada di train dan test sekaligus.
- [ ] Proporsi judol per platform di train dan test sama (selisih < 1 poin persen).
- [ ] `log_cleaning.csv` lengkap dari mentah sampai split.
- [ ] Status cutoff dan perlakuan overlap tertulis di markdown dan `05_log_sesi.md`.

---

## Modeling

Semua skenario ditulis di `notebooks/03_modeling.ipynb` dengan pola berikut: kartu skenario → kode → hasil dan temuan. Kartu S1–S5 sudah ada di notebook; isinya setara dengan spesifikasi §5.3, tetapi ditulis tanpa merujuk dokumen. Kartu ditulis **sebelum** kode dijalankan.

### P7: Kerangka evaluasi bersama + Dummy *(Hafidz)*

```
Buat notebooks/03_modeling.ipynb.

Sel awal berisi SEED=42, path, dan daftar skenario.
Muat train.csv. Atur y = 1 untuk judol, strata = label + "_" + platform.
Buat fold SEKALI: list(StratifiedKFold(5, shuffle=True, random_state=42).split(X, strata)).
Fold ini dipakai semua skenario. Cek jumlah judol per fold validasi; tampilkan tabelnya.

Satu fungsi evaluasi untuk semua skenario: evaluasi_skenario(id, pipeline, deskripsi, pembanding, faktor).
Fungsi ini:
- menjalankan cross_validate dengan scoring
  {f1_judol, recall_judol, precision_judol, pr_auc (average_precision), macro_f1, accuracy};
- mengambil prediksi out-of-fold (cross_val_predict, fold sama) beserta skornya
  (predict_proba atau decision_function), lalu menyimpannya ke
  results/tables/oof_<id>.csv (comment_id, platform, label, pred, skor);
- menulis atau mengganti baris <id> di results/tables/hasil_skenario.csv, berisi mean dan std
  setiap metrik CV. Kolom test_* dibiarkan kosong.
Jalankan untuk DummyClassifier(strategy="most_frequent") dengan id "dummy".
Belum ada skenario lain; buat heading S1–S5 dengan TODO.
```

Kriteria selesai:
- [ ] Fold dibuat sekali dan dipakai ulang (bukan `cv=5` di setiap pemanggilan).
- [ ] Baris `dummy` ada di `hasil_skenario.csv`; F1 judol = 0 dan accuracy ≈ porsi umum.
- [ ] Notebook lolos Restart & Run All.

### P8: S1, baseline tanpa penanganan *(Hafidz)*

```
Tambahkan S1 di 03_modeling.ipynb sesuai kartu spesifikasi §5.3:
Pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(max_iter=1000, random_state=42)),
pembanding dummy, dievaluasi dengan evaluasi_skenario.
Tulis hasilnya: accuracy vs Dummy, recall vs precision judol, dan jawaban sementara RQ1.
Jika recall judol sudah tinggi, tandai untuk gerbang setelah S1 (spesifikasi §5.4) dan BERHENTI.
```

Kriteria selesai:
- [ ] Baris `s1` ada di `hasil_skenario.csv` dan `oof_s1.csv` ada.
- [ ] Markdown membandingkan S1 dengan Dummy memakai angka dari output.
- [ ] P11 dijalankan untuk S1.

### P9: S2, `class_weight='balanced'` *(Hafidz)*

```
Tambahkan S2: sama persis dengan S1, hanya LogisticRegression(class_weight='balanced').
Pembanding: S1.
Tulis selisih setiap metrik dan apakah selisih F1 judol > std CV.
Tulis trade-off recall/precision.
```

Kriteria selesai:
- [ ] Diff kode S1 vs S2 hanya `class_weight`.
- [ ] Baris `s2` dan `oof_s2.csv` ada; P11 dijalankan.

### P10: S3, SMOTE di dalam fold *(Hafidz)*

```
Tambahkan S3 dengan imblearn.pipeline.Pipeline(
  TfidfVectorizer(ngram_range=(1, 2)), SMOTE(k_neighbors=5, random_state=42),
  LogisticRegression(max_iter=1000, random_state=42)).
Pembanding: S1, lalu S2.
Pastikan SMOTE hanya berjalan di fold-train: berada di dalam Pipeline dan
cross_validate memakai fold yang sama.
```

Kriteria selesai:
- [ ] `imbalanced-learn` terpin di `requirements.txt`.
- [ ] SMOTE tidak dipanggil di luar Pipeline.
- [ ] Baris `s3` dan `oof_s3.csv` ada; P11 dijalankan.

### P11: Error analysis out-of-fold per skenario *(Fawwaz, setelah setiap skenario)*

```
Di notebooks/04_evaluation.ipynb bagian A, untuk skenario <id>:
Baca results/tables/oof_<id>.csv dan data/processed/train.csv (gabung lewat comment_id).
Hitung penanda pola untuk SEMUA baris train:
  platform, tersamar (huruf/angka bergaya Unicode atau homoglyph), ada_mention,
  ada_angka, pendek (≤ 3 token).
Ambil acak 25 FN dan 25 FP (random_state=42; semua jika jumlahnya kurang) dan tampilkan
teksnya untuk dibaca manusia.
Bandingkan porsi setiap penanda:
  di FN vs di seluruh judol train, dan di FP vs di seluruh umum train.
Simpan results/tables/error_analysis_<id>.csv (kelompok, pola, n, porsi_di_kesalahan,
porsi_di_pembanding).
Pola tambahan yang ditemukan manusia saat membaca sampel ditulis di markdown.
JANGAN memakai test.
```

Kriteria selesai:
- [ ] Hanya memakai data train/OOF.
- [ ] Setiap pola menampilkan dua porsi (kesalahan vs pembanding).
- [ ] Ada 1–3 kalimat yang mengusulkan dampak ke skenario berikutnya.

### P12: Gerbang setelah S1–S3 *(semua, Senin malam)*

```
Di 03_modeling.ipynb, buat sel "Gerbang keputusan" yang membaca hasil_skenario.csv
dan menampilkan tabel S1–S3 + Dummy (mean ± std).
Tulis:
(a) apakah gejala imbalance terkonfirmasi;
(b) penanganan terbaik berdasarkan F1 judol CV. Jika selisih ≤ std, pilih yang lebih sederhana (S2);
(c) apakah S4 dijalankan;
(d) apakah syarat S5 terpenuhi, berdasarkan P6 (train) dan P11;
(e) apakah penyesuaian threshold diperlukan.
Jika (e) ya: pilih threshold dari skor oof_<terbaik>.csv yang memaksimalkan F1 judol,
lalu catat sebagai varian <id>_thr. Ingatkan di markdown bahwa angka CV varian ini optimistis,
karena threshold dipilih dari prediksi yang sama, sehingga angka jujurnya adalah test.
```

Kriteria selesai:
- [ ] Keputusan dicatat sebagai entri baru di `04_keputusan.md` dengan alasan (c).
- [ ] Tidak ada angka test yang dipakai.

### P13: S4, LinearSVC + penanganan terbaik *(Hafidz, jika waktu cukup)*

```
Tambahkan S4: pipeline terbaik dari gerbang, dengan LogisticRegression diganti
LinearSVC(random_state=42). Parameter lain identik.
Pembanding: skenario terbaik.
PR-AUC memakai decision_function.
Tulis jawaban sementara RQ3.
```

Kriteria selesai:
- [ ] Diff dengan pembanding hanya algoritma.
- [ ] Baris `s4`, `oof_s4.csv`; P11 dijalankan.

### P14: S5, normalisasi penyamaran *(Hafidz, hanya jika syarat gerbang terpenuhi)*

```
Tambahkan S5: skenario terbaik + TfidfVectorizer(preprocessor=normalisasi_teks).
Fungsi normalisasi_teks: NFKC → huruf kecil → gabungkan huruf tunggal yang dispasi
(≥ 3 huruf, mis. "m a x w i n" → "maxwin").
Pembanding: skenario terbaik.
Selain metrik bersama, hitung recall judol OOF pada subset tersamar train,
untuk S5 dan pembandingnya.
Catat keterbatasannya: NFKC tidak mengubah huruf Sirilik mirip Latin.
```

Kriteria selesai:
- [ ] Syarat dijalankan dikutip dari P12.
- [ ] Recall subset tersamar dilaporkan untuk kedua skenario.
- [ ] Baris `s5`, `oof_s5.csv`; P11 dijalankan.

---

## Evaluation

### P15: Membuka test sekali *(Hafidz, Selasa siang setelah daftar skenario dikunci)*

```
Di akhir 03_modeling.ipynb, bagian "Evaluasi akhir pada test".
Daftar skenario final (dari 04_keputusan.md) ditulis sebagai variabel di sel awal bagian ini.
Untuk setiap skenario + dummy:
- fit pipeline di seluruh train, lalu prediksi test;
- hitung metrik yang sama;
- isi kolom test_* di hasil_skenario.csv;
- simpan results/tables/cm_<id>.csv dan prediksi_test_<id>.csv
  (comment_id, platform, label, pred, skor).
Tidak ada perubahan pipeline, threshold, atau daftar skenario setelah sel ini dijalankan.
```

Kriteria selesai:
- [ ] Daftar skenario dikunci di `04_keputusan.md` sebelum dijalankan.
- [ ] Tanggal/jam pembukaan test dicatat di `05_log_sesi.md`.
- [ ] Restart & Run All berikutnya memberi angka identik (deterministik).

### P16: Notebook evaluasi dan temuan *(Fawwaz)*

```
Lengkapi notebooks/04_evaluation.ipynb bagian B dengan:
(1) tabel perbandingan semua skenario (CV mean ± std dan test) dari hasil_skenario.csv;
(2) grafik F1 judol CV dengan error bar std, beserta pasangan recall/precision judol;
(3) heatmap confusion matrix per skenario;
(4) error analysis test dengan prosedur P11, pada prediksi_test_<id>.csv + test.csv;
(5) metrik test per platform → results/tables/metrik_per_platform.csv;
(6) kebocoran templat (spesifikasi §4 aturan 10): porsi judol test yang templatnya
    ada di train, dan F1 judol pada subset templat baru → results/tables/kebocoran_templat.csv.
Simpan grafik ke results/figures/04_*.png.
Isi contexts/09_template_temuan.md bagian A dan B dengan angka dari results/.
```

Kriteria selesai:
- [ ] Semua angka di markdown dan templat temuan bisa dilacak ke file `results/`.
- [ ] Error analysis test hanya dilakukan setelah P15.
- [ ] Kebocoran templat dan metrik per platform dilaporkan.

---

## Deployment

### P17: Aplikasi Streamlit *(Fajar)*

```
Buat streamlit_app.py di root proyek: satu file, dengan halaman lewat st.sidebar.radio.
Syarat Panduan FP B.4: tampilkan visualisasi EDA dan hasil akhir modeling yang sama dengan laporan.
Halaman:
(1) Ringkasan: masalah, RQ, sumber dan tanggal data, jumlah baris per langkah dari log_cleaning.csv.
(2) EDA: distribusi 2×2, duplikat per kelompok, panjang teks, teks tersamar, kappa.
    Sumber: results/tables/eda_*.csv, kappa.csv, log_cleaning.csv, dan grafik results/figures/01_*.png.
(3) Hasil skenario: tabel hasil_skenario.csv (CV mean ± std dan test), grafik F1 judol
    dengan error bar, pasangan recall/precision judol, dan confusion matrix dari cm_<id>.csv.
(4) Temuan: metrik_per_platform.csv, kebocoran_templat.csv, ringkasan error_analysis_<id>.csv,
    dan jawaban per RQ (teks dari 09_template_temuan.md yang sudah terisi).
Aturan:
- Semua angka dibaca dari results/. Tidak ada angka hardcode.
- Tidak membaca data/ (tidak di-commit dan berisi teks pengguna).
- Tidak memuat atau melatih model.
- Path relatif terhadap lokasi file aplikasi; pakai st.cache_data.
- Jika sebuah file results belum ada, tampilkan "TIDAK DITEMUKAN", bukan angka contoh.
Halaman 1–2 dikerjakan Selasa. Halaman 3–4 dikerjakan setelah P15/P16.
```

Kriteria selesai:
- [ ] `streamlit run streamlit_app.py` jalan lokal tanpa error dan tanpa folder `data/`.
- [ ] Di kode aplikasi tidak ada angka hasil yang ditulis langsung.
- [ ] Ter-deploy di Streamlit Community Cloud. `results/` dan `requirements.txt` ada di repo yang di-deploy.
- [ ] Link dibuka dari browser atau perangkat lain dan berhasil, lalu dicatat untuk `LINKSTREAMLIT.pdf`.

---

## Laporan

### P18: Perakitan laporan dan QA akhir *(Fawwaz + semua)*

```
Bantu merapikan BAB I–V sesuai spesifikasi §9.
BAB IV menafsirkan makna dari 09_template_temuan.md, bukan mengulang BAB III.
Lakukan audit:
(1) setiap angka di laporan cocok dengan file results/ (sebutkan file-nya);
    jika tidak ada, tulis TIDAK DITEMUKAN;
(2) setiap langkah di laporan punya padanan sel di notebook;
(3) Restart & Run All dengan urutan 02 → 01 → 03 → 04 berhasil;
(4) penamaan FP-DM-[KELAS]-[NO]-[JENIS];
(5) dataset mentah untuk dikumpulkan = file sebelum preparation, dan formatnya cocok
    dengan kode load;
(6) setiap angka di Streamlit sama dengan laporan, dan link terbuka dari browser lain;
(7) luaran lengkap sesuai spesifikasi §10.1: REPORT, DATASET, KODEPROGRAM-<n>,
    LINKSTREAMLIT, dan READ-ME yang memetakan setiap file luaran ke isinya dan ke path di kode.
Daftar ketidakkonsistenan ditulis sebagai tabel.
```

Kriteria selesai:
- [ ] Tabel audit tanpa baris "tidak cocok" yang tersisa.
- [ ] Setiap RQ terjawab di BAB V.
- [ ] Rekomendasi dan keterbatasan ada.
- [ ] File terkumpul sebelum Kamis 17 Des.
