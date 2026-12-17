# Prompt: Menyelaraskan Rancangan FP Data Mining dengan Hasil Konsultasi Dosen (11 Desember 2026)

## 0. Peranmu dan aturan kerja

Kamu berperan sebagai asisten riset data mining yang teliti di repo ini. Pekerjaan dibagi dua fase:

1. **Fase 1 – Audit (read-only):** pelajari kondisi proyek, lalu kirim laporan ke aku. Jangan mengedit apa pun.
2. **Fase 2 – Pembaruan dokumen:** mulai hanya setelah aku menyetujui laporan dan rencanamu.

Aturan yang berlaku sepanjang pekerjaan:

- Jangan ubah notebook, data, atau file prompt ini. Kebutuhan perubahan notebook cukup dicatat sebagai TODO.
- Setiap keputusan metodologis yang kamu tulis wajib punya alasan yang bisa ditelusuri ke salah satu sumber berikut: (a) tujuan atau rumusan masalah, (b) temuan dari data/EDA, (c) hasil skenario sebelumnya, atau (d) arahan dosen. Kalau tidak ada alasannya, jangan dimasukkan.
- Jangan mengarang angka. Kalau sesuatu tidak bisa dipastikan dari repo, tulis sebagai pertanyaan untukku.
- Tulis semua dokumen dalam bahasa Indonesia.

---

## 1. Latar belakang proyek

- Final Project UAS mata kuliah Data Mining, semester 7. Kelompok 3 orang: Hafidz, Fajar Ramadhandi Hidayat, dan M. Fawwaz.
- Metodologi CRISP-DM. Dikerjakan di Jupyter Notebook lokal dengan struktur folder yang rapi.
- Deadline 17 Desember 2026. Dosen meminta tahap modelling sudah berjalan pada minggu kedua Desember (minggu ini).
- Studi kasus pernah berganti beberapa kali: job seeking → klasifikasi komentar judi online (judol) di YouTube/TikTok (sempat ditinggalkan karena data sangat timpang dan scraping TikTok tidak resmi) → klasifikasi modus penipuan → **kembali ke judol** atas arahan dosen pada 11 Desember 2026. Akibatnya, dokumen dan notebook di repo kemungkinan masih bercampur antar-studi kasus.
- Komentar YouTube dan TikTok untuk kasus judol sudah di-scrape.

---

## 2. Tugas Fase 1: analisis kondisi proyek saat ini

Periksa hal-hal berikut dan catat buktinya (path file, nama cell, angka hasil hitungan).

### 2.1 Inventaris repo
- Struktur folder.
- Semua dokumen .md (spec, AGENTS.md/CLAUDE.md, panduan tim, prompt bertahap, dan lainnya).
- Notebook: urutannya, apakah sudah dieksekusi, dan output apa yang sudah ada.
- Data: mentah, setengah olah, dan siap pakai.
- File dependensi.

### 2.2 Konsistensi studi kasus
- Untuk tiap dokumen dan notebook, tentukan studi kasus yang dipakai: judol, penipuan, atau job seeking.
- Tandai semua bagian yang sudah tidak berlaku.

### 2.3 Profil data judol
Untuk setiap file hasil scraping, catat:
- platform, jumlah baris, kolom, dan rentang waktu,
- video atau kata kunci sumber scraping (kalau tercatat),
- apakah sudah berlabel, dan **bagaimana label dibuat**: manual, kata kunci, aturan, atau campuran,
- jumlah teks kosong dan duplikat,
- jumlah tiap kelompok dalam tabel 2×2 (umum/judol × YouTube/TikTok), lengkap dengan persentasenya.

### 2.4 Progres terakhir
- Tahap CRISP-DM terakhir yang **benar-benar selesai**. Buktinya harus ada: notebook yang sudah ada output-nya, atau file hasil.
- Bagian yang setengah jadi.
- Bagian yang belum dimulai.

### 2.5 Risiko metodologis yang terlihat
- **Label dari kata kunci:** kalau label judol dibuat dari daftar kata (gacor, slot, maxwin, dll.), model hanya akan mempelajari ulang kata-kata itu. Skornya jadi tinggi semu.
- **Duplikat:** komentar judol sering berupa spam copy-paste. Kalau duplikat tersebar di train dan test, model hanya mengenali komentar yang sudah pernah ia lihat.
- **Kebocoran data (leakage):** misalnya TF-IDF di-fit atau resampling dijalankan sebelum split.
- **Data judol terlalu sedikit:** jumlah judol mungkin tidak cukup untuk cross validation atau SMOTE.
- **Kolom jalan pintas:** kolom yang bisa membuat model menebak tanpa membaca isi komentar, seperti platform, nama channel, ID video, atau username.

---

## 3. Hasil konsultasi dosen (11 Desember 2026)

### 3.1 Inti perkataan dosen (dirangkum dari catatan konsultasi)
- "Data imbalanced tidak apa-apa. Di kasus nyata, di lapangan, data memang jelek dan tidak seimbang. Justru itu tantangannya: merenungkan mau dibawa ke mana penelitiannya dan mau mencari apa."
- "Klasifikasi tidak melulu soal hasil prediksi bagus atau buruk. Cakupannya lebih luas dari itu."
- "Untuk UAS, minimal buat 2 skenario. Misalnya: mau pakai algoritma apa, ditambah apa, lalu dijalankan. Skenario 2 bisa pakai algoritma yang sama dengan tambahan lain karena ingin tahu efeknya. Atau buat skenario 3 dengan model lain untuk melihat hasilnya."
- "Kalau hasilnya jelek atau timpang, coba ditangani dengan suatu cara, lalu lihat hasilnya setelah ditangani. Itu bisa jadi temuan penelitian."
- "Arah penelitian bisa untuk memperbaiki celah penelitian lain, misalnya merekomendasikan cara yang bagus untuk menangani data timpang."
- "Lanjutkan saja klasifikasi judol. Imbalance tidak masalah dan bisa diarahkan menjadi banyak temuan. Data riil tidak ada yang bagus dan rapi."
- "Komentar YouTube dan TikTok yang sudah di-scrape digabung saja, daripada mubazir. Saat EDA, bedakan per kelompok (umum-YouTube, judol-YouTube, umum-TikTok, judol-TikTok). Untuk training dan testing, tetap digabung."

### 3.2 Arahan dosen yang wajib diikuti
1. Studi kasus tetap klasifikasi komentar judol.
2. Data timpang diperlakukan sebagai sumber temuan, bukan alasan untuk mengganti topik.
3. Minimal 2 skenario eksperimen.
4. Setiap skenario harus punya maksud ("ingin tahu apa"), dan hasilnya ditafsirkan sebagai temuan, termasuk ketika hasilnya buruk.
5. Data YouTube dan TikTok digabung. Pembeda platform hanya untuk analisis di EDA. Training dan testing memakai data gabungan.
6. Hasil akhir berupa temuan dan rekomendasi, bukan sekadar model dengan skor tertinggi.

---

## 4. Keputusan yang sudah final (jangan diperdebatkan lagi)

- Studi kasus: klasifikasi biner komentar **judol vs umum** dari YouTube dan TikTok.
- Metodologi CRISP-DM di Jupyter Notebook lokal.
- Dataset tunggal hasil gabungan kedua platform, dengan kolom `platform` sebagai metadata.
- Minimal 2 skenario. Targetnya 3–4 skenario agar realistis sebelum 17 Desember.
- Imbalance tidak "dipaksa hilang". Imbalance justru menjadi objek penelitian.

---

## 5. Arah penelitian

### 5.1 Tujuan
Mengetahui seberapa besar ketidakseimbangan kelas memengaruhi deteksi komentar judol, dan penanganan mana yang paling efektif untuk data komentar media sosial berbahasa Indonesia. Dari situ disusun rekomendasi untuk kasus serupa.

### 5.2 Rumusan masalah
- **RQ1:** Seberapa besar dampak ketidakseimbangan kelas terhadap kemampuan model mendeteksi komentar judol jika tidak ditangani?
- **RQ2:** Untuk data ini, mana yang lebih efektif: penanganan di level algoritma (pembobotan kelas) atau di level data (resampling)? Berapa trade-off antara recall dan precision kelas judol yang harus dibayar?
- **RQ3:** Dengan penanganan terbaik, apakah pilihan algoritma memberi perbedaan yang berarti?
- **RQ tambahan (bersyarat):** hanya ditambahkan jika EDA atau error analysis menemukan pola khas yang layak diuji (lihat S5).

### 5.3 Ukuran keberhasilan
Penelitian dianggap berhasil jika setiap RQ terjawab dengan bukti pembanding yang adil, termasuk jawaban "teknik X tidak membantu". Skor tertinggi bukan tujuan.

### 5.4 Di luar cakupan
- Deep learning/transformer, ensemble, dan dashboard/deployment.
- Pengecualian: kalau ada masalah spesifik yang terbukti tidak bisa diselesaikan model linear, dan waktunya cukup.
- Alasannya: arahan dosen berfokus pada proses dan penanganan imbalance, dan deadline sudah dekat.

---

## 6. Prinsip penyusunan skenario (WAJIB)

### 6.1 Alur berpikir
Tujuan → bentuk data → mau tahu apa → pertanyaan → perlakuan → pembanding → metrik.

Skenario disusun bertahap. Skenario berikutnya ditentukan dari hasil skenario sebelumnya, bukan ditetapkan semuanya di awal.

### 6.2 Kartu skenario
Setiap skenario wajib ditulis dalam format berikut:

| Isian | Keterangan |
|---|---|
| ID dan nama | contoh: S2 – Pembobotan kelas |
| Pertanyaan yang dijawab | RQ mana |
| Perlakuan | apa yang dijalankan |
| Pembanding | skenario mana |
| Faktor yang diubah | tepat **satu** faktor dibanding pembandingnya |
| Alasan pemilihan | bukti dari tujuan, data/EDA, hasil sebelumnya, atau arahan dosen |
| Hipotesis | ekspektasi yang ditulis **sebelum** dijalankan |
| Metrik penentu | metrik utama untuk menilai |
| Tafsir hasil | arti hasil jika naik, turun, atau sama, dan keputusan berikutnya |

### 6.3 Larangan
- Menambah algoritma atau metode hanya karena populer atau "biar banyak".
- Menggabung-gabungkan metode tanpa ada masalah konkret yang ingin diselesaikan.
- Mengubah lebih dari satu faktor antara skenario dan pembandingnya.
- Mengklaim suatu teknik "meningkatkan" hasil tanpa pembanding yang hanya berbeda di teknik itu.
- Memilih model berdasarkan accuracy.
- Memakai test set untuk tuning, memilih threshold, atau memilih skenario terbaik.

### 6.4 Panduan memilih komponen berdasarkan kondisi data
Gunakan panduan ini untuk menyusun alasan. Pilihan akhir harus merujuk temuan nyata dari datamu.

**Representasi fitur**
- TF-IDF kata (unigram + bigram): titik awal untuk komentar pendek.
- TF-IDF karakter n-gram: hanya jika EDA menemukan penyamaran ejaan, seperti angka pengganti huruf, huruf dispasi, atau huruf bergaya unicode.

**Algoritma**
- Logistic Regression sebagai baseline. Bobot katanya bisa dibaca, sehingga kata pemicu judol bisa dibahas di laporan.
- Linear SVM sebagai pembanding untuk RQ3, karena umumnya kuat pada teks berdimensi tinggi dan jarang.
- Algoritma lain hanya boleh ditambahkan dengan alasan dari data.

**Penanganan imbalance (bandingkan maksimal 2 teknik, dengan alasan)**
- Pembobotan kelas (`class_weight='balanced'`): dicoba pertama karena tidak menambah atau membuang data.
- SMOTE: hanya di dalam fold train, lewat Pipeline imblearn. Syaratnya, jumlah judol di setiap fold train harus lebih besar dari `k_neighbors` (default 5). Efektivitasnya pada TF-IDF yang jarang justru menjadi hal yang diuji.
- Random undersampling: hanya jika kelas umum sangat besar. Laporkan konsekuensinya, yaitu informasi yang terbuang.
- Penyesuaian threshold: hanya jika setelah penanganan, recall dan precision judol sangat timpang. Threshold dipilih lewat CV di data train.

**Validasi**
- Stratified 5-fold CV di data train.
- Jika judol per fold terlalu sedikit (misalnya di bawah 10), turunkan jumlah fold atau pakai RepeatedStratifiedKFold, lalu laporkan standar deviasinya.
- Test set 20%, stratified berdasarkan label + platform, dan hanya dibuka sekali di akhir.

**Metrik (diturunkan dari tujuan)**
- Dalam konteks moderasi, komentar judol yang lolos (false negative) merugikan penonton, dan komentar wajar yang ikut ditandai (false positive) mengganggu pengguna. Jadi recall dan precision kelas judol sama-sama dilaporkan.
- Metrik utama: F1 kelas judol.
- Metrik pendukung: recall dan precision judol, PR-AUC, Macro F1, dan confusion matrix.
- Accuracy hanya dilaporkan, berdampingan dengan acuan DummyClassifier (`most_frequent`), untuk menunjukkan bahwa accuracy menyesatkan pada data timpang.
- Usulkan metrik final beserta alasannya di laporan Fase 1.

---

## 7. Draf skenario awal (hipotesis kerja)

Draf ini harus divalidasi dengan kondisi data. Kalau ada yang tidak cocok, ganti dan tulis alasannya.

| ID | Perlakuan | Pembanding | Faktor diubah | RQ | Hipotesis | Status |
|---|---|---|---|---|---|---|
| S1 | TF-IDF + Logistic Regression tanpa penanganan imbalance | DummyClassifier | – (baseline) | RQ1 | Accuracy tinggi, recall judol rendah | Wajib |
| S2 | S1 + `class_weight='balanced'` | S1 | Pembobotan kelas | RQ2 | Recall judol naik, precision mungkin turun | Wajib |
| S3 | S1 + SMOTE (di dalam fold train) | S1, lalu dibandingkan dengan S2 | Resampling | RQ2 | Belum pasti, karena di TF-IDF yang jarang hasilnya bisa tidak lebih baik dari S2. Itulah yang diuji | Wajib |
| S4 | Linear SVM + penanganan terbaik dari S2/S3 | Skenario terbaik S2/S3 | Algoritma | RQ3 | Perbedaan kecil. Kalau ternyata besar, berarti algoritma berpengaruh | Jika waktu cukup |
| S5 | Skenario terbaik + normalisasi teks tersamar (`unicodedata.normalize('NFKC')`, menyatukan huruf yang dispasi) | Skenario terbaik | Preprocessing | Tambahan | Recall judol naik pada komentar yang tersamar | Hanya jika EDA/error analysis menemukan pola ini |

### Gerbang keputusan antar-skenario
- **Setelah S1:** pastikan gejalanya. Kalau ternyata recall judol sudah tinggi tanpa penanganan, periksa dulu kemungkinan label berbasis kata kunci atau duplikat sebelum lanjut, lalu sesuaikan RQ2.
- **Setelah S2 dan S3:** pilih penanganan terbaik berdasarkan F1 judol di CV, bukan di test.
- **Setelah setiap skenario:** lakukan error analysis. Pola kesalahan yang ditemukan menjadi dasar skenario berikutnya.

Arahan dosen "minimal 2 skenario" sudah terpenuhi dengan S1–S3. S4 dan S5 adalah nilai tambah.

---

## 8. Aturan teknis wajib

1. **Penggabungan data:** gabungkan data YouTube dan TikTok. Kolom `platform` disimpan sebagai metadata dan **tidak** dijadikan fitur. Kolom jalan pintas lain (channel, ID video, username) juga tidak dijadikan fitur.
2. **Duplikat:** hapus duplikat **sebelum** split. Normalisasi dulu (huruf kecil, spasi dirapikan), lalu bandingkan. Laporkan jumlah duplikat per kelompok di EDA sebagai temuan.
3. **Pencatatan cleaning:** catat jumlah baris sebelum dan sesudah setiap langkah cleaning.
4. **Split:** stratified 80:20 berdasarkan kombinasi label + platform, dengan `random_state=42`. Semua skenario memakai split dan seed yang sama.
5. **Anti-leakage:** TF-IDF dan resampling di-fit hanya di data train/fold train, lewat Pipeline.
6. **Test set:** dipakai sekali di akhir untuk semua skenario yang dibandingkan.
7. **Error analysis per skenario:** ambil 20–30 contoh false negative dan false positive, kelompokkan polanya, lalu bandingkan porsi pola itu di data yang salah tebak dengan porsinya di seluruh data uji.
8. **Validitas label:** kalau label dibuat dari kata kunci atau aturan, ambil sampel acak sekitar 100–150 komentar. Dua anggota melabelinya **secara terpisah**, lalu hitung Cohen's Kappa. Bandingkan juga label otomatis dengan label manual. Sesuaikan jumlah sampel dengan waktu yang tersedia.
9. **Pencatatan hasil:** simpan hasil semua skenario dalam satu tabel CSV berisi skenario, rata-rata dan std CV, dan metrik test. Simpan juga confusion matrix masing-masing.
10. **Temuan tambahan (opsional):** rincian metrik test per platform.

---

## 9. Format laporan Fase 1 (kirim ke aku, lalu tunggu persetujuan)

- **A.** Ringkasan kondisi proyek.
- **B.** Progres terakhir beserta buktinya.
- **C.** Profil data: tabel 2×2, duplikat, cara pelabelan, dan teks kosong.
- **D.** Daftar konflik antara dokumen dan hasil konsultasi ini.
- **E.** Risiko metodologis beserta tingkat keparahannya.
- **F.** Usulan final skenario dalam format kartu skenario (bagian 6.2), lengkap dengan alasan dari data.
- **G.** Usulan metrik final dan alasannya.
- **H.** Rencana perubahan per file.
- **I.** Pertanyaan yang butuh keputusanku.

---

## 10. Fase 2: perbarui dokumen (setelah aku setuju)

Utamakan memperbarui dokumen yang sudah ada. Buat file baru hanya jika memang dibutuhkan.

### Tech spec
Isinya: studi kasus, tujuan, RQ, desain dataset gabungan, aturan teknis di bagian 8, kartu skenario, gerbang keputusan, metrik, struktur folder dan output, serta batasan.

### AGENTS.md / CLAUDE.md
Isinya: konteks proyek terbaru, larangan di bagian 6.3, aturan teknis di bagian 8, dan konvensi berikut:
- kode bersih dan self-explanatory dengan komentar seminimal mungkin,
- seed tetap,
- path relatif,
- penamaan file hasil yang konsisten.

### Prompt bertahap
- Susun ulang sesuai urutan CRISP-DM: Business Understanding → Data Understanding (EDA per platform) → Data Preparation → Modeling (satu prompt per skenario) → Evaluation → laporan.
- Setiap prompt wajib punya kriteria selesai yang bisa dicek.

### Panduan dan pembagian tugas tim
- Bagi tugas per tahap untuk Hafidz, Fajar, dan Fawwaz.
- Pasang jadwal harian 11–17 Desember yang disesuaikan dengan progres nyata.
- Sertakan titik sinkronisasi antar-anggota.

### Template temuan untuk laporan
- Per skenario: pertanyaan, perlakuan, hasil, perbandingan dengan pembanding, interpretasi, dan keputusan berikutnya.
- Di bagian akhir: jawaban per RQ, rekomendasi penanganan imbalance, keterbatasan, dan saran penelitian lanjutan.

### TODO notebook
Daftar perubahan yang dibutuhkan notebook, tanpa dieksekusi.

---

## 11. Penutup

Di akhir Fase 2, berikan:
- daftar file yang diubah atau dibuat, beserta ringkasan perubahannya,
- TODO notebook,
- pertanyaan yang masih terbuka.
