# Log Sesi

Entri terbaru ditaruh di **atas**. Entri lama tidak dihapus. Format:

```
### YYYY-MM-DD | <judul tugas> | <nama model/agent>
- Selesai: <apa>
- File: <daftar singkat>
- Status verifikasi: <lolos / sebagian / belum>
- Berikutnya: <usulan>
```

### 2026-12-17 | Step 1 perombakan bertahap: pengayaan EDA/interpretasi bebas leakage, polesan bahasa, README portofolio | Gemini 4 Neon (Antigravity)
- Selesai:
  - Membaca `docs/Panduan Final Project Data Mining [UPDATED].pdf`, `reference_audit/`, seluruh notebook 00–04, diagram, dan laporan lama.
  - Notebook `01`: menambah pemeriksaan nilai kosong data mentah (`kualitas_data_mentah.csv`) dan 15 *top n-gram* kelas `judol` vs `umum` pada `train.csv` (`top_ngram_kelas.csv`, `01_top_ngram_kelas.png`).
  - Notebook `03` dan `04`: menyelaraskan istilah `validasi silang` → *cross-validation*; menambah interpretasi 15 fitur pendorong `judol` vs `umum` dari *Logistic Regression* S5 pada `train.csv` (`fitur_terpenting_s5.csv`, `04_fitur_terpenting_s5.png`).
  - `streamlit_app.py`: menyelaraskan istilah ke *cross-validation*.
  - `README.md`: ditulis ulang bergaya portofolio tanpa menyebut skrip pembuat laporan maupun `docs/laporan/`.
  - `.gitignore`: menambahkan `reference_audit/` dan `docs/laporan/`.
- File: `notebooks/{01_data_understanding,03_modeling,04_evaluation}.ipynb`, `results/tables/{kualitas_data_mentah,top_ngram_kelas,fitur_terpenting_s5}.csv`, `results/figures/{01_top_ngram_kelas,04_fitur_terpenting_s5}.png`, `streamlit_app.py`, `README.md`, `.gitignore`, `contexts/{00_INDEX,01_proyek,03_arsitektur,04_keputusan,05_log_sesi}.md`
- Status verifikasi: lolos (`01`, `03`, `04` dijalankan via `nbconvert --execute` tanpa error; 50/50 CSV baseline memiliki hash MD5 100% identik; 2 grafik baru diperiksa visual; `Streamlit AppTest` 0 exception).
- Catatan git: `docs/laporan/` masih terlacak git; pengguna perlu menjalankan `git rm -r --cached docs/laporan` jika ingin menghilangkannya dari repo GitHub sambil tetap menjaga salinan lokal.
- Berikutnya: Step 2 (perbaikan diagram CRISP-DM, alur data, dan skenario) → Step 3 (rombak besar laporan akhir standar `reference_audit/` + jurnal ≥ 2022) → Step 4 (pembaruan luaran & QA).

### 2026-12-17 | README repositori diperbarui | Claude Opus 5.5 (Claude Code)
- Selesai: README ditulis ulang: anggota + NPM, link Streamlit, tabel hasil singkat (dari `hasil_skenario.csv`, `cv_per_video.csv`), struktur terbaru (`docs/laporan`, `docs/luaran`, tanpa menyebut folder catatan kerja), proses pelabelan apa adanya, urutan menjalankan, cara membuat ulang laporan dan luaran.
- File: `README.md`
- Status verifikasi: lolos (angka dicocokkan dengan `results/tables/`, tanpa istilah terlarang dan em/en dash).
- Catatan: `docs/luaran/` berisi salinan dataset (DATASET-1..11). Folder `data/` di-gitignore; pengguna perlu memutuskan apakah salinan CSV itu ikut di-push.

### 2026-12-17 | Luaran lengkap FP (P18 bagian luaran) | Claude Opus 5.5 (Claude Code)
- Selesai: `docs/luaran/` berisi REPORT.pdf (45 hlm), DATASET-1..11.csv, KODEPROGRAM-1..7, READ-ME.pdf (3 hlm), LINKSTREAMLIT.pdf (1 hlm). Link Streamlit dari pengguna dicatat di `01_proyek.md`.
- File: `docs/laporan/buat_luaran.py`, `docs/laporan/{readme_luaran,link_streamlit}.docx`, `docs/luaran/*`, `contexts/{00_INDEX,01_proyek,03_arsitektur,04_keputusan,08_todo}.md`
- Status verifikasi: sebagian. Salinan dicek md5, PDF dirender dan hyperlink terbaca. Link Streamlit diakses tanpa login dialihkan ke share.streamlit.io/-/auth, belum terkonfirmasi publik. Repo GitHub di READ-ME juga perlu dipastikan publik.
- Berikutnya: pengguna cek link di jendela penyamaran, tim baca ulang laporan, kumpulkan luaran, persiapan presentasi 18 Des.

### 2026-12-17 | Laporan akhir DOCX (P18 bagian laporan) | Claude Opus 5.5 (Claude Code)
- Selesai: laporan lengkap BAB I-V + daftar pustaka APA (27 sumber terverifikasi), 45 halaman, 15 tabel, 8 gambar, 10 persamaan. Semua angka dibaca skrip dari `results/tables/`; assert di skrip memeriksa klaim perbandingan (selisih vs std, urutan F1). Field diperbarui dan diekspor PDF lewat Word (pwsh), lalu dicek per halaman.
- File: `docs/luaran/FP-DM-C-01-REPORT.docx`, `docs/laporan/{buat_laporan,format_docx,render_diagram}.py`, `docs/laporan/perbarui_field.ps1`, `docs/laporan/diagram_*.mmd/.png`, `docs/laporan/{streamlit_eda,streamlit_hasil,logo_upn}.png`, `contexts/{00_INDEX,01_proyek,03_arsitektur,04_keputusan,08_todo}.md`
- Status verifikasi: lolos (build + update field + render PDF; cek teks tanpa `*`, em/en dash, `{eq:`, rujukan kosong, istilah internal).
- Catatan: python-docx dipakai dari Python global, tidak ditambahkan ke `requirements.txt`. Gambar Streamlit adalah tangkapan layar lokal, bukan dari link deploy.
- Berikutnya: tim membaca ulang isi, ekspor PDF, deploy Streamlit + `LINKSTREAMLIT.pdf`, salinan DATASET/KODEPROGRAM + READ-ME.

Entri sebelum 17 Des 2026 belum mencantumkan nama model. Path di entri lama sudah diarahkan ke lokasi baru (D-024).

### 2026-12-17 | Cek validasi silang per video (D-031) | Claude Opus 5.5 (Claude Code)
- Selesai:
  - `normalisasi_teks` dipindah ke `src/utils.py`; notebook 03 mengimpornya (re/unicodedata tidak lagi diimpor).
  - Notebook 04 B: sub-bagian "Cek ketahanan: validasi silang per video" (StratifiedGroupKFold 5, grup `video_id`, strata label + platform, S2 + S5), sebelum temuan akhir. Temuan akhir mendapat poin 6 dan rekomendasi ditambah.
  - `09_template_temuan.md` B.3/B.4/B.5 diperbarui.
  - Halaman persiapan dikoreksi: baris batasan, 2 tanya jawab, peta 04, angka sorotan F1 video baru 0,644.
- Hasil: F1 S2 0,748 → 0,596, S5 0,799 → 0,644 (turun sekitar 0,15, melebihi std). Selisih S5-S2 per video 0,048, di bawah std.
- File: `src/utils.py`, `notebooks/03_modeling.ipynb`, `notebooks/04_evaluation.ipynb`, `results/tables/{fold_per_video,cv_per_video,cv_per_video_platform}.csv`, contexts.
- Status verifikasi:
  - 03 dan 04 dijalankan tanpa error;
  - md5 semua CSV lama identik (`normalisasi_teks` di utils menghasilkan hasil S5 yang sama);
  - CSV baru deterministik pada dua kali run.
- Berikutnya:
  - Streamlit belum menampilkan cek per video (tanya pengguna).
  - Laporan P18 wajib memuat temuan ini sebagai keterbatasan utama.

### 2026-12-17 | Pesan "Tersimpan" di notebook + penjelasan urutan CRISP-DM | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Permintaan pengguna: setiap penyimpanan CSV terlihat saat notebook dijalankan.
  - `src/utils.py` mendapat `simpan_csv` dan `simpan_gambar`. Semua 40 baris `to_csv`/`savefig` di notebook 00-04 diganti (notebook 03 kini mengimpor `src.utils`).
  - File isian tim yang sudah ada mencetak "tidak ditimpa".
  - Heading notebook 01 B diganti "Data berlabel (putaran kedua)", dengan alasan dijalankan setelah 02: label dari pelabelan (Data Preparation), angka S5 hanya dari data latih, dan CRISP-DM iteratif.
  - Halaman persiapan diperbarui: tanya jawab urutan CRISP-DM dan baris `src/utils.py`.
- File: `src/utils.py`, `notebooks/0*.ipynb`, contexts (03, 05).
- Status verifikasi:
  - kelima notebook lolos dijalankan, 71 pesan "Tersimpan";
  - md5 semua CSV `results/tables`, `data/labeled`, dan `data/processed` identik.
  - Catatan: run pertama notebook 00 gagal (`simpan_csv` belum diimpor karena notebook 00 belum mengimpor `src.utils`); diperbaiki lalu lolos.
- Terbuka: cek split per video masih menunggu keputusan pengguna.

### 2026-12-17 | Notebook dirampingkan + bahan persiapan presentasi | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Notebook 00–04 dirampingkan (D-030): markdown sekitar 60 ribu → 14 ribu karakter, ditambah 102 komentar kode satu baris (≤ 74 karakter).
  - Notebook 03: sel "Hasil S4" yang salah tempat (tepat setelah import) dipindah ke setelah kode S4; dua sel markdown S5 dilebur ke komentar kode.
  - AGENTS.md §7.1/§7.2 diubah sesuai D-030.
  - Halaman artifact privat "Persiapan presentasi FP judol" dibuat untuk belajar tim (https://claude.ai/artifact/TE1MY4d41mTEoDdEr9XBLs). Isi: alur cerita, peta notebook → results, cara baca Streamlit, alasan keputusan, batasan, 24 tanya jawab, istilah. Bukan luaran.
  - Jawaban di chat: batasan dan alasannya, serta alasan Dummy (accuracy Dummy 0,9375 vs S1 0,942 dengan recall 0,070).
- File: `notebooks/0*.ipynb`, `AGENTS.md`, contexts (04, 05).
- Status verifikasi:
  - kelima notebook dijalankan ulang (00 → 02 → 01 → 03 → 04), 0 error;
  - md5 semua `results/tables/*.csv` dan file label/diskusi tim identik sebelum dan sesudah;
  - scan istilah terlarang dan tanda pisah bersih;
  - halaman artifact dicek lewat screenshot desktop/mobile, tanpa overflow.
- Terbuka: **cek split per video (StratifiedGroupKFold, S2 + S5, hanya data latih)**. Pro dan kontranya sudah dijelaskan, keputusan menunggu pengguna. Kalau jadi dijalankan, perbarui baris batasan di halaman artifact.
- Berikutnya: keputusan cek per video, deploy Streamlit, P18 laporan.

### 2026-12-17 | P17 revisi Streamlit menjadi dashboard | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Koreksi pengguna dicatat: "minimal 2" berarti EDA + hasil pemodelan (bukan 2 halaman), dan Streamlit harus dashboard dengan sedikit teks.
  - `streamlit_app.py` ditulis ulang (D-029 revisi): satu halaman, 5 metrik, tab EDA (5 chart) dan Hasil pemodelan (4 chart + tabel di expander).
  - Chart Altair dari CSV, label angka format Indonesia.
  - Tidak lagi membaca `results/figures/`.
- File: `streamlit_app.py`, contexts (06, 04, 03, 08).
- Status verifikasi:
  - lolos AppTest: 0 exception, 0 warning, 9 chart, semua pilihan skenario;
  - tanpa `results/` aplikasi menampilkan "TIDAK DITEMUKAN";
  - screenshot Chromium kedua tab diperiksa visual, lalu diperbaiki: sumbu format Inggris disembunyikan, label terpotong, tinggi chart disamakan;
  - server dihentikan.
- Berikutnya: pengguna cek tampilan, push, dan deploy → P18.

### 2026-12-17 | P17 aplikasi Streamlit | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Catatan dosen tentang Streamlit dicatat di `06_catatan_dosen.md`.
  - `streamlit_app.py` dibuat (D-029), 4 halaman:
    - Ringkasan: metrik, RQ, alur data dari `log_cleaning`, dan teknik pelabelan jujur;
    - EDA: tab mentah, berlabel, dan validitas label (kappa + indikator, bukan label);
    - Hasil pemodelan: tabel skenario, CV ± std + uji, grafik, dan confusion matrix per skenario;
    - Temuan: jawaban RQ dari CSV, per platform, kebocoran templat, pola kesalahan OOF/uji per skenario, rekomendasi, keterbatasan.
  - `use_container_width` (usang di 1.67) diganti `width="stretch"`.
  - README: bagian Streamlit, status notebook, urutan run 00 → 02 → 01 → 03 → 04 (sebelumnya glob `0*` salah urut), dan deskripsi `contexts/` tanpa istilah "agent AI".
- File: `streamlit_app.py`, `README.md`, contexts.
- Status verifikasi:
  - lolos `AppTest` untuk 4 halaman, semua pilihan skenario, dan kedua sumber pola: 0 exception, 0 warning, metrik cocok dengan `cm_*.csv`;
  - uji tanpa `results/` menampilkan "TIDAK DITEMUKAN" tanpa crash;
  - server lokal health `ok`/HTTP 200 lalu dihentikan;
  - tidak ada akses `data/` atau model.
  - **Belum:** tampilan visual di browser dan deploy (oleh pengguna).
- Berikutnya: pengguna push + deploy, cek link dari perangkat lain → P18.

### 2026-12-17 | P15 test dibuka sekali + P16 evaluasi akhir dan templat temuan | Claude Opus 5.5 (Claude Code)
- **Test dibuka sekali oleh pengguna: 2026-12-17 sekitar 14.40 WIB** (waktu file `cm_*.csv`), untuk Dummy + S1–S5 sesuai D-028. Agent menjalankan ulang notebook 03 sekali untuk cek determinisme, dan angkanya identik.
- Hasil test (`hasil_skenario.csv`), F1 judol: dummy 0, s1 0,236, s2 0,772, s3 0,759, s4 0,788, s5 0,794. Semua penanganan masih dalam mean ± std CV-nya, dengan urutan sama seperti CV.
- Notebook 03: teks "Hasil pada data uji".
- Notebook 04:
  - fungsi bagian A dibuat umum (`buat_penanda`, `baca_prediksi`, `analisis_kesalahan`, `tabel_pola`, `contoh_kesalahan`); hash `error_analysis_s*.csv` identik;
  - bagian B: tabel perbandingan, `04_f1_skenario.png`, `04_confusion_matrix.png`, `error_analysis_test_s1..s5.csv`, contoh FN/FP test S5 (mention disamarkan), `metrik_per_platform.csv`, `kebocoran_templat.csv`, temuan + rekomendasi.
- Temuan kunci:
  - S5: TP 116/140, FP 36. S4: FP 17, FN 38.
  - F1 S5 YouTube 0,821 vs TikTok 0,706 (judol TikTok test hanya 33).
  - Kebocoran templat 14/140 (10%); F1 S5 templat baru 0,782.
- `09_template_temuan.md` diisi otomatis dari CSV (A per skenario s1–s5, B.1–B.5). Templat kosong disimpan di scratchpad sesi.
- File: `notebooks/03_modeling.ipynb`, `notebooks/04_evaluation.ipynb`, `results/tables/{cm,prediksi_test,error_analysis_test}_*.csv`, `metrik_per_platform.csv`, `kebocoran_templat.csv`, `results/figures/04_*.png`, contexts.
- Status verifikasi: lolos (notebook 03 dan 04 dijalankan tanpa error; grafik diperiksa visual dan diperbaiki: legend, label tumpuk, desimal koma).
- Berikutnya: P17 Streamlit, P18 laporan.

### 2026-12-17 | Hasil S4/S5, kunci daftar skenario, error analysis OOF (P11), dan penyiapan test (P15) | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Pengguna menjalankan S4/S5. Agent menulis "Hasil S4" dan "Hasil S5" dari CSV.
    - S4: F1 0,783 ± 0,040, selisih 0,035 di bawah std; precision 0,888; PR-AUC 0,839.
    - S5: F1 0,799 ± 0,029; recall terdampak 0,691 → 0,840.
  - D-028: daftar final dikunci (Dummy + S1–S5).
  - `src/utils.py`: tambah `has_styled_chars` dan `has_mixed_script`, dipindah dari notebook 01 karena juga dipakai notebook 04. Notebook 01 memakai keduanya, dan hash keempat `eda_*.csv` identik.
  - Notebook 04 A: penanda pola, `error_analysis_s1..s5.csv`, contoh 25 FN/FP S2 dan S5 dengan mention disamarkan `@akun`. Temuan:
    - tersamar 58,7% FN S2 vs 50,8% judol, turun ke 47,6% di S5;
    - FN S5 tersisa: huruf kotak/lingkaran, kapital kecil, nama situs polos, mention saja, kode referral; pendek 12,6% vs 5,7%, TikTok 34,0% vs 23,4%;
    - FP: pujian pendek atau bertemplat, kode referral bank, pertanyaan WD; TikTok terlalu terwakili di FP.
  - Notebook 03: fungsi evaluasi mencatat `PIPELINE`, dan sel evaluasi test ditambahkan (`SKENARIO_FINAL`, fit ulang di seluruh train, `cm_<id>`, `prediksi_test_<id>`, kolom `test_*`). Sel ini **belum dijalankan, test belum dibuka**.
- File: `src/utils.py`, `notebooks/01_data_understanding.ipynb`, `notebooks/03_modeling.ipynb`, `notebooks/04_evaluation.ipynb`, `results/tables/error_analysis_s{1..5}.csv`, contexts.
- Status verifikasi: notebook 01 dan 04 dijalankan agent tanpa error; sel notebook 03 lolos `ast.parse`, tetapi belum dijalankan; pindai istilah bersih.
- Berikutnya: pengguna Run All notebook 03 (membuka test) → agent mencatat jam, menulis hasil test → P16.

### 2026-12-17 | P8–P10 hasil S1–S3, keputusan lanjutan, dan penyiapan S4/S5 | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Pengguna menjalankan S1–S3 sendiri (hemat token; preferensi: agent memberi langkah, pengguna menjalankan notebook) dengan kode dari agent.
  - Agent menulis teks hasil S1/S2/S3 dan bagian "Memilih skenario lanjutan" dari `hasil_skenario.csv`. Bagian itu dipindah ke sebelum S4.
  - Keputusan D-027. Kartu S4/S5 diperbarui (pembanding S2), dan sel kode S4, S5, serta recall subset terdampak normalisasi ditambahkan, **belum dijalankan**. Import `re` dan `unicodedata` ditambahkan di setup.
- File: `notebooks/03_modeling.ipynb`, contexts (`04_keputusan`, `00_INDEX`).
- Status verifikasi: sebagian (S1–S3 dijalankan pengguna tanpa error; S4/S5 belum dijalankan; fungsi normalisasi diuji pada contoh teks).
- Berikutnya: pengguna menjalankan Restart & Run All notebook 03 → agent menulis hasil S4/S5 → P11.

### 2026-12-17 | P6 EDA berlabel 2×2 (notebook 01 B) + P7 kerangka evaluasi dan Dummy (notebook 03) | Claude Opus 5.5 (Claude Code)
- Selesai P6:
  - `eda_2x2.csv`: judol YouTube 535 (dup dibuang 273), umum 9.048 (446); judol TikTok 164 (36), umum 1.440 (400). Total duplikat cocok dengan log (778/586).
  - Tersamar: judol 52,0% YT / 48,2% TT vs umum 0,11% / 0,28%.
  - Mention: judol TikTok 53,1% (banyak pujian generik + mention akun).
  - Konsentrasi: judol TikTok di 8 video (top-10 = 100%), YouTube di 25 video (top-10 79,4%).
  - `eda_berlabel_platform.csv`:
    - presisi/recall indikator (bukan label) YT 0,825/0,778, TT 0,216/0,360. FP TikTok didominasi "deposit/deposito" di video perbankan, "jackpot", dan "gacor" sehari-hari (dicek dari sampel);
    - judol tersamar di train 284 (50,8%), jadi syarat data S5 ada; keputusan S5 tetap menunggu error analysis S1–S3.
  - Grafik `01_distribusi_2x2.png` dengan format angka Indonesia.
- Selesai P7:
  - Fold dibuat sekali (`fold_cv.csv`: judol per fold validasi 111–112, fold latih 447–448).
  - `evaluasi_skenario` memakai `cross_validate(return_estimator=True)`. OOF diambil dari model per fold yang sama (tanpa refit, setara `cross_val_predict`). Skor = `predict_proba` atau `decision_function`. Std memakai ddof=1. Precision/F1 memakai `zero_division=0`.
  - Dummy: accuracy 0,9375, F1 judol 0, PR-AUC 0,0625, macro-F1 0,4839. Kartu S1/S3 diberi angka aktual (judol train 6,2%, 1 : 15,0; judol per fold latih 447–448).
- Tambahan:
  - File hasil baru di luar rencana awal: `eda_berlabel_platform.csv` dan `fold_cv.csv`, supaya angka markdown bisa ditelusuri ke `results/`.
  - En-dash rentang di markdown semua notebook diganti tanda hubung.
- File: `notebooks/01_data_understanding.ipynb`, `notebooks/03_modeling.ipynb`, `results/tables/{eda_2x2,eda_berlabel_platform,fold_cv,hasil_skenario,oof_dummy}.csv`, `results/figures/01_distribusi_2x2.png`, contexts.
- Status verifikasi: lolos (kelima notebook dijalankan berurutan 00 → 02 → 01 → 03 → 04 tanpa error; file isian tim tidak berubah; pindai istilah internal bersih).
- Berikutnya: P8–P10 (S1, S2, S3).

### 2026-12-17 | P5: keputusan ragu, gabung label, dan split (notebook 02 bagian C) | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Membaca `ragu_untuk_dibahas_answered.csv` (177 baris, id sama, semua terisi): judol 77, umum 53, buang 47 → `keputusan_ragu.csv`.
  - Label digabung dari antrean, overlap (sepakat + `label_overlap_final.csv`), dan keputusan `ragu`. Komentar `buang` dibuang: YouTube 730, TikTok 1.245 (43,7% TikTok). Log cleaning ditambah langkah `gabung_label` (0 dibuang, tanpa cutoff) dan `buang_label_buang`.
  - `dataset_berlabel.csv` 11.187 baris (judol 699 = 6,2%; YouTube 535/9.583, TikTok 164/1.604). Overlap ikut masuk dataset karena antrean lengkap.
  - Split: train 8.949 (judol 559), test 2.238 (judol 140). Persen judol train/test: YouTube 5,58/5,58, TikTok 10,21/10,28. Perkiraan judol per fold 111,8. `distribusi_split.csv`.
  - Teks hasil diisi dari CSV. En-dash rentang angka di markdown diganti tanda hubung.
- File: `notebooks/02_data_preparation.ipynb`, `data/processed/{dataset_berlabel,train,test}.csv`, `results/tables/{log_cleaning,keputusan_ragu,distribusi_split}.csv`, contexts (`00_INDEX`, `03_arsitektur`, `04_keputusan` D-026, `08_todo`)
- Status verifikasi: lolos (nbconvert 0 error; assert tanpa irisan train/test, selisih persen judol < 1 poin, judol per fold ≥ 10; menjalankan ulang tidak mengubah hash output; file isian tim tidak berubah).
- Berikutnya: P6 (EDA 2×2) dan P7 (fungsi evaluasi + Dummy), lalu S1–S3.

### 2026-12-17 | Keputusan overlap final dan ekspor komentar ragu untuk dibahas | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Tim mengisi `label_final` di `ketidaksepakatan_overlap.csv`: 3 `buang`, 1 `judol`. Notebook 02 B sekarang membaca file itu tanpa menimpanya, lalu menurunkan `label_overlap_final.csv` dan `results/tables/keputusan_overlap.csv`.
  - Notebook 02 C bagian awal mengekspor 177 komentar `ragu` (Fajar 109, Fawwaz 32, Hafidz 35, overlap 1; TikTok 114, YouTube 63) ke `data/labeled/ragu_untuk_dibahas.csv`, dibuat sekali saja. Ringkasan di `results/tables/ringkasan_ragu.csv`. Keputusan D-026.
  - AGENTS.md: aturan bahwa file diskusi yang diisi tim tidak boleh ditimpa kode (pola "tulis hanya jika belum ada").
  - Cadangan isian tim disimpan di scratchpad sesi (`ketidaksepakatan_overlap_isian_tim.csv`).
- File: `notebooks/02_data_preparation.ipynb`, `data/labeled/{label_overlap_final,ragu_untuk_dibahas}.csv`, `results/tables/{keputusan_overlap,ringkasan_ragu}.csv`, `AGENTS.md`, `contexts/{00_INDEX,03_arsitektur,04_keputusan}.md`
- Status verifikasi: lolos (nbconvert 0 error; hash file label dan isian tim tidak berubah; menjalankan ulang notebook tidak mengubah file apa pun).
- Berikutnya: tim mengisi `label_final` 177 komentar ragu → P5.

### 2026-12-17 | P4: kappa overlap (notebook 02 bagian B) | Claude Opus 5.5 (Claude Code)
- Selesai: validasi label overlap (150 baris, id cocok dengan antrean, label valid). Hasil `results/tables/kappa.csv`:
  - semua kategori: kappa 0,9486 (hampir sempurna), setuju 97,33%;
  - biner (134 baris judol/umum oleh keduanya): kappa 0,9823, setuju 99,25%.
- Tabel silang di `kappa_silang.csv`. 4 ketidaksepakatan diekspor ke `data/labeled/ketidaksepakatan_overlap.csv`: umum/judol 1, umum/buang 2, ragu/umum 1. Ada 1 komentar yang sama-sama `ragu`.
- Tafsir Landis & Koch ditulis di notebook, beserta dua catatan: sampel diperkaya indikator, dan kappa tidak mencakup bagian yang dibantu LLM.
- File: `notebooks/02_data_preparation.ipynb` (import `cohen_kappa_score`, bagian B), `results/tables/{kappa,kappa_silang}.csv`, `data/labeled/ketidaksepakatan_overlap.csv`
- Status verifikasi: lolos (nbconvert 0 error; hash `label_*.csv` tidak berubah).
- Berikutnya: tim memutuskan label final 4 komentar (+ komentar yang sama-sama ragu) → `label_overlap_final.csv`; lalu P5.

### 2026-12-17 | Klarifikasi pelabelan, penjelasan folder, dan audit bahasa notebook | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Klarifikasi pelabelan dari pengguna dicatat: anotatornya **tiga orang**. Setiap orang melabeli manual ≥ ±1.500 komentar, lalu melanjutkan dengan Gemini (web, "Neon", effort high) lewat *few-shot*, dan **semua label usulan Gemini diperiksa ulang**. D-023 diperbarui, Aturan Emas 3 ditulis ulang.
  - Alasan overlap dua anotator dicatat: Hafidz pihak netral (penyiap sampel, penghitung kappa, penengah). Nama teknik: *double annotation*, IAA, Cohen's Kappa, *adjudication* (D-025).
  - `03_arsitektur.md` ditambah tiga bagian: fungsi setiap folder, alasan data dipecah empat folder (beserta perjalanan sebuah komentar), dan urutan pengerjaan.
  - `01_proyek.md` ditambah bagian teknik pelabelan, keterbatasan wajib, dan preferensi kerja pengguna.
  - AGENTS.md §7.3 ditambah daftar istilah internal yang dilarang di notebook/README/laporan, dan aturan bahwa teks rencana diperbarui menjadi kejadian sebenarnya.
  - Audit semua notebook:
    - 00: kalimat "label dibuat manual di notebook 02" diperbaiki.
    - 01: heading "Artefak cara sampling" → "Pengaruh cara pengambilan video", dan batasan pelabelan diperbarui.
    - 02: alasan dua penilai overlap ditambahkan; teks instruksi antrean diubah menjadi penjelasan; sel baru "Proses pelabelan"; TODO C tanpa cutoff.
    - 03: "gerbang keputusan" → "memilih skenario lanjutan".
- File: `AGENTS.md`, `contexts/{00_INDEX,01_proyek,02_spesifikasi,03_arsitektur,04_keputusan,06_catatan_dosen,07_panduan_tim}.md`, `notebooks/0{0,1,2,3}_*.ipynb`
- Status verifikasi: lolos (kelima notebook nbconvert --execute 0 error; pemindaian istilah internal di markdown notebook bersih).
- Berikutnya: P4 kappa overlap.
- Tambahan (jawaban pengguna di sesi yang sama):
  - NPM Hafidz Ridwan Cahya 23082010093, Fajar Ramadhandi Hidayat 23082010099, Muhammad Fawwaz D H 23082010127.
  - `label_overlap_fajar.csv` sudah di-rename tanpa spasi.
  - Dosen tidak diberi tahu terpisah; presentasi 18 Des.
  - `agent_references/` sudah dihapus.
  - Catatan terkait di AGENTS.md, README, `00_INDEX`, `01_proyek`, `03_arsitektur`, `06_catatan_dosen`, dan `08_todo` diperbarui.

### 2026-12-17 | Reorganisasi contexts, aturan agent, dan pencatatan pelabelan | Claude Opus 5.5 (Claude Code)
- Selesai:
  - Dokumen proyek dipindah dari `docs/` dan `prompt/` ke `contexts/` dengan nama bernomor (D-024).
  - Ditambah `00_INDEX`, `01_proyek`, `03_arsitektur`, dan `06_catatan_dosen`.
  - `AGENTS.md` ditulis ulang (aturan saja, protokol contexts, aturan laporan DOCX). `CLAUDE.md` dan `GEMINI.md` (Antigravity) dibuat.
  - Proses pelabelan dicatat: manual + dibantu LLM Gemini, tanpa penanda per baris; overlap manual (Fawwaz 4:48, Fajar 5:12). Aturan Emas 3 diubah (D-023).
  - Klaim "label manual" diperbaiki di spesifikasi, panduan tim, todo, prompt, templat, README, dan batasan di notebook 01.
  - `prompt/*` dikeluarkan dari `.gitignore`. `docs/luaran/` dibuat.
  - Auto memory Claude (catatan git) dipindah ke `01_proyek.md` lalu dihapus.
- Keputusan diambil lewat wawancara pengguna: pindah + rapikan; format log/keputusan gabungan; docs = panduan + luaran; prompt ke `contexts/prompts/`; aturan di AGENTS, fakta di contexts; contexts satu-satunya memori; GEMINI untuk Antigravity; laporan DOCX + aturan referensi; semua label dipakai; `agent_references/` dihapus sendiri oleh pengguna.
- File: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `.gitignore`, `contexts/*`, `contexts/prompts/*`, `docs/luaran/.gitkeep`, `notebooks/01_data_understanding.ipynb` (satu kalimat batasan)
- Status verifikasi: lolos (tidak ada rujukan path lama yang tersisa; notebook 01 hanya berubah di markdown).
- Berikutnya: P4 kappa overlap; tim mendiskusikan ketidaksepakatan → `label_overlap_final.csv`; P5 split; P7 paralel.

### 2026-12-17 | P1 + P2: Business Understanding dan EDA data mentah (notebook 01) | Claude Opus 5.5 (Claude Code)
- Selesai: Business Understanding (masalah + 6 sumber, tujuan, RQ1–RQ3 + RQ bersyarat sama dengan spesifikasi §2.2, alasan klasifikasi, ukuran keberhasilan, batasan termasuk artefak sampling dan pembekuan data). Bagian A: profil, indikator/huruf bergaya/huruf mirip/non-Indonesia, kosong dan duplikat, kembaran per indikator, panjang teks, konsentrasi video, kategori video, 9 temuan + paragraf artefak sampling. Semua angka indikator ditandai "bukan label".
- Cocok dengan audit §3.2: indikator mentah 750/437, unik 505/381, kembaran YT-berindikator 44,9%, TT 17,8%, top-10 indikator 78,1%/73,9%, 44 teks lintas platform, non-Indonesia ±192/±484.
- Temuan baru: 59 komentar TikTok > 1.000 karakter, 35 ditandai indikator, banyak berupa reaksi "JACKPOOO…" (umum menurut panduan); 252 teks TikTok satu karakter (kebanyakan emoji).
- Pengerjaan dialihkan dari Fajar ke Hafidz (AI) karena Fajar sedang melabeli overlap.
- File: `notebooks/01_data_understanding.ipynb`, `results/tables/{eda_mentah,eda_kategori_video}.csv`, `results/figures/01_{panjang_teks,konsentrasi_video,indikator_kategori}.png`
- Status verifikasi: lolos (nbconvert --execute, 0 error; tidak ada kolom identitas dimuat).
- Berikutnya: P7 (kerangka evaluasi + Dummy) sambil menunggu label; P4 setelah label overlap masuk.

### 2026-12-17 | P3: penggabungan, cleaning, dedup, dan antrean pelabelan | Claude Opus 5.5 (Claude Code)
- Selesai: notebook 02 bagian A. Hasil `log_cleaning.csv`: 14.597 mentah → 14.526 setelah buang kosong (YT 3, TT 68) → 13.162 setelah dedup (YT 778, TT 586); sama dengan angka audit. Antrean: overlap 150 (75 berindikator, 75 tidak; YT 103, TT 47) dan tiga antrean 4.337–4.338 komentar per orang. Semua pemeriksaan P3 lolos (tidak ada teks kembar, setiap id tepat sekali, tanpa kolom identitas/indikator, id TikTok 19 digit).
- Catatan jadwal: pelabelan belum dimulai per 17 Des (tenggat). Orchestrator memutuskan tetap mengejar hari ini; cutoff pelabelan dipercepat (jam ditentukan orchestrator).
- File: `notebooks/02_data_preparation.ipynb`, `data/processed/dataset_bersih.csv`, `data/labeled/antrean_{overlap,hafidz,fajar,fawwaz}.csv`, `results/tables/{log_cleaning,ringkasan_antrean}.csv`
- Status verifikasi: lolos (nbconvert --execute tanpa error; output identik saat dijalankan ulang).
- Berikutnya: pelabelan (overlap dulu oleh Fajar dan Fawwaz); sambil menunggu, P2 (EDA mentah).

### 2026-12-12 | Penulisan ulang README dan markdown notebook
- **Selesai:**
  - README utama dan `scraping/README.md` ditulis ulang supaya ringkas dan tanpa rujukan ke `docs/`. Penjelasan bahwa scraper menulis ulang seluruh file mentah juga diperbaiki.
  - Markdown kelima notebook ditulis ulang dengan bahasa yang lebih natural. Kartu S1–S5 isinya tetap, tetapi tanpa rujukan dokumen dan tanpa angka audit.
  - Notebook 00 kini menyimpan `results/tables/ringkasan_data_mentah.csv` dan `asal_data_mentah.csv`. Angka di markdown-nya diisi dari kedua file itu: 14.597 komentar; YouTube mode all 4.858 (56 video) dan mode targeted 6.236 (22 video); TikTok proyek 3.227 (27 video) dan rekan 276 (17 video).
  - Aturan gaya tulisan ditambahkan ke AGENTS §5.
- **File:** `README.md`, `scraping/README.md`, `notebooks/0*.ipynb`, `results/tables/{ringkasan,asal}_data_mentah.csv`, `AGENTS.md`, `contexts/02_spesifikasi.md` (§6.1), `contexts/prompts/prompts_crispdm.md`
- **Status verifikasi:** lolos.
  - `jupyter nbconvert --execute` pada 5 notebook berjalan tanpa error.
  - Tidak ada rujukan `docs/` di notebook maupun README.
  - Hash data mentah tetap 11/11.
- **Berikutnya:** P3.

### 2026-12-11 | Refactor arsitektur sederhana (prompt refactor, D-021, D-022)
- **Selesai:**
  - Kode aplikasi lama dihapus (config dataclass, CLI orkestrasi, Makefile, pyproject, tests, paket kosong, `app/`, `models/`, `reports/`). Semuanya masih ada di riwayat `main`.
  - Indikator judol dipindah ke `src/utils.py` (`detect_signals`). Hasilnya identik dengan versi lama pada 14.597 komentar dan 122 ringkasan video.
  - Kode scraping diarsipkan di `scraping/`:
    - TikTok dipindah apa adanya; hanya import dan path yang diubah.
    - YouTube direkonstruksi dari log sesi 2 Des (D-021). Skema 4 file dan 82 kueri video cocok dengan data.
  - Data mentah diberi nama ulang ke `data/raw/yt_*`/`tt_*`, dan file state dipindah ke `data/arsip_scraping/`. Hash SHA-256 identik untuk 11/11 file, dan `data/archive/` yang kosong dihapus.
  - Lingkungan: dipasang `imbalanced-learn==0.14.2`, `notebook==7.6.6`, `ipykernel==7.4.0`, `nbconvert==7.18.0`. `requirements.txt` dibersihkan.
  - Notebook 00 (arsip scraping) dan kerangka 01–04 dibuat, termasuk kartu S1–S5 di 03.
  - Dokumen diselaraskan: README, AGENTS §4, spesifikasi §3.1/§6/§7/§10, PROMPTS, TODO_NOTEBOOK, PANDUAN_TIM, DECISIONS.
- **File:** `src/utils.py`, `scraping/**`, `notebooks/0*.ipynb`, `requirements.txt`, `.gitignore`, `.env.example`, `results/{tables,figures}/.gitkeep`, `data/arsip_scraping/.gitkeep`, dokumen di atas; penghapusan file lama.
- **Status verifikasi:** lolos.
  - `jupyter nbconvert --execute` pada 5 notebook berhasil, tanpa error.
  - Uji kesamaan indikator, hash data, import 21 modul arsip, dan `--help` kedua CLI semuanya lolos.
- **Berikutnya:** P3 (02 bagian A: gabung, cleaning, dedup, antrean pelabelan).

### 2026-12-11 | Keputusan bentuk dataset luaran
- **Selesai:** orchestrator memilih dataset luaran per platform, apa adanya (D-020): `FP-DM-C-01-DATASET-1..4` + file label. Spesifikasi §10.1/§10.3, README, dan TODO disesuaikan.
- **Ditunda atas arahan orchestrator:** setup lingkungan, refactor, dan P3. Orchestrator membenahi pondasi proyek sesuai revisi dosen terlebih dahulu.
- **File:** `contexts/02_spesifikasi.md`, `README.md`, `contexts/08_todo.md`, `contexts/04_keputusan.md`
- **Status verifikasi:** lolos (dokumen saja).
- **Berikutnya:** menunggu arahan orchestrator.

### 2026-12-11 | Penggabungan data TikTok rekan dan penamaan luaran
- **Selesai:**
  - Komentar dan daftar video TikTok rekan digabung ke `data/raw/comments_raw.csv` dan `videos.csv` secara append-only (D-019).
    - Komentar 3.227 → 3.503 (+276; 35 kembar dilewati).
    - Video 27 → 44 (+17).
    - Handle kreator diganti `creator_hash` dan URL diubah ke format `@_`.
  - Folder `judol-classification-dm/` dihapus. Recycle Bin diblokir sandbox, jadi dihapus permanen; kodenya masih ada di remote GitHub repo tersebut.
  - Angka audit dihitung ulang dengan definisi yang sama (indikator, **bukan label**):
    - 14.597 mentah → 14.526 setelah buang kosong → 13.162 setelah dedup.
    - Judol (indikator) 886 (6,73%, ±1 : 13,9). TikTok 381 dari 2.849 (13,37%), YouTube 505 dari 10.313 (4,90%).
  - **Kelas C, kelompok 01** ditemukan di `..\FP_DM\src\modus\config.py`, sehingga semua luaran berawalan `FP-DM-C-01-`.
- **Bentuk `DATASET.csv` masih terbuka.** Masalah handle sudah selesai. Opsinya:
  - **(A)** File per platform apa adanya: `DATASET-1` YouTube, `DATASET-2` TikTok, ditambah file `videos` dan label.
  - **(B)** Satu file mentah gabungan: semua baris kedua platform ditumpuk tanpa dibuang apa pun, ditambah `platform`/`kueri_sumber`, dengan label manual sebagai file kedua.
  - Rekomendasi: B, karena hanya satu file yang dimuat kode.
- **File:**
  - Data: `data/raw/comments_raw.csv`, `data/raw/videos.csv` (hanya ditambah baris).
  - Dokumen: `contexts/02_spesifikasi.md` (§3.1–3.3, §4, §5, §7, §10), `AGENTS.md`, `README.md`, `contexts/04_keputusan.md` (D-019), `contexts/prompts/prompts_crispdm.md` (P2, P3), `contexts/08_todo.md`, `contexts/07_panduan_tim.md`.
- **Status verifikasi:** lolos.
  - Uji kering lalu jalan sungguhan; prefiks byte kedua file tidak berubah.
  - Jumlah baris cocok; ID unik; semua `video_id` komentar ada di `videos.csv`; semua `comment_id` 19 digit; tidak ada handle tersimpan.
  - Backup file sebelum penggabungan dan zip folder rekan (tanpa `.env`) ada di scratchpad sesi.
- **Berikutnya:** keputusan bentuk dataset, refactor, P3.

### 2026-12-11 | Cek kepatuhan terhadap Panduan FP resmi
- **Selesai.** `docs/Panduan Final Project Data Mining [UPDATED].pdf` dibaca dan dicocokkan dengan dokumen proyek. Hasilnya:
  - **Sesuai:** task klasifikasi; sumber scraping diperbolehkan; bukan data sintetis (SMOTE hanya di Pipeline); BAB I–V; alasan preprocessing/algoritma/metrik; larangan leakage; BAB IV tidak mengulang BAB III; matriks penilaian; denda telat −10.
  - **Diperbaiki:**
    - Streamlit ternyata **wajib** (B.4), sehingga ditetapkan versi minimal yang hanya membaca `results/` (D-018), dengan Fajar sebagai pemilik.
    - Kode scraping wajib ikut luaran karena semua proses di laporan harus bisa ditelusuri ke kode.
    - Kode yang lebih dari satu file butuh READ-ME.
    - Luaran dan penamaan dipetakan di spesifikasi §10.
- **Terbuka:**
  - **Kelas dan nomor kelompok: TIDAK DITEMUKAN.**
  - **Bentuk `DATASET.csv` belum diputuskan.** Panduan meminta dataset mentah sebelum Data Preparation yang cocok dengan kode load. File mentah `tt_rekan` memuat handle kreator TikTok (`channel_id` 311/311 baris, `video_url` 22/22 video). Opsinya:
    - **(A) Kumpulkan file per sumber apa adanya** (`DATASET-1..n`). Paling mentah, tetapi jumlah filenya banyak dan `tt_rekan` melanggar privasi kecuali kolomnya dibuang.
    - **(B) Satu file mentah gabungan:** semua baris ketiga sumber ditumpuk tanpa dibuang apa pun (teks kosong dan duplikat tetap ada), kolom identitas dibuang, ditambah `sumber`/`platform`/`kueri_sumber`. File ini dibuat di tahap pengumpulan data (`00_scraping`), sedangkan label manual menjadi file kedua. Hanya satu file yang dimuat notebook 01/02, privasi aman, dan Data Understanding/Preparation tetap bisa dilakukan penuh.
    - Rekomendasi: B.
- **File:** `contexts/02_spesifikasi.md` (§2.4, §6, §6.1, §8, §10), `AGENTS.md`, `README.md`, `contexts/04_keputusan.md` (D-018), `contexts/07_panduan_tim.md`, `contexts/prompts/prompts_crispdm.md` (P17 Streamlit baru, Laporan jadi P18), `contexts/08_todo.md`.
- **Status verifikasi:** lolos untuk dokumen. Fakta handle dicek read-only pada file mentah rekan, tanpa menampilkan nilainya.
- **Berikutnya:** keputusan bentuk dataset dan kelas/nomor kelompok, lalu refactor dan P3.

### 2026-12-11 | Audit dan revisi dokumen setelah konsultasi dosen
- **Selesai.** Menjalankan `contexts/prompts/prompt_konsultasi_dosen.md`:
  - Fase 1: laporan audit read-only.
  - Fase 2: revisi dokumen, disetujui orchestrator ("revisi semua … execute now").
- **Kasus final.** Biner `judol` vs `umum`, YouTube + TikTok digabung, imbalance sebagai objek penelitian, RQ1–RQ3 + RQ tambahan bersyarat, skenario S1–S5, metrik utama F1 judol (D-012, D-013).
- **Rencana tim selesai disusun:** dedup sebelum split + pengukuran kebocoran templat (D-014), pelabelan manual dengan antrean acak, kappa overlap 150, dan cutoff Minggu 21:00 (D-015).
- **Data dibekukan:** `yt` + `tt` + `tt_rekan`; data FP_DM tidak dipakai; scraping ulang TikTok dibatalkan (D-016).
- **Struktur:** struktur target berbasis notebook (D-017).
- **Temuan audit** (indikator, **bukan label**):
  - 14.321 baris mentah → 12.926 setelah buang teks kosong dan duplikat ternormalisasi (tanpa `tt_rekan`).
  - Judol (indikator) 6,85% (±1 : 13,6): TikTok 14,58%, YouTube 4,90%.
  - 44,9% baris YouTube-judol (indikator) punya kembaran; 8,4% templat residual setelah dedup exact.
  - 554 komentar bersinyal kuat (huruf bergaya/homoglyph/nama situs).
  - **Belum ada label sama sekali.** Pelabelan menjadi jalur kritis.
- **File:**
  - Ditulis ulang: `contexts/02_spesifikasi.md` (spesifikasi teknis), `AGENTS.md`, `README.md`.
  - Ditambah: `contexts/04_keputusan.md` (status entri lama + D-012–D-017), `contexts/07_panduan_tim.md`, `contexts/prompts/prompts_crispdm.md`, `contexts/09_template_temuan.md`, `contexts/08_todo.md`.
  - Data, kode, notebook, dan `prompt/` **tidak diubah**.
- **Status verifikasi:** sebagian. Ini tugas dokumen; angka audit berasal dari skrip profil read-only di scratchpad (di luar repo), dan tidak ada notebook yang dijalankan.
- **Berikutnya:**
  - Konfirmasi status Streamlit.
  - Pulihkan atau init git.
  - Jalankan prompt refactor.
  - Pasang `imbalanced-learn`/`jupyter`/`ipykernel`.
  - P3 (02 bagian A + antrean) Sabtu pagi.

### 2026-12-03 | S2: Hasil run TikTok pertama dengan query jargon (live)
> Diperbarui 11 Des: rencana run lanjutan di entri ini **dibatalkan**, karena data dibekukan (D-016).

- Selesai: Orchestrator menjalankan `python scripts/01_scrape.py` (selesai ±03:23 WIB; berhenti di batas 60 video/run). Isi `data/raw/` sekarang: 811 kandidat, 80 video diprobe (20 dari run kode lama + 60 baru), 27 video lolos (2 lama + 25 baru), 3.227 komentar (601 lama + 2.626 baru). Dianalisis read-only.
- Temuan (indikator probe, BUKAN label): 437 komentar ter-flag, tetapi hanya 129 bersinyal kuat (nama situs, angka/huruf bergaya). Sumber terbaik `mahjong ways` (82 kuat dari 174 komentar), `gacor`, `maxwin`. Dua query memberi positif palsu: `deposit` membawa video deposito bank (777 komentar, 125 ter-flag, hanya 2 kuat), `jackpot` membawa video game/Roblox berbahasa asing (±331 dari 921 komentar diperkirakan non-Indonesia). `bandar` 9 diprobe, 0 lolos. Kandidat hashtag `maxwin`/`gacor`/`rtp` (148) belum dikunjungi karena urutan sumber menaruh hashtag setelah topik pembanding. 10 video menyumbang 74% komentar ter-flag. ±17% teks duplikat exact; 63 teks kosong; ±20% tanpa kata (emoji/mention saja).
- File: `data/raw/*` (tidak diubah)
- Status verifikasi: lolos (read-only; skema 14 kolom sesuai, URL `@_`, `author_hash` lengkap, tanpa `comment_id` duplikat).
- Berikutnya: Menunggu keputusan orchestrator: buang `deposit`/`jackpot`/`bandar`, tambah varian query yang terbukti, urutkan sumber per kategori (jargon + hashtag jargon dulu), lalu run lanjutan. Filter bahasa dan teks kosong dikerjakan di S5, bukan di data mentah.

### 2026-12-03 | S2 ulang: Adopsi pendekatan rekan tim (query jargon judol + endpoint komentar)
- Selesai: Repo rekan tim `judol-classification-dm` dipelajari (read-only). Komentar kini diambil dari endpoint `/api/comment/list/` lewat `context.request` di sesi browser yang sama: tidak lagi membuka halaman video atau scroll panel, 50 komentar per halaman, paginasi `cursor`; permintaan yang ditolak membuat video dilewati dan dicoba lagi di run berikutnya. Ada warm-up homepage saat browser dibuka. Query default diganti ke jargon judol + nama game slot + 3 topik umum pembanding; hashtag `maxwin`, `gacor`, `rtp`. `min_comment_count` 50 → 20. Selector ikon/panel komentar dihapus dari config. Proxy dan UA palsu dari repo rekan tim sengaja tidak diambil (D-011). Pemilihan video yang dikunjungi kini hanya dari sumber run ini, diurutkan menurut urutan sumber di config (jargon dulu), lalu menurut jumlah komentar. Akibatnya 538 kandidat topik umum dari run orchestrator sebelumnya (02:46–02:56, kode lama: 20 video diprobe, 2 lolos, 601 komentar; file `data/raw/` tidak diubah) tidak menyerobot antrean.
- File: `src/scraping/tiktok_browser.py`, `src/scraping/tiktok_collector.py`, `src/scraping/scrape_state.py`, `src/config.py`, `tests/test_tiktok_browser.py` (baru), `tests/test_tiktok_collector.py`, `README.md`, `contexts/02_spesifikasi.md`, `contexts/04_keputusan.md`
- Status verifikasi: lolos. `pytest` 34/34; `ruff check` dan `ruff format --check` lolos. Smoke test live (output ke folder sementara, bukan `data/raw/`): 79 kandidat, 8 video diprobe, 6 lolos, 1.461 komentar tersimpan, 147 ter-flag indikator (±10%, bukan label).
- Berikutnya: Orchestrator menjalankan `python scripts/01_scrape.py` ke `data/raw/`; kirim ringkasan log/`video_probes.csv`, lalu lanjut S3 (EDA).

### 2026-12-03 | S2 ulang: Pivot objek ke TikTok (scraper Playwright)
- Selesai: Objek studi kasus dialihkan ke TikTok (D-008). Data YouTube dipindah ke `data/archive/youtube/`; kode YouTube dihapus (`api_retry`, `youtube_client`, `video_discovery`, `collector`, `video_catalog`, `targeted*`, test terkait). Scraper baru: `tiktok_browser.py` (Playwright berjendela, tangkap respons halaman, deteksi CAPTCHA → tunggu manusia/berhenti), `tiktok_parsing.py`, `tiktok_collector.py` (discovery pencarian + hashtag → satu kunjungan per video → probe 60 komentar → simpan jika lolos), `scrape_state.py`, `privacy.py`; `judol_probe.py` diperkuat (homoglyph, akhiran nama situs, angka bergaya). Skema mentah 14 kolom. `append_new_rows` dipindah ke `src/utils/io.py`. `google-api-python-client` dihapus dari `requirements.txt`; `playwright==1.65.3` di `requirements-scrape.txt`. AGENTS.md, Blueprint, README, DECISIONS (D-008–D-010), `.env.example`, `.gitignore` diperbarui.
- File: `src/config.py`, `src/utils/io.py`, `src/scraping/{tiktok_browser,tiktok_parsing,tiktok_collector,scrape_state,privacy,judol_probe}.py`, `scripts/01_scrape.py`, `tests/test_{judol_probe,tiktok_parsing,tiktok_collector}.py`, `requirements*.txt`, `.env.example`, `.gitignore`, `AGENTS.md`, `README.md`, `docs/*`
- Status verifikasi: lolos. `pytest` 30/30; `ruff check` dan `ruff format --check` lolos. Uji kelayakan live: headless → CAPTCHA; berjendela → pencarian, hashtag, dan komentar termuat. Smoke test live end-to-end (output ke folder sementara, bukan `data/raw/`): 65 kandidat ditemukan, 3 video dibuka, masing-masing 60 komentar terbaca, skor 0–0,017 sehingga tidak ada yang lolos; CAPTCHA muncul sekali dan hilang sendiri dalam ±9 detik.
- Berikutnya: Orchestrator menjalankan `python scripts/01_scrape.py`. Pantau `video_probes.csv`; jika video viral besar (puluhan ribu komentar) konsisten berskor rendah karena urutan relevansi, pertimbangkan batas atas jumlah komentar atau sampel probe lebih dalam.

### 2026-12-03 | S2b: Hasil run bertarget pertama (live)
- Selesai: Orchestrator menjalankan `--mode targeted` (selesai 2026-12-03 02:06 WIB, tanpa quotaExceeded). 1.281 kandidat (686 search + 595 perluasan 14 channel); 476 kandidat berkomentar ≥100; 470 di-probe (semua status ok); 22 lolos ambang (hiburan 11, edukasi 9, gaming 2; musik/olahraga/berita 0) dan di-harvest. Kuota: 2.610 unit (targeted) + 89 unit (harvest). Total `comments_raw.csv` = 11.094 baris (run-1 4.858 + bertarget 6.236).
- Temuan (indikator probe, BUKAN label): komentar ter-flag 61 di run-1 vs 308 di data bertarget. Detektor melewatkan banyak promosi: 140 komentar berhuruf matematis tidak ter-flag (nama situs tanpa angka kembar seperti `ML138`, `PULAUWIN`, `DEWADORA`; homoglyph Sirilik seperti `DОRА77`; varian `gacir`). Ada komentar berbahasa Rusia. 7 video lolos ambang punya >500 komentar sehingga terpotong cap 500.
- File: `data/raw/videos.csv`, `data/raw/comments_raw.csv`, `data/raw/video_probes.csv`, `data/raw/_targeted_candidates.csv`, `data/raw/_targeted_checkpoint.json`, `data/raw/_scrape_checkpoint.json`
- Status verifikasi: lolos (dibaca dan dianalisis read-only; tidak ada file data yang diubah).
- Berikutnya: Menunggu keputusan orchestrator: perbaiki detektor probe dan jalankan run bertarget ke-2 dengan query yang difokuskan ke niche yang terbukti.

### 2026-12-03 | S2b: Scraper bertarget probe-then-harvest untuk video kaya spam judol
- Selesai: Mode `--mode targeted` di `scripts/01_scrape.py`: discovery dengan filter `search.list` (`order`, `videoDuration`, `eventType`), statistik video via `videos.list`, probe 1 halaman komentar per kandidat dengan skor indikator judol (`judol_probe.py`), perluasan channel terbaik via `playlistItems.list`, lalu harvest penuh video lolos ambang ke `videos.csv`/`comments_raw.csv` (append). Skor probe tercatat di `data/raw/video_probes.csv`. Keyword hanya untuk memilih video (D-006); append disetujui (D-007).
- File: `src/config.py`, `src/scraping/judol_probe.py`, `src/scraping/video_catalog.py`, `src/scraping/video_discovery.py`, `src/scraping/targeted.py`, `src/scraping/targeted_selection.py`, `src/scraping/targeted_state.py`, `scripts/01_scrape.py`, `tests/test_targeted_scraping.py`, `README.md`, `contexts/04_keputusan.md`, `contexts/05_log_sesi.md`
- Status verifikasi: sebagian. `pytest -v` 27/27 passed (termasuk end-to-end dengan service tiruan); `ruff check .` dan `ruff format --check .` lolos; `01_scrape.py --help` ok. Run live ke YouTube Data API **belum** dijalankan (menunggu orchestrator, memakai kuota).
- Berikutnya: Orchestrator menjalankan `python scripts/01_scrape.py --mode targeted`, lalu cek `video_probes.csv` (berapa video lolos ambang) sebelum lanjut S3.

### 2026-12-03 | S2: Run-1 scraping live (uji coba)
- Selesai: Orchestrator menjalankan scraper default pada 2026-12-02 (sekitar 18:32-18:33 UTC): 12 query × 5 video = 60 video, maksimal 150 komentar/video, tanpa video yang dilewati; checkpoint mencatat 1.304 unit kuota.
- File: `data/raw/videos.csv`, `data/raw/comments_raw.csv`, `data/raw/_scrape_checkpoint.json`
- Status verifikasi: sebagian (data ada; jumlah baris komentar belum dihitung; perintah persis tidak tercatat, kemungkinan `--per-query 5`).
- Berikutnya: Tambah data bertarget (S2b) karena run-1 dinilai minim komentar judol.

### 2026-11-30 | S2: Implementasi scraper YouTube Data API v3
- Selesai: Menambahkan `ScrapingConfig` dan query default 6 kategori di `src/config.py`; membangun modul modular `src/scraping/api_retry.py`, `src/scraping/video_discovery.py`, `src/scraping/youtube_client.py`, `src/scraping/collector.py`, CLI `scripts/01_scrape.py`, serta 6 unit test *mock* di `tests/test_scraping.py`.
- File: `src/config.py`, `src/scraping/api_retry.py`, `src/scraping/video_discovery.py`, `src/scraping/youtube_client.py`, `src/scraping/collector.py`, `scripts/01_scrape.py`, `tests/test_scraping.py`, `README.md`, `contexts/04_keputusan.md`, `contexts/05_log_sesi.md`
- Status verifikasi: lolos uji *mock* dan statis (`pytest -v` 12/12 passed; `ruff check .` passed; `ruff format --check .` 25 files formatted; `scripts/01_scrape.py --help` & `run_all.py --stage scrape --dry-run` ok); scraping live ke YouTube Data API belum dijalankan.
- Berikutnya: Jalankan scraping awal ke YouTube Data API v3 (perhatikan kuota `search.list` = 100 unit/call) lalu lanjut ke S3 (`notebooks/01_data_understanding.ipynb` & modul EDA).

### 2026-11-26 | S1: Setup repositori, environment, dan konfigurasi awal
- Selesai: Inisialisasi Git, pembuatan `.venv` (Python 3.14.3), instalasi & pinning 14 pustaka inti + `ruff`/`pytest`, scaffolding direktori sesuai `AGENTS.md`, pembuatan `src/config.py`, `src/utils/`, `scripts/run_all.py`, `Makefile`, `pyproject.toml`, `README.md`, `contexts/04_keputusan.md`, dan `tests/test_config.py`.
- File: `.gitignore`, `.env.example`, `requirements.txt`, `requirements-dev.txt`, `pyproject.toml`, `Makefile`, `README.md`, `src/config.py`, `src/utils/logging.py`, `src/utils/io.py`, `scripts/run_all.py`, `tests/test_config.py`, `contexts/04_keputusan.md`, `contexts/05_log_sesi.md`
- Status verifikasi: lolos (`pytest -v` 6/6 passed; `ruff check .` passed; `ruff format --check .` 18 files formatted; `scripts/run_all.py --stage all --dry-run` ok; 14 library import ok)
- Berikutnya: Lanjut ke S2 (implementasi scraper YouTube Data API v3 di `src/scraping/` dan `scripts/01_scrape.py`) setelah `.env` diisi API key & salt.
