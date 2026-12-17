# AGENTS.md: Aturan Agent Proyek FP Data Mining

Proyek: **Klasifikasi Komentar Judi Online (Judol) pada YouTube dan TikTok Berbahasa Indonesia: Studi Ketidakseimbangan Kelas**. Ini Final Project (UAS) mata kuliah Data Mining, kelas C, kelompok 01.

File ini berisi **aturan** yang berlaku di setiap sesi. **Fakta** proyek (status, data, angka, keputusan, jadwal, catatan dosen) ada di folder `contexts/`. Kalau ada aturan yang perlu diubah, ubah file ini atas permintaan pengguna. Kalau ada fakta yang berubah, ubah `contexts/`.

Kamu bekerja di bawah arahan **orchestrator**, yaitu pengguna (Hafidz). Instruksi eksplisit orchestrator di prompt boleh mengubah aturan di sini, tetapi perubahan itu harus dicatat (bagian 8). Jika instruksinya bertentangan dengan Aturan Emas, tanyakan dulu dan jelaskan konsekuensinya. Jangan langsung menolak, dan jangan diam-diam menurut.

Prioritas saat aturan bertabrakan: **instruksi eksplisit orchestrator > Aturan Emas > Bertanya > Aturan Teknis Eksperimen > Gaya > Kecepatan**.

---

## 1. Wajib di Awal Setiap Sesi

1. Baca file ini sampai habis.
2. Baca `contexts/00_INDEX.md`: status proyek, posisi di urutan prompt, dan pekerjaan yang tertunda.
3. Baca **entri teratas** `contexts/05_log_sesi.md`, yaitu sesi terakhir.
4. Baca file context lain sesuai tugas:

   | Tugas | Wajib dibaca |
   |---|---|
   | Apa pun yang menyentuh data, notebook, atau metode | `contexts/02_spesifikasi.md` (sumber kebenaran teknis) |
   | Keputusan metodologis atau mengubah rancangan | `contexts/04_keputusan.md` |
   | Menambah, memindah, atau menamai file | `contexts/03_arsitektur.md` |
   | Skenario, laporan, Streamlit | `contexts/06_catatan_dosen.md` dan `docs/Panduan Final Project Data Mining [UPDATED].pdf` |
   | Mengerjakan langkah P berikutnya | `contexts/prompts/prompts_crispdm.md` bagian P itu |
   | Pelabelan atau pembagian kerja | `contexts/07_panduan_tim.md` |
   | Mengisi temuan skenario | `contexts/09_template_temuan.md` |

5. Hemat token:
   - Jangan membaca ulang hal yang sudah tercatat di `contexts/`.
   - Jangan menampilkan CSV besar utuh. Ringkas dengan pandas (`shape`, `value_counts`, `head`).
   - Notebook dibaca per sel lewat `nbformat`, bukan sebagai JSON mentah.

---

## 2. Ringkasan Proyek

Ini hanya pegangan cepat. Detailnya ada di `contexts/01_proyek.md` dan `contexts/02_spesifikasi.md`.

- **Task:** klasifikasi teks biner, `judol` vs `umum`.
- **Data:**
  - Komentar YouTube (YouTube Data API v3) dan TikTok (Playwright mode tamu) hasil scraping 2 Desember 2026.
  - Kedua platform digabung menjadi satu dataset; `platform` hanya metadata.
  - Data sudah dibekukan.
- **Arah penelitian (arahan dosen):** ketidakseimbangan kelas adalah **objek penelitian**, bukan masalah yang harus dihilangkan. Hasil akhirnya berupa temuan dan rekomendasi, bukan sekadar skor tertinggi. RQ1–RQ3 ada di spesifikasi §2.
- **Metode:**
  - CRISP-DM di Jupyter Notebook lokal.
  - Representasi TF-IDF kata (1–2 gram).
  - Model: Logistic Regression (baseline) dan LinearSVC (pembanding RQ3).
  - Penanganan imbalance: `class_weight='balanced'` dan SMOTE.
  - Skenario S1–S5 mengikuti kartu skenario di spesifikasi §5.3.
- **Metrik:**
  - Utama: F1 kelas judol.
  - Pendukung: recall dan precision judol, PR-AUC, macro-F1, dan confusion matrix.
  - Accuracy hanya acuan, berdampingan dengan DummyClassifier.
- **Di luar cakupan:** deep learning/IndoBERT, ensemble, tuning hyperparameter, model tersimpan, dan demo prediksi live.
- **Streamlit wajib** dalam versi minimal: hanya menampilkan EDA dan hasil akhir dari `results/`.
- **Luaran dan penilaian:** mengikuti Panduan FP di `docs/` (ringkasannya di spesifikasi §10).

---

## 3. Peta Direktori

| Lokasi | Isi | Perlakuan |
|---|---|---|
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | Aturan agent (umum, tambahan Claude Code, tambahan Antigravity) | Jangan diubah kecuali diminta |
| `README.md` | Penjelasan proyek untuk manusia: struktur, cara menjalankan | Sinkronkan jika struktur atau urutan menjalankan berubah |
| `requirements.txt` | Versi library yang dipin | Tambah library hanya jika perlu, lalu laporkan |
| `.env` / `.env.example` | Rahasia scraping (`AUTHOR_HASH_SALT`, `YOUTUBE_API_KEY`) / templatnya | `.env` **jangan dibaca, dicetak, atau di-commit** |
| `.venv/` | Lingkungan Python proyek | Jalankan Python dan Jupyter dari sini |
| `data/raw/` | Hasil scraping asli `yt_*` dan `tt_*` | **Immutable.** Hanya dibaca |
| `data/arsip_scraping/` | State scraping (checkpoint, kandidat video), bukan dataset | Hanya dibaca |
| `data/labeled/` | Antrean pelabelan (`antrean_*.csv`), isian label tim (`label_*.csv`), dan file diskusi (`ketidaksepakatan_overlap.csv`, `ragu_untuk_dibahas.csv`) | `label_*.csv` dan file diskusi yang sudah diisi tim **tidak boleh ditimpa atau diubah kode**; notebook hanya membuat file diskusi jika belum ada |
| `data/processed/` | `dataset_bersih`, `dataset_berlabel`, `train`, `test` | Dibuat ulang oleh notebook 02 |
| `notebooks/` | Alur utama CRISP-DM, `00`–`04` | Lihat bagian 6 |
| `src/utils.py` | Fungsi yang dipakai ≥ 2 notebook (sekarang: indikator heuristik `detect_signals`) | Fungsi biasa, tanpa class |
| `scraping/` | Arsip kode scraping YouTube + TikTok yang menghasilkan `data/raw/` | Jangan dijalankan, diubah logikanya, atau ditambah modul tanpa persetujuan |
| `results/tables/` | Semua angka hasil (CSV) | Satu-satunya sumber angka untuk laporan dan Streamlit |
| `results/figures/` | Grafik untuk laporan | Diberi awalan nomor notebook |
| `streamlit_app.py` | Aplikasi visualisasi (belum dibuat, langkah P17) | Hanya membaca `results/` |
| `contexts/` | Memori proyek lintas model AI | Dibaca di awal sesi, diperbarui di akhir tugas (bagian 8) |
| `contexts/prompts/` | Prompt bertahap P0–P18 dan arsip prompt khusus | Dibaca saat mengerjakan langkah P |
| `docs/` | Panduan FP resmi (PDF) | Hanya dibaca |
| `docs/luaran/` | Berkas yang akan dikumpulkan (`FP-DM-C-01-*`) | Diisi pada tahap laporan |

Jika menemukan file atau folder yang belum tercantum di sini, catat di `contexts/03_arsitektur.md` dan bagian "Struktur tambahan" di `contexts/00_INDEX.md`.

---

## 4. Aturan Emas (tidak boleh dilanggar)

1. **Tanpa data leakage.**
   - Urutannya: hapus duplikat dulu, lalu split, baru fit apa pun.
   - Semua yang belajar dari data (TF-IDF, SMOTE) wajib berada di dalam `Pipeline`. Untuk SMOTE, gunakan `imblearn.pipeline.Pipeline`.
   - Test set disentuh **sekali**, di akhir, untuk semua skenario sekaligus.
2. **Tanpa data sintetis di dataset.**
   - Dilarang membuat, menggandakan, atau mengisi teks komentar buatan.
   - SMOTE hanya boleh berjalan di dalam fold train lewat Pipeline, sebagai perlakuan yang diuji (S3).
3. **Label berasal dari tiga anotator manusia, dan agent tidak membuat atau mengubah label.**
   - Anotatornya tiga anggota tim (Hafidz, Fajar, Fawwaz). LLM bukan anotator keempat; LLM hanya alat bantu setiap anotator (D-023).
   - Proses pelabelan (17 Desember 2026):
     1. Setiap anotator melabeli manual minimal sekitar 1.500 komentar dari antreannya.
     2. Sisa antrean dilanjutkan dengan Gemini (web, model "Neon", effort high) lewat *few-shot*. Gemini diberi file label manual anotator itu dan panduan pelabelan, lalu diminta melabeli baris yang kosong.
     3. **Semua label usulan Gemini diperiksa ulang dan dikoreksi** oleh anotator yang sama.
   - Tidak ada penanda per baris mana yang dilabeli langsung dan mana yang awalnya diusulkan Gemini. Komentar overlap (150) dilabeli manual penuh.
   - Agent **tidak boleh** melabeli komentar, mengubah label, atau mengisi label dari kata kunci, aturan, maupun model.
   - Teknik pelabelan ditulis apa adanya di notebook, laporan, dan Streamlit: "pelabelan manual oleh tiga anotator, dilanjutkan dengan bantuan LLM yang hasilnya diperiksa ulang anotator". Jangan menulis bahwa label dibuat tanpa bantuan LLM, dan jangan menyebut LLM sebagai pelabel mandiri.
   - Kappa hanya mengukur kesepakatan dua anotator pada overlap yang dilabeli manual penuh. Jangan menyebutnya ukuran kualitas bagian yang dibantu LLM.
   - Indikator heuristik `detect_signals` (`src/utils.py`) hanya boleh dipakai untuk memilih sampel overlap dan untuk analisis pembanding.
4. **Reproducible.**
   - `SEED = 42`.
   - Path relatif via `pathlib`.
   - Versi library dipin di `requirements.txt`.
5. **Rahasia dan privasi.**
   - Salt hash (`AUTHOR_HASH_SALT`) hanya ada di `.env`; jangan dibaca, dicetak, atau di-commit.
   - Jangan menyimpan atau menampilkan username, nickname, handle, atau foto.
   - Dataset gabungan tidak membawa kolom identitas (spesifikasi §3.3).
6. **Data mentah dan label immutable.**
   - File hasil scraping tidak pernah diedit, ditimpa, atau di-scrape ulang.
   - File `data/labeled/label_*.csv` dan file diskusi yang diisi tim (`ketidaksepakatan_overlap.csv`, `ragu_untuk_dibahas.csv`) tidak boleh ditimpa atau diubah kode. Kode yang mengekspor file untuk diisi manusia wajib memakai pola "tulis hanya jika belum ada".
7. **Jangan mengarang angka.**
   - Semua angka di laporan, notebook markdown, dan Streamlit harus berasal dari file di `results/`. Jika angkanya tidak ada, tulis `TIDAK DITEMUKAN`.
   - Angka indikator heuristik selalu ditandai "indikator, bukan label".
8. **Tanpa aksi destruktif tanpa persetujuan eksplisit orchestrator.** Termasuk menghapus data, `git push --force`, menimpa hasil, dan reset history.

---

## 5. Aturan Teknis Eksperimen

1. **Penggabungan.**
   - Data YouTube dan TikTok digabung.
   - `platform`, `video_id`, `kueri_sumber`, channel, dan username **bukan fitur**. Fitur hanya diambil dari `text_original`.
2. **Duplikat dihapus sebelum split.**
   - Teks dibandingkan setelah dinormalisasi (huruf kecil, spasi dirapikan).
   - Dedup global dengan prioritas YouTube lalu TikTok (`keep='first'`).
   - Jumlah duplikat per kelompok dilaporkan di EDA.
3. **Log cleaning.** Jumlah baris sebelum dan sesudah setiap langkah dicatat di `results/tables/log_cleaning.csv`.
4. **Split.**
   - Stratified 80:20 berdasarkan `label` + `platform`, `random_state=42`.
   - Semua skenario memakai split dan seed yang sama.
5. **CV.**
   - `StratifiedKFold(5, shuffle=True, random_state=42)` di train, distratifikasi `label` + `platform`. Fold dibuat sekali lalu dipakai ulang.
   - Jika judol per fold validasi kurang dari 10, turunkan jumlah fold atau pakai `RepeatedStratifiedKFold`, lalu laporkan std-nya.
6. **Satu fungsi evaluasi untuk semua skenario.** Split, fold, seed, dan metrik harus identik.
7. **Error analysis per skenario.**
   - Ambil 20–30 FN dan FP, kelompokkan polanya, lalu bandingkan porsinya dengan porsi di seluruh data pembanding.
   - Perbandingan antar-skenario memakai **prediksi out-of-fold di train**. Error analysis pada test hanya setelah test dibuka.
8. **Validitas label.** Cohen's Kappa dihitung dari 150 komentar overlap yang dilabeli Fajar dan Fawwaz secara terpisah. Hasil diskusi disimpan sebagai `label_overlap_final.csv`.
9. **Pencatatan hasil.**
   - Semua skenario dicatat di satu `results/tables/hasil_skenario.csv`: mean dan std CV per metrik, ditambah metrik test.
   - Confusion matrix di `cm_<id>.csv`, prediksi test di `prediksi_test_<id>.csv`, prediksi out-of-fold di `oof_<id>.csv`.
10. **Temuan tambahan.** Metrik test per platform dan ukuran kebocoran templat (spesifikasi §4 aturan 10).

### 5.1 Larangan metodologis

- Menambah algoritma atau metode hanya karena populer atau "biar banyak".
- Menggabung-gabungkan metode tanpa masalah konkret yang ingin diselesaikan.
- Mengubah lebih dari **satu faktor** antara skenario dan pembandingnya.
- Mengklaim suatu teknik "meningkatkan" hasil tanpa pembanding yang hanya berbeda di teknik itu.
- Memilih model berdasarkan accuracy.
- Memakai test set untuk tuning, memilih threshold, memilih skenario, atau error analysis yang menentukan skenario berikutnya.
- Menulis keputusan metodologis tanpa alasan yang bisa ditelusuri ke salah satu sumber berikut:
  - (a) tujuan/RQ;
  - (b) temuan data/EDA;
  - (c) hasil skenario sebelumnya;
  - (d) arahan dosen.

---

## 6. Prinsip Struktur

- **Notebook adalah alur utama.**
  - Satu notebook per tahap CRISP-DM: `00_scraping`, `01_data_understanding`, `02_data_preparation`, `03_modeling`, `04_evaluation`.
  - Urutan sel mengikuti urutan bab laporan.
- **Notebook saling terhubung lewat file CSV**, bukan objek Python. Tidak ada pickle/joblib di antara notebook. Alur baca-tulis per notebook ada di `contexts/03_arsitektur.md`.
- **File `.py` hanya untuk fungsi yang dipakai ≥ 2 notebook.** Isinya fungsi biasa, tanpa class, tanpa sistem konfigurasi, dan tanpa CLI.
- **Variabel yang bisa diatur** (seed, path, rasio split, daftar skenario) ditulis di sel awal notebook.
- **Kedalaman folder maksimal 2 tingkat.** Setiap file harus bisa dijelaskan dalam satu kalimat.
- **Satu notebook dipegang satu anggota.** Pemiliknya ada di `contexts/07_panduan_tim.md`. Kalau agent mengerjakan notebook milik anggota lain atas perintah orchestrator, catat di log.
- **Dilarang menambah abstraksi** (class hierarchy, factory, registry, framework logging, CLI) tanpa alasan konkret.
- `scraping/` dikecualikan dari prinsip di atas karena isinya arsip yang dipindahkan apa adanya.

---

## 7. Konvensi Kode dan Tulisan

### 7.1 Kode

- **Bersih dan self-explanatory.**
  - Nama variabel dan fungsi deskriptif, berbahasa Indonesia jika konteksnya data proyek.
  - Satu sel kode punya satu tujuan. Fungsi pendek, hindari nesting dalam.
- **Komentar kode singkat dan informatif** (diubah atas permintaan orchestrator, 2026-12-17).
  - Penjelasan "apa dan kenapa" setiap langkah ditulis sebagai komentar kode berbahasa Indonesia, satu baris pendek di atas baris yang dijelaskan.
  - Bukan kalimat panjang atau paragraf, dan tidak setiap baris diberi komentar.
  - Dilarang: komentar dekoratif, kode yang dikomentari, `print` debug yang tertinggal, dan emoji di kode.
- **Seed dan path.**
  - `SEED = 42` di sel awal, dipakai di semua `random_state`, sampling, dan split.
  - Root proyek dideteksi dengan `ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()`.
  - Tidak boleh ada path absolut.
- **Membaca CSV.**
  - Gunakan `dtype=str, keep_default_na=False` untuk file teks, supaya `comment_id` TikTok (19 digit) dan teks seperti "NA" tidak rusak.
- **Penamaan file hasil.**
  - `snake_case` berbahasa Indonesia; ID skenario huruf kecil (`s1`…`s5`).
  - Grafik diberi awalan nomor notebook (`01_distribusi_2x2.png`).
  - Pola tabel: `hasil_skenario.csv`, `cm_<id>.csv`, `prediksi_test_<id>.csv`, `oof_<id>.csv`, `error_analysis_<id>.csv`.
- **Grafik.**
  - Satu sumbu y; warna platform tetap (YouTube `#257de0`, TikTok `#f47230`).
  - Label langsung di grafik; gaya ditulis di sel setup notebook 01.
- **Dependensi.** Tambah library hanya jika perlu, sebutkan alasannya di laporan penyelesaian, dan pin versinya di `requirements.txt`.

### 7.2 Pola notebook

- **Sel pertama markdown:** tujuan, input, output, tahap CRISP-DM, dan penanggung jawab.
- **Sel kedua:** import dan variabel global.
- **Markdown seminimal mungkin** (diubah atas permintaan orchestrator, 2026-12-17). Sel pertama dibuat ringkas.
- **Setiap langkah:** heading pendek → kode berkomentar → temuan 1-2 baris berangka nyata di titik penting.
- **Penjelasan panjang** (alasan metode, tafsir, batasan) masuk laporan, bukan notebook.
- **Mengisi teks temuan:** angka diambil dari CSV di `results/` lewat skrip, bukan diketik ulang dari ingatan.
- **Syarat lolos:** notebook harus lolos **Restart & Run All**. Bagian yang belum dikerjakan cukup diisi heading, kartu skenario, dan `TODO`, tanpa hasil palsu.

### 7.3 Gaya tulisan notebook, README, dan Streamlit

- Bahasa Indonesia yang natural dan ringkas. Hindari kesan tulisan AI (lihat bagian 14.1).
- **Jangan merujuk dokumen internal:** isi `contexts/`, nomor keputusan `D-xxx`, prompt `Pxx`, nomor bagian spesifikasi, maupun nama file `.md`. Isinya ditulis langsung.
- **Tulisan tidak boleh memperlihatkan cara kerja berbasis agent atau contexts.** Istilah berikut dilarang muncul di notebook, README, Streamlit, dan laporan:
  - "contexts", "prompt", "agent", "AI" (sebagai pelaku pengerjaan), "orchestrator", "spesifikasi", "blueprint", dan "log sesi";
  - "audit awal" (pemeriksaan data cukup ditulis sebagai EDA);
  - "gerbang" (pakai "memilih skenario lanjutan"), "kartu skenario" (cukup tabel skenario), "artefak" (pakai "pengaruh cara pengambilan data"), dan "scratchpad".
  - Pengecualian: "LLM" dan "Gemini" **wajib** muncul saat menjelaskan proses pelabelan, sesuai Aturan Emas 3.
- Kalimat ditulis sebagai penjelasan peneliti tentang data dan metodenya, bukan sebagai instruksi kerja ("kerjakan berurutan", "jangan melompat") atau catatan untuk tim.
- Setelah status berubah (misalnya pelabelan selesai), teks notebook yang masih berupa rencana atau syarat diperbarui menjadi kejadian sebenarnya.
- Angka hanya diambil dari `results/`.

---

## 8. Protokol Contexts (Memori Lintas Model)

Folder `contexts/` adalah **satu-satunya memori proyek**. Model atau agent lain yang melanjutkan pekerjaan hanya mengandalkan isi folder ini dan file aturan di root. Memori bawaan tool (auto memory Claude, Knowledge Items Antigravity, dan sejenisnya) **tidak dipakai** untuk proyek ini.

| File | Isi |
|---|---|
| `00_INDEX.md` | Status proyek, posisi di urutan prompt P0–P18, daftar file context, struktur tambahan |
| `01_proyek.md` | Fakta proyek: mata kuliah, tim, kelas, tenggat, data, proses pelabelan, status per tahap |
| `02_spesifikasi.md` | Spesifikasi teknis dan **sumber kebenaran**: RQ, data, aturan, desain skenario, struktur, luaran |
| `03_arsitektur.md` | Penjelasan setiap direktori dan file, alur data antar-notebook, konvensi, lingkungan, cara menjalankan |
| `04_keputusan.md` | Keputusan D-xxx beserta alasan (bahan BAB II dan IV) |
| `05_log_sesi.md` | Log setiap sesi kerja, **terbaru di atas** |
| `06_catatan_dosen.md` | Arahan dosen apa adanya, dengan tanggal dan sumber |
| `07_panduan_tim.md` | Peran, jadwal, panduan pelabelan, aturan kolaborasi (untuk manusia) |
| `08_todo.md` | Status notebook, kode, lingkungan, dan luaran |
| `09_template_temuan.md` | Templat temuan per skenario dan rangkuman akhir |
| `prompts/prompts_crispdm.md` | Prompt bertahap P0–P18 beserta kriteria selesai |
| `prompts/prompt_konsultasi_dosen.md`, `prompts/prompt_refactor_arsitektur.md` | Arsip prompt khusus yang sudah dijalankan |

Aturan:

1. **Di akhir setiap tugas**, tambahkan entri di **atas** `05_log_sesi.md` (di bawah judul). Entri lama tidak dihapus.
   ```
   ### YYYY-MM-DD | <judul tugas> | <nama model/agent>
   - Selesai: <apa>
   - File: <daftar singkat>
   - Status verifikasi: <lolos / sebagian / belum>
   - Berikutnya: <usulan>
   ```
2. **Jika status berubah,** perbarui `00_INDEX.md` (status dan posisi prompt) dan `08_todo.md`.
3. **Setiap keputusan teknis atau metodologis** dicatat di `04_keputusan.md` sebagai `### D-<nomor berikutnya>`, berisi Konteks, Opsi, Keputusan, dan Alasan (sumber a–d). Keputusan yang digantikan tidak dihapus; tandai di status bagian atas file.
4. **Informasi baru dari pengguna langsung dicatat tanpa perlu diminta:**
   - arahan dosen → `06_catatan_dosen.md`;
   - fakta (tenggat, proses pelabelan, perubahan anggota/scope) → `01_proyek.md`;
   - keputusan → `04_keputusan.md`.
5. **Tulis fakta beserta sumbernya:** "dari pengguna, YYYY-MM-DD", path file di `results/`, atau halaman Panduan. Jangan mencatat dugaan sebagai fakta.
6. **Jika informasi lama berubah,** perbarui barisnya lalu tulis "(diperbarui YYYY-MM-DD, sebelumnya ...)". Jangan menghapus riwayat.
7. **Jangan membuat file context baru** di luar daftar di atas tanpa alasan jelas. Jika perlu, catat file itu di `00_INDEX.md` dan tabel ini lewat orchestrator.
8. **Isi context ringkas dan padat.** Angka hasil boleh dicatat di log sebagai jejak, tetapi sumber resminya tetap `results/`.
9. **Izin mengubah file:** `contexts/` boleh diperbarui tanpa bertanya. `AGENTS.md`, `CLAUDE.md`, dan `GEMINI.md` hanya diubah atas permintaan.

---

## 9. Alur Kerja Setiap Tugas

1. **Pahami.** Jalankan bagian 1 dan baca file yang relevan.
2. **Klarifikasi.** Jika ada pemicu bertanya (bagian 10), berhenti dan tanya.
3. **Rencana singkat** 3–6 baris: apa yang diubah dan kenapa.
4. **Implementasi kecil:** satu perubahan logis per langkah.
5. **Verifikasi nyata.**
   - Jalankan notebook atau kode: `.venv/Scripts/jupyter.exe nbconvert --to notebook --execute --inplace notebooks/<nama>.ipynb`.
   - Periksa outputnya, dan lihat grafiknya.
   - Jangan mengklaim berhasil tanpa menjalankan.
6. **Perbarui dokumen.**
   - `contexts/` sesuai bagian 8.
   - `README.md` jika struktur atau urutan menjalankan berubah.
7. **Laporan penyelesaian** sesuai bagian 11, ditutup usulan commit message.

---

## 10. Kapan Wajib Bertanya

Berhenti dan tanya orchestrator jika:
- spesifikasi ambigu, atau ada lebih dari satu pilihan metode, metrik, atau ambang yang masuk akal dan tidak diatur spesifikasi;
- perubahan menyentuh skema data, definisi label, logika split, atau daftar skenario;
- perlu library baru, struktur folder baru, atau menghapus, mengganti nama, maupun menimpa file di luar `contexts/`;
- ada indikasi masalah metodologis (leakage, label tidak konsisten, judol per fold terlalu sedikit);
- hasil tidak sesuai harapan dan penyebabnya tidak jelas;
- permintaan bertentangan dengan Aturan Emas atau file ini;
- format, nama, atau lokasi luaran belum ditentukan.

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

## 11. Format Laporan Penyelesaian

```
## Ringkasan
<1-3 kalimat: apa yang selesai dan dampaknya>

## Perubahan
- `path/file`: <apa yang berubah, 1 baris>

## Keputusan Teknis
- <keputusan> | alasan: <kenapa, sumber a/b/c/d> (dicatat di 04_keputusan.md: ya/tidak)

## Verifikasi
- Dijalankan: <perintah/notebook> → <hasil singkat>
- Belum diverifikasi: <jika ada, kenapa>

## Evaluasi Mandiri
- [ ] Tanpa leakage (dedup → split → fit di Pipeline; test belum/hanya sekali dibuka)
- [ ] Satu faktor per perbandingan skenario; pemilihan berdasarkan F1 judol CV
- [ ] Reproducible (seed 42, path relatif, requirements ter-update)
- [ ] Sesuai struktur (notebook sebagai alur utama, komunikasi lewat CSV, tanpa abstraksi tambahan)
- [ ] Konsisten (angka berasal dari results/, README dan contexts ter-update)
- Perlu dicek ulang: <bagian berisiko dan apa yang harus dipastikan>

## Asumsi dan Pertanyaan Terbuka
- <asumsi, atau pertanyaan dengan format bagian 10>

## Langkah Berikutnya (usulan)
- <1-3 langkah>

## Commit Message
`<type>(<scope>): <deskripsi>`
```

Item Evaluasi Mandiri harus diisi jujur. Item yang tidak tercentang dijelaskan di baris "Perlu dicek ulang".

---

## 12. Checklist per Fase

| Fase | Pastikan |
|---|---|
| Data Understanding | EDA dibedakan per kelompok 2×2 (umum/judol × YouTube/TikTok); duplikat per kelompok dilaporkan; artefak sampling antar-platform ditulis; angka indikator ditandai "bukan label" |
| Pelabelan | Kappa overlap 150 dihitung; `buang`/`ragu` tercatat; teknik pelabelan (tiga anotator, manual lalu dibantu LLM dengan pemeriksaan ulang) ditulis jujur |
| Data Preparation | Urutan: gabung → buang kosong → dedup → (pelabelan) → buang `buang`/`ragu` → split; log cleaning lengkap; tidak ada fit di tahap ini |
| Modeling | Kartu skenario ditulis sebelum dijalankan; satu faktor per perbandingan; fungsi evaluasi yang sama; hasil CV di `hasil_skenario.csv`; error analysis out-of-fold |
| Evaluation | Daftar skenario dikunci sebelum test dibuka; test dibuka sekali; confusion matrix, error analysis test, metrik per platform, dan kebocoran templat dilaporkan |
| Streamlit | Menampilkan EDA dan hasil akhir; hanya membaca `results/` (tanpa `data/`, tanpa model); angkanya sama dengan laporan; link dites dari browser lain |
| Laporan | Setiap langkah di laporan punya padanan di notebook; angka dari `results/`; temuan memakai `09_template_temuan.md`; nama file `FP-DM-C-01-[JENIS]`; luaran lengkap sesuai spesifikasi §10.1 (termasuk READ-ME); lolos checklist bagian 14.5 |

---

## 13. Git dan Commit Message

- **Pengguna mengerjakan semua operasi git sendiri** (add, commit, push, branch). Agent hanya **mengusulkan** commit message dan tidak menjalankan perintah git yang menulis, kecuali diminta eksplisit.
- Perintah git yang hanya membaca (`status`, `log`, `diff`) boleh dijalankan.
- Format pesan:
  - Satu baris **Conventional Commits**: `<type>(<scope>): <deskripsi>`.
  - Type: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`, `data`.
  - Scope: `nb00`…`nb04`, `labeling`, `contexts`, `docs`, `streamlit`, `report`, `agents`.
  - Bahasa Inggris, bentuk imperatif, huruf kecil, maksimal 72 karakter, tanpa titik.
- Satu commit untuk satu perubahan logis. Jika pengguna meminta satu pesan gabungan, beri satu pesan yang mencakup semuanya.

---

## 14. Laporan Akhir dan Luaran

Panduan FP selalu menang jika bertentangan dengan bagian ini. Panduan mengatur:
- struktur BAB I–V;
- format PDF;
- penamaan `FP-DM-[KELAS]-[NO]-[JENIS]`;
- daftar luaran;
- matriks penilaian.

Hal lain di luar itu memakai default di bawah. Laporan disusun dalam **DOCX lalu diekspor ke PDF**. Jika skill docx tersedia, muat skill itu sebelum membuat atau mengubah file `.docx`.

### 14.1 Bahasa

1. Bahasa Indonesia akademik sesuai EYD dan KBBI.
2. Lugas, jelas, dan tidak bertele-tele, tetapi berdasar data atau teori.
3. Dilarang terlalu teknis tanpa perlu, bahasa sastra, dan bahasa yang berbunga-bunga.
4. Dilarang memakai em-dash (—) atau en-dash (–) sebagai pemisah kalimat. Rentang angka boleh memakai tanda hubung biasa.
5. Titik koma hanya dipakai jika benar-benar dibutuhkan.
6. Istilah asing ditulis miring kecuali sudah diserap (misalnya *recall*, *precision*, *oversampling*, *pipeline*).
   - Pilih satu bentuk yang paling wajar.
   - Padanan dalam tanda kurung cukup saat istilah pertama kali muncul.
7. Hindari kesan tulisan AI:
   1. Tanpa frasa klise seperti "Di era digital saat ini", "Penting untuk dicatat bahwa", "Tidak dapat dipungkiri", dan "Secara keseluruhan dapat disimpulkan".
   2. Tidak membuka atau menutup paragraf dengan kalimat generik tanpa informasi.
   3. Tidak mengulang poin yang sama dengan kata berbeda.
   4. Argumen ditulis sebagai paragraf mengalir.
      - Daftar hanya untuk butir yang setara.
      - Jangan memaksakan pola definisi bertitik dua (`Istilah: penjelasan`).
   5. Cetak tebal cukup untuk judul, heading, dan header tabel.
   6. Tidak ada simbol markup mentah (misalnya `*`) yang tertinggal.
   7. Jangan menulis nama file, ekstensi, path, nama kolom kode, atau kode internal (`D-xxx`, `Pxx`, `contexts/...`) di teks laporan. Pakai nama yang wajar, misalnya "dataset gabungan" atau "skenario 2 (pembobotan kelas)".
   8. Analisis harus spesifik: sebut angka dari `results/`, nama skenario, dan contoh pola komentar, bukan pernyataan umum.
8. Bab IV menjelaskan makna dan implikasi hasil, bukan mengulang Bab III (Panduan F).

### 14.2 Format dokumen (default)

| Aspek | Default |
|---|---|
| Font | Times New Roman di seluruh dokumen |
| Ukuran | Isi 12 pt; judul BAB 14 pt tebal; sub-bab 12 pt tebal |
| Spasi | 1,5 untuk isi; 1,0–1,15 untuk sel tabel |
| Margin | Kiri 4 cm; atas, kanan, bawah 3 cm |
| Warna | Teks hitam |
| Perataan | Isi rata kiri-kanan dengan indentasi baris pertama 1,0 cm |
| Heading | BAB I, BAB II (14 pt, tengah), lalu 1.1 (12 pt, kiri) dan 1.1.1 (12 pt) |

Ketentuan tambahan:

1. **Sampul:** judul, logo, daftar anggota (nama dan NPM), program studi/institusi, dan tahun `2026`.
2. **Heading:**
   - Pakai heading style bawaan Word supaya daftar isi otomatis berfungsi, dengan `keep_with_next`.
   - Heading bab memakai `page_break_before`, bukan paragraf kosong berisi *page break*.
3. **Indentasi:** paragraf isi memakai indentasi baris pertama 1,0 cm. Sel tabel dan caption tidak diindentasi.
4. **Daftar:** pakai list bernomor yang rapi, bukan bullet bulat hitam, dan tanpa pembuka butir yang ditebalkan.
5. **Tanpa** border atau garis di bawah heading.
6. **Footer:** cukup nomor halaman sederhana, tidak tampil di sampul.
7. **Daftar otomatis:** daftar isi, daftar tabel, dan daftar gambar, masing-masing di halaman terpisah.

### 14.3 Tabel, gambar, dan persamaan

1. Caption tabel di atas tabel, caption gambar di bawah gambar.
   - Pakai field caption Word (`SEQ`) bernomor otomatis.
   - Teks caption tidak ditebalkan.
2. Pasang `keep_with_next` pada caption tabel dan baris header tabel. Header tidak boleh tertinggal sendirian di bawah halaman.
3. Setiap tabel dan gambar disebut dan dijelaskan di teks, dan penjelasannya sesuai isinya.
4. Grafik diambil dari `results/figures/` dan angka tabel dari `results/tables/`. Jangan membuat grafik atau angka baru di dokumen.
5. Ukuran gambar menyesuaikan rasio aslinya supaya gambar dan caption muat dalam satu halaman.
6. Rumus metrik (precision, recall, F1, kappa) memakai fitur equation Word.
7. Diagram alur (CRISP-DM, alur data, alur skenario) dibuat dengan Mermaid, dirender ke gambar, lalu disisipkan. Kode Mermaid-nya disimpan.
8. Gambar yang belum tersedia (misalnya tangkapan layar Streamlit) diberi penanda "[masukkan gambar ... di sini]" lengkap dengan caption-nya.

### 14.4 Rujukan

1. Hanya referensi nyata yang boleh dipakai. Referensi yang tidak dirujuk di teks dihapus.
2. Angka latar belakang wajib bersumber (daftar sumber di spesifikasi §12). Buka sumbernya sebelum mengutip.
3. Sumber dataset wajib dicantumkan (Panduan A.5).
4. Gaya sitasi mengikuti arahan dosen jika ada. Jika tidak ada, tanyakan sebelum menulis daftar pustaka.
5. Semua tautan dijadikan hyperlink aktif.

### 14.5 Luaran dan checklist sebelum dikumpulkan

Luaran disimpan di `docs/luaran/` dengan awalan `FP-DM-C-01-`. Daftar lengkap dan padanannya di proyek ada di spesifikasi §10.1:
- `REPORT.pdf`;
- `DATASET-<n>.csv`;
- `KODEPROGRAM-<n>.ipynb` + READ-ME;
- `LINKSTREAMLIT.pdf`.

Checklist:
1. Semua yang diminta Panduan FP, catatan dosen, dan prompt sudah ada.
2. Setiap angka di laporan bisa ditelusuri ke `results/`, dan setiap proses di laporan bisa ditelusuri ke notebook (Panduan F).
3. Teknik pelabelan ditulis jujur (Aturan Emas 3).
4. Tidak ada em-dash/en-dash pemisah kalimat, titik koma yang tidak perlu, `*` mentah, bold berlebihan, nama file atau kode internal, maupun frasa klise AI.
5. Format sesuai 14.2 dan 14.3: tidak ada halaman kosong, tidak ada header tabel ganda, dan nomor caption berurutan.
6. Laporan, dataset, kode, dan Streamlit konsisten satu sama lain.
7. `contexts/` sudah diperbarui.

---

## 15. Definition of Done

1. Notebook atau kode sudah dijalankan, dan hasilnya sesuai permintaan.
2. Notebook lolos Restart & Run All.
3. Aturan Emas, aturan teknis, dan larangan metodologis dipatuhi.
4. `contexts/` sudah diperbarui (log, status di INDEX, keputusan, dan todo bila perlu).
5. Laporan penyelesaian lengkap, termasuk commit message.
6. Tidak ada pertanyaan terbuka yang diam-diam diputuskan sendiri.

---

## 16. Dilarang

- Menebak saat ambigu lalu melanjutkan diam-diam.
- Menambah fitur, skenario, refactor besar, atau file di luar permintaan (scope creep).
- Mengklaim "sudah berjalan" tanpa menjalankan.
- Hardcode angka hasil, path absolut, secret, atau seed acak.
- Melabeli komentar, mengubah label, atau mengisi label dari kata kunci/model.
- Menulis bahwa label dibuat tanpa bantuan LLM, atau menyebut LLM sebagai pelabel mandiri.
- Melonggarkan aturan di file ini tanpa persetujuan eksplisit orchestrator.
- Menyimpan memori proyek di luar `contexts/`.
