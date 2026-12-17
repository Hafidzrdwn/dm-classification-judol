# Spesifikasi Teknis FP Data Mining: Klasifikasi Komentar Judol YouTube + TikTok

*Studi ketidakseimbangan kelas pada deteksi komentar judi online · CRISP-DM · Jupyter Notebook lokal · Tim: Hafidz Ridwan Cahya, Fajar Ramadhandi Hidayat, Muhammad Fawwaz D H · Tenggat Kamis, 17 Desember 2026*

> **Status dokumen.** Versi 11 Desember 2026, disusun ulang setelah konsultasi dosen tanggal yang sama. Versi ini menggantikan seluruh isi versi 3 Desember (judol TikTok, 3 kelas). Dokumen ini adalah sumber kebenaran untuk studi kasus, aturan teknis, skenario, dan metrik. Keputusan dan alasannya ada di `contexts/04_keputusan.md` (D-012–D-024). **Pembaruan 17 Des 2026:** pelabelan dilakukan manual + dibantu LLM (D-023, §3.5), dan dokumen ini dipindah dari `docs/` ke `contexts/` (D-024). Syarat luaran dan penilaian mengikuti `docs/Panduan Final Project Data Mining [UPDATED].pdf` (§10). Dokumen pendamping:
> - `contexts/prompts/prompts_crispdm.md`: prompt bertahap.
> - `contexts/07_panduan_tim.md`: pembagian tugas, jadwal, dan panduan pelabelan.
> - `contexts/09_template_temuan.md`: templat penulisan temuan.
> - `contexts/08_todo.md`: daftar notebook dan perubahan yang belum dikerjakan.
>
> **Istilah.** "S1–S5" di dokumen ini adalah **skenario eksperimen**. Label "S1–S10" di entri lama `05_log_sesi.md`/`04_keputusan.md` merujuk prompt versi lama.

---

## 1. Studi kasus

**Klasifikasi biner komentar `judol` vs `umum`** dari kolom komentar YouTube dan TikTok berbahasa Indonesia. Data kedua platform digabung menjadi satu dataset. Kolom `platform` disimpan sebagai metadata (arahan dosen, 11 Des 2026).

Fokus penelitian bukan mengejar skor tertinggi, melainkan **memahami dampak ketidakseimbangan kelas** dan **membandingkan cara penanganannya**. Arahan dosen: data timpang adalah kondisi nyata dan justru menjadi sumber temuan.

### 1.1 Latar belakang (bahan BAB I)

- Komdigi melaporkan lonjakan 128% komentar spam promosi judol pada Januari–Juni 2026 di sejumlah akun media sosial pemerintah \[1\].
- Pada 1–28 Juni 2026 Komdigi menangani 126.180 konten terkait judol \[2\].
- Pemantauan Komdigi menyebut sebaran komentar spam judol terbanyak di TikTok (35%), Facebook (28%), Instagram (22%), YouTube (10%), dan X (5%) \[3\]. Dua platform di penelitian ini, TikTok dan YouTube, sama-sama tercakup.
- Pakar menilai ini operasi terorganisir yang memakai bot \[4\]. Pada September 2026 Bareskrim mengungkap jaringan judol yang memakai spam komentar \[5\].
- Pembersihan komentar dinilai tanggung jawab utama platform \[6\], sehingga dibutuhkan deteksi otomatis di level komentar.

**Catatan:** angka di atas berasal dari pemberitaan. Sebelum dikutip, buka dan kutip sumber primernya (siaran pers Komdigi).

### 1.2 Kenapa klasifikasi

Target bersifat kategorikal dan keputusan operasionalnya per komentar (tandai atau biarkan). Clustering tidak punya ground truth untuk mengukur benar-salah. Association rules cocok untuk pola keranjang, bukan keputusan per teks.

---

## 2. Tujuan, rumusan masalah, dan cakupan

### 2.1 Tujuan
Mengetahui seberapa besar ketidakseimbangan kelas memengaruhi deteksi komentar judol, dan penanganan mana yang paling efektif untuk data komentar media sosial berbahasa Indonesia. Dari situ disusun rekomendasi untuk kasus serupa.

### 2.2 Rumusan masalah
- **RQ1:** Seberapa besar dampak ketidakseimbangan kelas terhadap kemampuan model mendeteksi komentar judol jika tidak ditangani?
- **RQ2:** Untuk data ini, mana yang lebih efektif: penanganan di level algoritma (pembobotan kelas) atau di level data (resampling)? Berapa trade-off antara recall dan precision kelas judol yang harus dibayar?
- **RQ3:** Dengan penanganan terbaik, apakah pilihan algoritma memberi perbedaan yang berarti?
- **RQ tambahan (bersyarat, S5):** Apakah normalisasi penyamaran Unicode menaikkan recall judol pada komentar yang tersamar? RQ ini dipakai hanya jika EDA berlabel atau error analysis S1–S3 mengonfirmasi polanya (lihat §5.4).

### 2.3 Ukuran keberhasilan
Setiap RQ terjawab dengan bukti pembanding yang adil, **termasuk jawaban "teknik X tidak membantu"**. Skor tertinggi bukan tujuan.

### 2.4 Di luar cakupan
- Deep learning/transformer (IndoBERT), ensemble, tuning hyperparameter, robustness test sintetis, explainability SHAP/LIME.
- Pengecualian: masalah spesifik yang terbukti tidak bisa diselesaikan model linear, dan waktunya cukup.
- Alasannya: arahan dosen berfokus pada proses dan penanganan imbalance, dan tenggatnya 17 Des.
- **Streamlit: wajib, versi minimal (D-018).**
  - Panduan FP resmi (`docs/Panduan Final Project Data Mining [UPDATED].pdf` B.4) mewajibkan hasil EDA dan hasil akhir modeling ditampilkan lewat aplikasi Streamlit, dengan link dikumpulkan dalam PDF terpisah. Bobotnya 10, ditambah 5 untuk kelengkapan.
  - Arahan konsultasi "dashboard/deployment di luar cakupan" ditafsirkan sebagai: **tidak** membangun sistem deployment model (model tersimpan, demo prediksi live, API).
  - Aplikasi hanya menampilkan tabel dan grafik dari `results/`, sehingga angkanya identik dengan laporan.

---

## 3. Data

### 3.1 Sumber

| Kode | Platform | File | Baris mentah | Cara pengumpulan |
|---|---|---|---|---|
| `yt` | YouTube | `data/raw/yt_comments_raw.csv` (+ `yt_videos.csv`) | 11.094 | YouTube Data API v3 resmi, 2 Des 2026 18:33–19:06 UTC. 78 video dari query **topik umum** (berita, olahraga, hiburan, gaming, musik, edukasi) + perluasan channel |
| `tt` | TikTok | `data/raw/tt_comments_raw.csv` (+ `tt_videos.csv`) | 3.503 | Playwright mode tamu, 2 Des 2026, gabungan dua scraper (D-019). **3.227** dari scraper proyek (19:48–20:22 UTC; 27 video dari 8 query **jargon judol**: jackpot, deposit, scatter, gacor, mahjong ways, rtp, togel, maxwin, + 2 sumber umum). **276** dari scraper rekan tim (16:54–17:05 UTC; 17 video dari query `maxwin` + 6 topik umum; `source` berawalan `rekan:`) |

- **Pembekuan data:** tidak ada scraping tambahan. Data dipakai apa adanya (D-016).
- **Komentar penipuan di `..\FP_DM`** tidak dipakai karena berasal dari populasi video yang berbeda (D-016).
- **Data rekan tim sudah digabung** ke file TikTok proyek pada 11 Des (D-019). Hanya baris yang belum ada yang ditambahkan; 35 komentar kembar tidak ikut. Folder `judol-classification-dm/` sudah dihapus.
- **Lokasi file:** kedua platform ada di `data/raw/` dengan awalan `yt_`/`tt_`. Isi file byte-identik dengan hasil scraping (hash SHA-256 diverifikasi, D-022). File state scraping dipisah ke `data/arsip_scraping/`.
- **Kode pengumpulan** ada di `scraping/`. Kode YouTube direkonstruksi dari log sesi pengembangan (D-021).

**Etika dan privasi**
- YouTube diambil lewat API resmi.
- TikTok diambil dari halaman publik dengan batasan berikut: browser berjendela, kecepatan dibatasi, tanpa pengelabuan anti-bot, dan CAPTCHA hanya diselesaikan manusia. Penggunaannya non-komersial dan disetujui dosen. Risiko pelanggaran ketentuan layanan TikTok diakui di laporan.
- Identitas akun hanya disimpan sebagai hash SHA-256 bersalt.
- Dataset gabungan **tidak** membawa kolom identitas (§3.3).

### 3.2 Profil awal (angka acuan audit 11 Des, dihitung ulang setelah penggabungan data rekan)

> ⚠️ "Judol (indikator)" adalah hasil heuristik `detect_signals` di `src/utils.py` (kata kunci, pola nama situs, huruf bergaya). **Itu bukan label.** Sampel acak menunjukkan banyak positif palsu di TikTok, misalnya deposito bank, "campaign RTP", dan "jackpot" berbahasa asing. Angka resmi untuk laporan dihitung ulang dari label tim (manual + dibantu LLM, §3.5).

| Langkah | Baris | Judol (indikator) TikTok | Judol (indikator) YouTube |
|---|---|---|---|
| Mentah | 14.597 | 437 dari 3.503 (12,48%) | 750 dari 11.094 (6,76%) |
| Buang teks kosong (−71) | 14.526 | 437 | 750 |
| Buang duplikat ternormalisasi (−1.364) | 13.162 | 381 dari 2.849 (13,37%) | 505 dari 10.313 (4,90%) |

Temuan yang menentukan desain:
- **Imbalance.** Judol (indikator) 886 dari 13.162 (6,73%) setelah dedup, atau sekitar 1 : 13,9.
- **Duplikat copy-paste terkonsentrasi di YouTube-judol.** Sebanyak 44,9% baris YouTube-judol (indikator) punya kembaran, dibandingkan 7,5% YouTube-umum, 20,8% TikTok-umum, dan 17,8% TikTok-judol. Ada 44 teks ternormalisasi yang muncul di kedua platform. Setelah dedup exact, **8,4%** judol (indikator) masih berbagi templat yang hanya beda @mention atau angka.
- **Konsentrasi per video.** 10 video menyumbang 78,1% (YouTube) dan 73,9% (TikTok) komentar berindikator.
- **Penyamaran.** 554 komentar bersinyal kuat setelah dedup, berupa huruf/angka bergaya Unicode atau nama situs. Contoh: `𝗠𝗔𝗧𝗔𝟭𝟯`, `ＧＡＲＵＤＡ`, `DОRА77` (huruf Sirilik).
- **Bahasa asing.** Hitungan kasar: ±484 komentar TikTok (13,8%) dan ±192 komentar YouTube (1,7%).
- **Beda rasio antar-platform sebagian artefak cara pengumpulan.** TikTok dicari dengan jargon judol, sedangkan YouTube dengan topik umum. Hal ini **wajib** ditulis saat membandingkan platform di EDA.

### 3.3 Desain dataset gabungan

File: `data/processed/dataset_bersih.csv`, satu baris per komentar unik.

| Kolom | Isi | Peran |
|---|---|---|
| `comment_id` | ID asli platform | Kunci |
| `platform` | `youtube` / `tiktok` | Metadata: EDA, stratifikasi split, analisis per platform. **Bukan fitur** |
| `video_id` | ID video | Metadata: EDA konsentrasi dan error analysis. **Bukan fitur** |
| `kueri_sumber` | Query/source penemuan video | Metadata EDA saja. **Bukan fitur**, karena query jargon TikTok hampir identik dengan label |
| `is_reply` | Balasan atau bukan | Metadata EDA |
| `published_at` | Waktu terbit | Metadata EDA |
| `text_original` | Teks asli, tidak diubah | **Satu-satunya input fitur** |

Kolom yang tidak dibawa adalah username/handle, `parent_comment_id`, `channel_id`, `creator_hash`, `author_hash`, judul/deskripsi video, dan URL. Alasannya: kolom-kolom ini bisa menjadi jalan pintas atau menyangkut privasi, dan tidak dibutuhkan untuk menjawab RQ.

Label tim ditambahkan menjadi `data/processed/dataset_berlabel.csv` (kolom `label`: `judol`/`umum`, `pelabel`).

### 3.4 Definisi label (biner)

| Label | Definisi | Contoh pola |
|---|---|---|
| `judol` | Komentar yang **mempromosikan** judi online: menyebut atau mengarahkan ke situs/akun/agen judi, klaim menang/WD/maxwin yang mengarah ke tempat main, ajakan "cek bio/link", termasuk yang disamarkan | `LOyalbET88`, `T0GEL62`, `𝐃𝐄𝐍𝐘𝐔𝐓𝟒𝟕`, mention akun berhuruf bergaya disertai testimoni menang |
| `umum` | Semua komentar lain, termasuk komentar yang **membahas/mengkritik** judol tanpa promosi, spam bukan judi (pinjol, giveaway, sub4sub), pertanyaan keuangan (deposito bank), game non-judi ("jackpot" di Roblox), emoji saja | "deposit nya minimal dari 1jt ya", "judol merusak keluarga" |

Status tambahan saat pelabelan (bukan kelas model):
- `buang`: komentar yang kalimat utamanya bukan bahasa Indonesia, atau tidak bermakna (hanya tanda baca/karakter acak). Dikeluarkan dan dihitung di log cleaning.
- `ragu`: didiskusikan di titik sinkronisasi. Yang tetap ragu diperlakukan sebagai `buang` dan dicatat.

Panduan lengkap beserta kasus tepi ada di `contexts/07_panduan_tim.md` §3.

### 3.5 Protokol pelabelan (D-015, diubah D-023)

> **Pelaksanaan aktual (17 Des 2026, D-023, D-025).**
> - Anotatornya tiga anggota tim. Setiap orang melabeli manual minimal sekitar 1.500 komentar dari antreannya (tidak selalu berurutan).
> - Sisanya dilanjutkan dengan Gemini lewat *few-shot*, memakai label manual dan panduan pelabelan, lalu **semua label usulan Gemini diperiksa ulang dan dikoreksi** anotator yang sama. Tidak ada penanda per baris.
> - Overlap 150 dilabeli manual penuh oleh Fajar dan Fawwaz. Hafidz menjadi penengah netral.
> - Antrean selesai penuh, sehingga cutoff (butir 4) tidak terjadi, dan baris overlap ikut ke dataset model dengan label final.
> - Butir 1 dan 2 di bawah adalah rancangan awal. Nama teknik untuk laporan ada di D-023 dan D-025.

1. **Rancangan awal: manual penuh oleh manusia.** Label tidak boleh berasal dari kata kunci, aturan, model, maupun LLM. *(Diubah oleh D-023: sebagian label dibantu LLM.)*
2. **Antrean diacak** (`random_state=42`) dan dibagi tiga secara terstratifikasi per platform. Setiap pelabel mengerjakan antreannya **berurutan tanpa melompat**. Nilai indikator tidak ditampilkan agar pelabel tidak terpengaruh.
3. **Validasi label:**
   - 150 komentar overlap dilabeli **Fajar dan Fawwaz secara terpisah**, lalu dihitung Cohen's Kappa.
   - Sampel overlap diambil acak dengan komposisi separuh berindikator dan separuh tidak. Tujuannya agar kappa tidak didominasi kelas umum (±93% data). Ini satu-satunya pemakaian indikator di pelabelan, dan sifatnya hanya pemilihan sampel.
   - Ketidaksepakatan dibahas, panduan direvisi bila perlu, lalu hasilnya disimpan sebagai `label_overlap_final.csv`.
   - Kappa dilaporkan apa adanya beserta tafsirnya.
4. **Cutoff Minggu 13 Des 21:00.** Karena antrean diacak, komentar yang sudah dilabeli saat cutoff adalah **sampel acak** dari dataset bersih, sehingga rasio imbalance alaminya tetap terjaga. Komentar yang belum dilabeli dikeluarkan dan jumlahnya dicatat. Ini menjadi fallback otomatis jika pelabelan penuh tidak selesai.

   **Aturan baris overlap:**
   - Jika seluruh antrean selesai, 150 baris overlap ikut ke dataset model dengan label final.
   - Jika cutoff memotong antrean, baris overlap **dikeluarkan dari dataset model**, tetapi tetap dipakai untuk kappa. Alasannya, komposisi overlap diperkaya indikator (±50%) sehingga akan menggeser rasio imbalance sampel acak.
   - Kondisi mana yang terjadi dicatat di log cleaning.

---

## 4. Aturan teknis wajib

1. **Penggabungan.** Data YouTube dan TikTok digabung. `platform` dan kolom metadata lain (`video_id`, `kueri_sumber`) **tidak** dijadikan fitur. Fitur hanya berasal dari `text_original`.
2. **Duplikat dihapus sebelum split** (dan sebelum pelabelan agar tenaga pelabel tidak terbuang).
   - Normalisasi untuk perbandingan: huruf kecil + spasi dirapikan.
   - Dedup global lintas platform; urutan prioritas `yt` → `tt`, `keep='first'`.
   - Jumlah duplikat per kelompok (platform × label) dilaporkan di EDA sebagai temuan.
3. **Log cleaning.** Setiap langkah mencatat baris sebelum dan sesudah, per platform, ke `results/tables/log_cleaning.csv`. Urutannya:
   1. gabung
   2. buang teks kosong
   3. buang duplikat
   4. buang yang belum dilabeli saat cutoff
   5. buang `buang`/`ragu`
4. **Split.** 80:20, stratified berdasarkan kombinasi `label` + `platform`, `random_state=42`. Semua skenario memakai split yang sama (`data/processed/train.csv`, `test.csv`).
5. **Anti-leakage.** TF-IDF, SMOTE, dan apa pun yang belajar dari data di-fit hanya di data train/fold train, lewat `Pipeline` (untuk SMOTE: `imblearn.pipeline.Pipeline`).
6. **Test set dibuka sekali** di akhir, untuk semua skenario yang dibandingkan sekaligus. Test tidak boleh dipakai untuk tuning, memilih threshold, memilih skenario, atau error analysis yang menentukan skenario berikutnya.
7. **Error analysis per skenario.**
   - Ambil 20–30 FN dan FP (`random_state=42`), kelompokkan polanya, lalu bandingkan porsi pola itu di data yang salah tebak dengan porsinya di seluruh data pembanding.
   - **Antar-skenario:** pakai prediksi out-of-fold di train, yaitu `cross_val_predict` dengan fold yang sama.
   - **Setelah test dibuka:** ulangi pada test untuk laporan.
8. **Validitas label.** Kesepakatan antar-pelabel manusia diukur dengan Cohen's Kappa pada overlap (§3.5). Kappa ini tidak mengukur kualitas label bantuan LLM. Jika waktu cukup, indikator heuristik dibandingkan dengan label manual sebagai temuan (presisi/recall aturan kata kunci per platform). Perbandingan ini menjelaskan kenapa label tidak dibuat dari kata kunci.
9. **Pencatatan hasil.**
   - Semua skenario dicatat dalam satu tabel `results/tables/hasil_skenario.csv`, berisi rata-rata dan std CV per metrik serta metrik test.
   - Confusion matrix per skenario disimpan di `results/tables/cm_<id>.csv`.
   - Prediksi test disimpan di `results/tables/prediksi_test_<id>.csv`.
10. **Temuan tambahan.**
    - Metrik test per platform.
    - **Ukuran kebocoran templat:** porsi komentar judol di test yang templatnya juga ada di train, plus F1 judol pada subset templat baru. Templat dibentuk dari teks yang dinormalisasi NFKC + huruf kecil, dengan @mention dibuang, angka diganti 0, dan tanda baca dibuang. Dasarnya temuan 8,4% templat residual (§3.2, D-014).

---

## 5. Desain eksperimen

### 5.1 Alur berpikir
Tujuan → bentuk data → mau tahu apa → pertanyaan → perlakuan → pembanding → metrik. Skenario berikutnya ditentukan dari hasil skenario sebelumnya (gerbang §5.3), bukan ditetapkan semuanya di awal.

### 5.2 Pengaturan bersama (identik untuk semua skenario)

| Komponen | Nilai | Alasan |
|---|---|---|
| Input | `text_original` | Fitur hanya teks (aturan 1) |
| Representasi | `TfidfVectorizer(ngram_range=(1, 2))`; parameter lain default (huruf kecil, `min_df=1`) | Panduan dosen: TF-IDF kata uni+bigram sebagai titik awal untuk komentar pendek. `min_df=1` agar nama situs yang jarang muncul tidak terbuang. Normalisasi penyamaran baru diuji sebagai faktor di S5 |
| Hyperparameter | Default library, sama di semua skenario. `LogisticRegression(max_iter=1000, random_state=42)`, `LinearSVC(random_state=42)` | Satu faktor per perbandingan; tuning di luar cakupan (§2.4) |
| Label | `judol` = 1 (positif), `umum` = 0 | Metrik utama untuk kelas judol |
| CV | `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` di train, distratifikasi `label` + `platform` | Konsisten dengan split. Rasio judol antar-platform berbeda jauh (§3.2) |
| Syarat fold | Jika judol per fold validasi < 10, turunkan jumlah fold atau pakai `RepeatedStratifiedKFold`, lalu laporkan std-nya | Panduan dosen. Proxy audit: ±142 judol per fold validasi, sehingga syarat diperkirakan terpenuhi |
| Pembanding acuan | `DummyClassifier(strategy="most_frequent")` | Menunjukkan accuracy menyesatkan pada data timpang |

### 5.3 Kartu skenario

**S1: Baseline tanpa penanganan** *(wajib)*

| Isian | Keterangan |
|---|---|
| Pertanyaan | RQ1 |
| Perlakuan | TF-IDF kata (1–2) + Logistic Regression, tanpa penanganan imbalance |
| Pembanding | DummyClassifier `most_frequent` |
| Faktor diubah | – (baseline) |
| Alasan | Tujuan RQ1. Data: judol (indikator) ±6,73%, rasio ±1 : 13,9 |
| Hipotesis | Accuracy tinggi dan mendekati Dummy; recall judol jelas lebih rendah dari precision judol |
| Metrik penentu | F1 judol (CV), ditambah recall judol |
| Tafsir | **Recall rendah:** dampak imbalance terkonfirmasi, lanjut ke S2/S3. **Recall sudah tinggi:** jalankan gerbang setelah S1 dulu. Jika label dan duplikat bersih, jawaban RQ1 adalah "dampaknya kecil karena promosi judol sangat khas", dan RQ2 disesuaikan menjadi "berapa biaya precision dari penanganan yang tidak dibutuhkan" |

**S2: Pembobotan kelas** *(wajib)*

| Isian | Keterangan |
|---|---|
| Pertanyaan | RQ2 |
| Perlakuan | S1 + `class_weight='balanced'` |
| Pembanding | S1 |
| Faktor diubah | Pembobotan kelas |
| Alasan | Penanganan di level algoritma yang tidak menambah atau membuang data, sehingga dicoba pertama (panduan dosen) |
| Hipotesis | Recall judol naik, precision judol mungkin turun |
| Metrik penentu | F1 judol (CV), ditambah pasangan recall/precision |
| Tafsir | **F1 naik:** pembobotan efektif. **F1 sama:** kenaikan recall dibayar penuh dengan precision, dan besar trade-off itu adalah jawaban RQ2. **F1 turun:** pembobotan merugikan untuk data ini |

**S3: SMOTE di dalam fold train** *(wajib)*

| Isian | Keterangan |
|---|---|
| Pertanyaan | RQ2 |
| Perlakuan | `imblearn` Pipeline: TF-IDF → `SMOTE(k_neighbors=5, random_state=42)` → Logistic Regression |
| Pembanding | S1 (faktor resampling), lalu dibandingkan dengan S2 (algoritma vs data) |
| Faktor diubah | Resampling |
| Alasan | RQ2 menanyakan level data vs algoritma. Syarat SMOTE terpenuhi: proxy ±567 judol per fold-train, jauh di atas `k_neighbors=5`. Random undersampling **tidak dipilih** karena kelas umum hanya ±12 ribu; membuangnya berarti kehilangan ±11 ribu komentar asli |
| Hipotesis | Belum pasti. Titik sintetis hasil interpolasi pada TF-IDF yang jarang bisa tidak lebih baik dari S2. Itulah yang diuji |
| Metrik penentu | F1 judol (CV) |
| Tafsir | **Lebih baik dari S2:** resampling direkomendasikan untuk data ini. **Sama atau lebih buruk:** temuannya "SMOTE tidak memberi nilai tambah pada TF-IDF jarang", dan penanganan terbaik adalah S2 |

**S4: Algoritma pembanding** *(jika waktu cukup)*

| Isian | Keterangan |
|---|---|
| Pertanyaan | RQ3 |
| Perlakuan | LinearSVC + penanganan terbaik dari S2/S3 |
| Pembanding | Skenario terbaik S2/S3 |
| Faktor diubah | Algoritma |
| Alasan | Panduan dosen: umumnya kuat pada teks berdimensi tinggi dan jarang. PR-AUC dihitung dari `decision_function` |
| Hipotesis | Perbedaannya kecil |
| Metrik penentu | F1 judol (CV) |
| Tafsir | **Selisih masih dalam rentang std CV:** algoritma tidak berpengaruh berarti, dan LR dipertahankan karena bobot katanya bisa dibaca. **Selisih besar:** algoritma berpengaruh, dan sebabnya dibahas |

**S5: Normalisasi teks tersamar** *(bersyarat)*

| Isian | Keterangan |
|---|---|
| Pertanyaan | RQ tambahan |
| Perlakuan | Skenario terbaik + langkah preprocessing dalam Pipeline: `unicodedata.normalize('NFKC')` + menyatukan huruf yang dispasi (`m a x w i n` → `maxwin`) |
| Pembanding | Skenario terbaik |
| Faktor diubah | Preprocessing |
| Alasan | Data audit: 554 komentar bersinyal kuat (huruf/angka bergaya, homoglyph). Pada TF-IDF kata, `𝗠𝗔𝗫𝗪𝗜𝗡` dan `maxwin` menjadi token berbeda. **Syarat dijalankan:** pola ini terkonfirmasi di EDA berlabel atau di error analysis S1–S3 |
| Hipotesis | Recall judol naik pada subset komentar tersamar |
| Metrik penentu | Recall judol pada subset tersamar, ditambah F1 judol keseluruhan |
| Tafsir | **Naik:** normalisasi direkomendasikan. **Sama:** model sudah menangkap token bergaya sebagai sinyal judol karena penyamaran itu sendiri khas spam. Temuan ini tetap dilaporkan |

Arahan "minimal 2 skenario" terpenuhi dengan S1–S3. S4 dan S5 adalah nilai tambah.

### 5.4 Gerbang keputusan

- **Setelah S1:** pastikan gejalanya. Jika recall judol sudah tinggi tanpa penanganan, periksa label (kappa, konsistensi) dan duplikat/templat dulu, lalu sesuaikan RQ2 (§5.3 S1).
- **Setelah S2 dan S3:** pilih penanganan terbaik berdasarkan **F1 judol rata-rata CV**, bukan test. Jika selisihnya masih dalam rentang std, pilih yang lebih sederhana (S2).
- **Penyesuaian threshold:** bukan skenario tersendiri. Dilakukan hanya jika setelah penanganan terbaik recall dan precision judol sangat timpang. Threshold dipilih dari probabilitas out-of-fold di train (memaksimalkan F1 judol), lalu dicatat sebagai varian terpisah. Alasan dan angka selisihnya ditulis di notebook.
- **Setelah setiap skenario:** error analysis out-of-fold (aturan 7). Pola kesalahan yang dominan menjadi dasar skenario berikutnya, misalnya S5.
- **Sebelum test dibuka (Selasa 15 Des):** daftar skenario final dikunci bersama, lalu test dibuka sekali untuk semuanya.

### 5.5 Metrik

| Peran | Metrik | Alasan |
|---|---|---|
| **Utama** | **F1 kelas judol** (mean ± std CV untuk memilih; test untuk melapor) | Dalam moderasi, judol yang lolos (FN) merugikan penonton, dan komentar wajar yang ikut ditandai (FP) mengganggu pengguna, sehingga keduanya ditimbang |
| Pendukung | Recall judol, precision judol | Menjawab besarnya trade-off pada RQ2 |
| Pendukung | PR-AUC (average precision) | Pada data timpang (±6,73% judol), ROC-AUC terlalu dipengaruhi kelas umum yang besar |
| Pendukung | Macro-F1, confusion matrix | Gambaran kedua kelas |
| Acuan | Accuracy, berdampingan dengan Dummy `most_frequent` | Menunjukkan accuracy menyesatkan. Dummy pada proxy audit ±93% accuracy dengan F1 judol = 0 |
| Temuan tambahan | Metrik test per platform; metrik pada subset templat baru (aturan 10) | Arahan dosen (pembeda platform); risiko duplikat (§3.2) |

Model **tidak pernah** dipilih berdasarkan accuracy.

---

## 6. Struktur folder dan output

Struktur ini dibuat lewat `contexts/prompts/prompt_refactor_arsitektur.md` (D-022).

```
EAS/
├── README.md, AGENTS.md, CLAUDE.md, GEMINI.md, requirements.txt
├── streamlit_app.py    # visualisasi EDA + hasil akhir; hanya membaca results/
├── data/
│   ├── raw/            # hasil scraping asli yt_* dan tt_* (tidak pernah diubah)
│   ├── arsip_scraping/ # state scraping (checkpoint, kandidat video), bukan dataset
│   ├── labeled/        # antrean pelabelan + file label isian tim (manual + dibantu LLM)
│   └── processed/      # dataset_bersih, dataset_berlabel, train, test
├── notebooks/
│   ├── 00_scraping.ipynb            # arsip proses scraping (tidak dijalankan ulang)
│   ├── 01_data_understanding.ipynb  # business understanding singkat + EDA per platform (2×2)
│   ├── 02_data_preparation.ipynb    # gabung, cleaning, dedup, antrean, cek label, split
│   ├── 03_modeling.ipynb            # skenario S1–S5 (CV), test sekali, simpan prediksi
│   └── 04_evaluation.ipynb          # tabel perbandingan, confusion matrix, error analysis, temuan
├── src/utils.py        # hanya fungsi yang dipakai ≥ 2 notebook (indikator heuristik judol)
├── scraping/           # arsip kode scraping youtube/ + tiktok/ (tidak dijalankan ulang)
├── results/
│   ├── tables/         # log cleaning, kappa, hasil skenario, CM, prediksi (CSV)
│   └── figures/        # grafik laporan
├── contexts/           # memori proyek lintas model AI: spesifikasi ini, keputusan, log, panduan tim, prompts/
└── docs/               # Panduan FP resmi + luaran/ (berkas yang dikumpulkan)
```

Rincian isi setiap direktori ada di `contexts/03_arsitektur.md`. File aturan agent di root: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` (D-024).

Ada tiga penyimpangan dari struktur target prompt refactor, masing-masing dengan alasan:
- `data/labeled/`: file label adalah **isian tim** (manual + dibantu LLM, D-023), bukan turunan kode, sehingga harus terpisah dari `processed/` yang bisa dibuat ulang (D-017).
- `scraping/`: Panduan FP meminta proses pengumpulan data bisa ditelusuri ke kode. Kodenya sekitar 2.800 baris di 20 file dan butuh Playwright/API key, sehingga tidak cocok dimasukkan ke notebook 00 (D-021).
- `data/arsip_scraping/`: memisahkan file state resume dari dataset, supaya `data/raw/` hanya berisi data (D-022).

### 6.1 Alur data antar-notebook

| Langkah | Membaca | Menulis |
|---|---|---|
| 00 | `data/raw/` (hanya baca) | `results/tables/ringkasan_data_mentah.csv`, `asal_data_mentah.csv` |
| 02 bagian A | `data/raw/` | `data/processed/dataset_bersih.csv`, `data/labeled/antrean_*.csv`, `results/tables/log_cleaning.csv`, `ringkasan_antrean.csv` |
| Pelabelan tim (manual + dibantu LLM) | `data/labeled/antrean_*.csv` | `data/labeled/label_*.csv` |
| 02 bagian B | `dataset_bersih.csv`, `data/labeled/label_*.csv` | `data/processed/dataset_berlabel.csv`, `train.csv`, `test.csv`, `results/tables/kappa.csv` |
| 01 | `data/raw/`, `data/processed/dataset_berlabel.csv` | `results/figures/01_*.png`, `results/tables/eda_*.csv` |
| 03 | `data/processed/train.csv`, `test.csv` | `results/tables/hasil_skenario.csv`, `cm_<id>.csv`, `oof_<id>.csv`, `prediksi_test_<id>.csv` |
| 04 | `results/tables/`, `data/processed/train.csv`, `test.csv` (pengukuran templat) | `results/figures/04_*.png`, `results/tables/error_analysis_<id>.csv`, `metrik_per_platform.csv`, `kebocoran_templat.csv` |

| `streamlit_app.py` | `results/tables/`, `results/figures/` | Tidak menulis apa pun (hanya tampilan; folder `data/` tidak di-commit) |

Notebook 01 bagian berlabel baru bisa diisi setelah 02 bagian B. Urutan "Restart & Run All" setelah label tersedia: 02 → 01 → 03 → 04.

### 6.2 Konvensi penamaan
- Nama file `snake_case` berbahasa Indonesia.
- ID skenario huruf kecil di nama file (`s1`…`s5`).
- Grafik diberi awalan nomor notebook (`01_distribusi_2x2.png`).
- File label `label_<nama>.csv` (`hafidz`, `fajar`, `fawwaz`), overlap `label_overlap_<nama>.csv` dan `label_overlap_final.csv`.

---

## 7. Batasan dan keterbatasan

- Bahasa Indonesia (termasuk campuran slang/Inggris). Komentar berbahasa asing ditandai `buang`.
- Hanya teks komentar: tanpa gambar, profil, atau link tujuan.
- Data dibekukan pada scraping 2 Des 2026.
- Video dipilih terarah: YouTube lewat topik umum, TikTok lewat jargon judol. Akibatnya prevalensi kelas bukan prevalensi dunia nyata, dan perbedaan antar-platform sebagian adalah artefak sampling.
- Endpoint komentar TikTok hanya memberi sebagian komentar (misalnya 127 dari 6.800 yang tercatat pada satu video). Urutan komentar TikTok mengikuti relevansi bawaan.
- Pengumpulan TikTok bukan lewat API resmi (ada risiko ketentuan layanan, lihat §3.1).
- Kode scraping YouTube direkonstruksi dari log sesi pengembangan setelah terhapus dari repo (D-021). Versinya adalah versi terakhir sebelum dihapus, dan kecocokannya dengan data sudah diuji: skema kolom dan seluruh kueri cocok. Namun perubahan kecil di tengah sesi scraping tidak bisa dipastikan.
- 276 baris TikTok dari scraper rekan memiliki keterbatasan berikut:
  - `parent_comment_id`, `comment_count`, `play_count`, dan waktu terbit video kosong;
  - `author_hash`-nya memakai salt rekan, sehingga tidak bisa dicocokkan dengan pengomentar dari scraper proyek;
  - `creator_hash` dibuat dari handle, bukan ID numerik.
  Tidak ada satu pun kolom ini yang dipakai sebagai fitur (D-019).
- Label dibuat 3 anggota dalam waktu terbatas. Kualitasnya dilaporkan lewat kappa.
- Hanya model linear klasik tanpa tuning (§2.4).

---

## 8. Risiko dan mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Pelabelan tidak selesai | Data latih berkurang | Antrean acak + cutoff (§3.5): yang terlabeli tetap sampel acak |
| Kappa rendah | Label diragukan | Bahas ketidaksepakatan, perjelas panduan, laporkan jujur |
| Label dari kata kunci | Skor tinggi semu | Pelabelan manual; indikator hanya untuk memilih sampel overlap |
| Duplikat/templat menembus split | Recall semu | Dedup sebelum split; ukur kebocoran templat (aturan 10) |
| Kolom jalan pintas | Model tidak membaca teks | Fitur hanya `text_original` |
| Judol per fold terlalu sedikit | CV tidak stabil, SMOTE gagal | Cek di gerbang; turunkan fold/RepeatedStratifiedKFold |
| Test terpakai untuk memilih | Hasil bias | Error analysis antar-skenario memakai out-of-fold; daftar skenario dikunci sebelum test dibuka |
| Angka laporan tidak sinkron | Nilai konsistensi turun | Semua angka (notebook, laporan, Streamlit) dibaca dari `results/`; audit konsistensi Rabu 16 Des |
| Link Streamlit tidak bisa dibuka penilai | Nilai Streamlit + kelengkapan | Deploy ke Streamlit Community Cloud paling lambat Rabu 16 Des; uji dari browser/perangkat lain; aplikasi hanya membutuhkan `results/` |
| File luaran tidak bisa dijalankan setelah diganti nama | Nilai kelengkapan | Path input ditulis di sel awal notebook; READ-ME memetakan nama file luaran ke path di kode |
| Lingkungan tidak sama antar-anggota | Notebook tidak jalan | Semua dependensi terpin di `requirements.txt`; notebook diverifikasi dengan `jupyter nbconvert --execute` |

---

## 9. Kerangka laporan

- **BAB I:** latar belakang (§1.1), rumusan masalah (§2.2), tujuan, batasan (§7), alasan task klasifikasi (§1.2).
- **BAB II:** alur CRISP-DM, sumber dan etika data, protokol pelabelan, aturan teknis (§4), desain eksperimen dan alasan setiap skenario (§5).
- **BAB III:** hasil per tahap, yaitu profil data dan EDA per platform (2×2), log cleaning, kappa, tabel hasil skenario, confusion matrix, error analysis.
- **BAB IV:** temuan per skenario dengan `contexts/09_template_temuan.md`. BAB IV menafsirkan makna, bukan mengulang BAB III.
- **BAB V:** jawaban per RQ, rekomendasi penanganan imbalance, keterbatasan, saran penelitian lanjutan.

---

## 10. Luaran, penamaan, dan penilaian (Panduan FP resmi)

Sumber: `docs/Panduan Final Project Data Mining [UPDATED].pdf`. Format nama: `FP-DM-[KELAS]-[NO. KELOMPOK]-[JENIS LUARAN]`.

> **Kelas C, kelompok 01** (sumber: `..\FP_DM\src\modus\config.py`, proyek tim yang sama; cocok dengan nama file modul kuliah `Modul*-DM-C-*.pdf`). Awalan semua luaran: **`FP-DM-C-01-`**.

### 10.1 Luaran wajib

| Luaran | Nama file | Syarat panduan | Padanan di proyek |
|---|---|---|---|
| Laporan | `…-REPORT.pdf` | BAB I–V, format PDF | Kerangka §9 |
| Dataset mentah | `…-DATASET-<n>.csv` | Dataset **sebelum** Data Preparation; csv/xml/json; sesuai kode load | File per platform apa adanya (§10.3, D-020) |
| Kode program | `…-KODEPROGRAM-<n>.ipynb` | Proses lengkap, bisa dijalankan, sesuai laporan. Jika lebih dari satu file, beri nomor + **READ-ME** berisi isi setiap file | Notebook 00–04 + `streamlit_app.py` + `src/utils.py` + arsip `scraping/`. READ-ME memetakan nama luaran ke path di kode |
| Link Streamlit | `…-LINKSTREAMLIT.pdf` | Visualisasi EDA **dan** hasil akhir modeling, sesuai laporan | `streamlit_app.py` (D-018), di-deploy, link dites dari browser lain |

### 10.2 Kepatuhan terhadap ketentuan panduan

| Ketentuan panduan | Cara dipenuhi |
|---|---|
| Task: klasifikasi/clustering/asosiasi | Klasifikasi biner (§1.2) |
| Sumber dataset diperbolehkan dan dicantumkan | Hasil scraping YouTube Data API v3 dan halaman web TikTok, 2 Des 2026 (§3.1). Dicantumkan di BAB II |
| Bukan data dummy/sintetis/sudah diolah | Komentar asli, data mentah tidak diubah. SMOTE hanya perlakuan di dalam Pipeline (S3) dan tidak pernah menghasilkan file dataset |
| Tanpa kesalahan metodologis seperti leakage | Aturan teknis §4 (dedup → split → fit di Pipeline; test dibuka sekali) |
| Preprocessing, algoritma, dan metrik disertai alasan | Kartu skenario §5.3, pengaturan bersama §5.2, tabel metrik §5.5 |
| Nilai tinggi bukan satu-satunya dasar; hasil dikaitkan dengan kasus | Fokus RQ pada dampak imbalance dan trade-off; `09_template_temuan.md` |
| BAB IV menjelaskan makna dan implikasi, bukan mengulang BAB III | §9; templat temuan bagian "Tafsir" |
| Semua proses di laporan bisa ditelusuri ke kode | Satu notebook per tahap CRISP-DM. **Termasuk pengumpulan data:** kode scraping ada di `scraping/` dan diringkas di `00_scraping` (arsip, tidak dijalankan ulang). Kode YouTube direkonstruksi dari log sesi (D-021) |
| Laporan, dataset, kode, dan visualisasi konsisten | Semua angka dibaca dari `results/` oleh notebook, laporan, dan Streamlit; audit P18 |
| Kompleksitas lebih tinggi jika relevan dan benar | Kappa antar-pelabel, analisis per platform, pengukuran kebocoran templat, error analysis out-of-fold. Ditambah hanya jika menjawab masalah konkret (§2.4) |
| Telat = nilai −10 | Target terkumpul Kamis 17 Des, dengan QA di pagi hari |

### 10.3 Bentuk dataset mentah (D-020)

Dikumpulkan **per platform, apa adanya**: salinan byte-identik dari file di `data/raw/` yang dimuat notebook, hanya namanya diganti mengikuti format luaran.

| Nama luaran | Isi | File di proyek (setelah refactor) |
|---|---|---|
| `FP-DM-C-01-DATASET-1.csv` | Komentar YouTube mentah (11.094 baris) | `data/raw/yt_comments_raw.csv` |
| `FP-DM-C-01-DATASET-2.csv` | Komentar TikTok mentah (3.503 baris, termasuk data rekan, D-019) | `data/raw/tt_comments_raw.csv` |
| `FP-DM-C-01-DATASET-3.csv` | Daftar video YouTube (untuk `kueri_sumber`) | `data/raw/yt_videos.csv` |
| `FP-DM-C-01-DATASET-4.csv` | Daftar video TikTok (untuk `kueri_sumber`) | `data/raw/tt_videos.csv` |
| `FP-DM-C-01-DATASET-<5…>.csv` | File label isian tim (manual + dibantu LLM) | `data/labeled/label_*.csv` |

- READ-ME memetakan setiap nama luaran ke path yang dimuat kode.
- Rincian file label ditetapkan saat P18, karena bergantung pada hasil pelabelan.

### 10.4 Matriks penilaian

| Komponen | Bobot | Bagian proyek |
|---|---|---|
| Perumusan kasus, rumusan masalah, tujuan, kesesuaian task | 10 | §1–2; notebook 01 bagian awal |
| Dataset dan Data Understanding | 15 | §3; notebook 01 |
| Data Preparation | 15 | §4 aturan 1–4; notebook 02 |
| Modeling / Proses Data Mining | 15 | §5; notebook 03 |
| Evaluation / Validation | 10 | §5.5, §4 aturan 6–10; notebook 04 |
| Pembahasan dan interpretasi hasil | 10 | BAB IV dari `09_template_temuan.md` |
| Visualisasi EDA dan hasil akhir dengan Streamlit | 10 | `streamlit_app.py` (D-018) |
| Kesimpulan dan saran | 5 | BAB V |
| Kualitas laporan | 5 | P18 |
| Kelengkapan dataset, file Python, dan link Streamlit | 5 | §10.1 |

---

## 11. Riwayat studi kasus (ringkas)

1. **Job seeking:** ide awal (lowongan kerja palsu vs asli), tidak dilanjutkan.
2. **Judol YouTube (25 Nov–3 Des):** data `yt` terkumpul. Kepadatan spam dinilai rendah, lalu objek dialihkan ke TikTok (D-008), dengan data YouTube diarsipkan.
3. **Judol TikTok (3 Des):** data `tt` terkumpul. Masalah utamanya data timpang dan scraping tidak resmi.
4. **Modus penipuan (folder terpisah `..\FP_DM`):** 7 kelas, YouTube. Tidak dilanjutkan.
5. **Kembali ke judol (11 Des, arahan dosen):** biner, YouTube + TikTok digabung, imbalance menjadi objek penelitian (D-012).

---

## 12. Sumber latar belakang (cek ulang sebelum dikutip)

1. Siaran Pers Kemkomdigi, 29 Juni 2026: https://infopublik.id/kategori/siaran-pers/976515/siaran-pers-kemkomdigi-bongkar-modus-baru-judi-online-jaringan-internasional-serbu-kolom-komentar-media-sosial
2. JawaPos, Komdigi panggil Meta: https://www.jawapos.com/teknologi/2606300300/komdigi-bakal-panggil-meta-soal-komentar-spam-judi-online-di-instagram-dan-facebook
3. Okezone, 30 Juni 2026: https://news.okezone.com/read/2026/06/30/337/3227432/komentar-spam-judi-online-naik-128-persen-komdigi-kini-gunakan-sistem-bot-otomatis
4. Katadata, 3 Juli 2026: https://katadata.co.id/digital/teknologi/6a4686b60716d/spam-judol-banjiri-komentar-medsos-ahli-it-soroti-bisnis-bot-yang-terorganisasi
5. Antara, 3 September 2026: https://www.antaranews.com/berita/5724472/bareskrim-ungkap-jaringan-judi-daring-lewat-spam-komentar-media-sosial
6. Detik, spam komentar judol di akun resmi: https://inet.detik.com/law-and-policy/d-8554624/spam-komentar-judol-makin-marak-di-medsos-pakar-desak-platform-bertindak
