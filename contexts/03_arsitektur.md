# Arsitektur Proyek

Isi file ini: penjelasan setiap direktori dan file, alur data antar-notebook, konvensi, lingkungan, dan cara menjalankan. Aturan perlakuan setiap lokasi ada di `AGENTS.md` bagian 3. Struktur ini hasil refactor 11 Des (D-022) dan reorganisasi contexts 17 Des (D-024).

## 1. Pohon direktori

```
EAS/
├── AGENTS.md                 # aturan agent (semua model)
├── CLAUDE.md                 # tambahan khusus Claude Code (mengimpor AGENTS.md)
├── GEMINI.md                 # tambahan khusus Antigravity
├── README.md                 # penjelasan proyek untuk manusia
├── requirements.txt          # library yang dipin (juga dipakai Streamlit Cloud)
├── .env / .env.example       # rahasia scraping / templatnya (.env tidak di-commit)
├── .gitignore                # mengabaikan isi data/, .venv, cache, rahasia
├── streamlit_app.py          # dashboard Streamlit satu halaman (tab EDA + Hasil pemodelan), hanya membaca results/tables/
├── data/                     # tidak di-commit; dibagikan lewat folder bersama tim
│   ├── raw/                  # hasil scraping asli, immutable
│   ├── arsip_scraping/       # state scraping (checkpoint, kandidat), bukan dataset
│   ├── labeled/              # antrean pelabelan + isian label tim
│   └── processed/            # turunan notebook 02 (bisa dibuat ulang)
├── notebooks/                # alur utama CRISP-DM 00–04
├── src/utils.py              # fungsi bersama: indikator heuristik, penanda teks tersamar, simpan_csv/simpan_gambar
├── scraping/                 # arsip kode scraping YouTube + TikTok
├── results/
│   ├── tables/               # semua angka hasil (CSV)
│   └── figures/              # grafik (PNG)
├── contexts/                 # memori proyek lintas model AI
│   └── prompts/              # prompt bertahap P0–P18 + arsip prompt khusus
└── docs/                     # Panduan FP resmi
    ├── laporan/              # skrip pembuat laporan DOCX, kode Mermaid + PNG diagram, tangkapan layar Streamlit, logo
    └── luaran/               # berkas yang dikumpulkan (FP-DM-C-01-*)
```

## 2. Fungsi setiap folder

| Folder/file | Isinya apa | Gunanya | Kenapa dipisah |
|---|---|---|---|
| `notebooks/` | Lima notebook `00`–`04`, satu per tahap CRISP-DM | Alur utama penelitian. Ini yang dikumpulkan sebagai kode program dan menjadi padanan setiap bab laporan | Satu notebook per tahap, sehingga satu pemilik per notebook dan urutannya sama dengan laporan |
| `data/` | Semua dataset, dari mentah sampai siap model (empat subfolder, lihat bagian 3) | Bahan baku dan hasil antara | Tidak di-commit karena berisi teks pengguna dan ukurannya besar; dibagikan lewat folder bersama |
| `src/utils.py` | `detect_signals`, `has_styled_chars`, `has_mixed_script`, `simpan_csv`, `simpan_gambar` | Dipakai bersama oleh notebook 00-04 dan arsip scraper | Aturan proyek: file `.py` hanya untuk fungsi yang dipakai ≥ 2 notebook |
| `scraping/` | Kode scraper YouTube (API) dan TikTok (Playwright) | Bukti bahwa data bisa ditelusuri ke kode (Panduan FP: semua proses harus bisa ditelusuri) | Kodenya besar (sekitar 2.800 baris) dan butuh API key/browser, jadi tidak cocok dimasukkan ke notebook. Arsip saja, tidak dijalankan ulang |
| `results/tables/` | CSV berisi semua angka hasil | Satu-satunya sumber angka untuk laporan, notebook markdown, dan Streamlit | Membuat laporan, notebook, dan Streamlit konsisten. Streamlit cukup membaca folder ini |
| `results/figures/` | Grafik PNG | Disisipkan ke laporan dan ditampilkan di Streamlit | Sama seperti di atas |
| `streamlit_app.py` | Dashboard satu halaman, tab EDA + Hasil pemodelan, chart Altair dari CSV (D-029 revisi) | Luaran wajib Panduan FP B.4 | Hanya membaca `results/`, tanpa model dan tanpa `data/` |
| `contexts/` | Memori proyek: fakta, spesifikasi, keputusan, log, panduan tim, prompt | Agar model atau agent AI mana pun langsung paham proyek saat berganti | Dipisah dari `docs/` supaya `docs/` hanya berisi hal resmi untuk pengumpulan |
| `docs/` | Panduan FP resmi + `luaran/` | Acuan penilaian dan tempat berkas yang dikumpulkan | Isinya hal resmi yang berasal dari dosen atau akan diserahkan ke dosen |
| `docs/laporan/` | `buat_laporan.py` (isi laporan, angka dibaca dari `results/tables/`), `format_docx.py` (gaya Word, penomoran heading, caption SEQ, persamaan), `render_diagram.py` + `diagram_*.mmd/.png` (Mermaid via Playwright), `perbarui_field.ps1` (update field + ekspor PDF lewat Word), `buat_luaran.py` (salin dataset/kode ke nama luaran dengan cek hash, buat `readme_luaran.docx` dan `link_streamlit.docx`), `streamlit_*.png`, `logo_upn.png` | Membuat `docs/luaran/FP-DM-C-01-REPORT.docx` secara reproducible | Laporan dibuat ulang dari skrip sehingga angka selalu sama dengan `results/`. Butuh python-docx (Python global, tidak di `requirements.txt`) |
| `docs/draft_fp_datmin.docx` | Draf laporan awal dari anggota tim | Hanya bahan pembanding (sampul, nama dosen) | Tidak dipakai lagi setelah laporan final dibuat |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | Aturan kerja agent | Dibaca otomatis oleh tool AI di awal sesi | Aturan (selalu berlaku) dipisah dari fakta (berubah-ubah) di `contexts/` |
| `README.md` | Penjelasan proyek untuk manusia | Pintu masuk bagi dosen atau anggota tim yang membuka repo | Tidak memuat istilah internal agent |
| `requirements.txt`, `.venv/` | Daftar library yang dipin / lingkungan Python lokal | Reproducibility; `requirements.txt` juga dipakai Streamlit Cloud | Library scraping dipin terpisah di `scraping/requirements.txt` agar deploy Streamlit ringan |

## 3. Kenapa data dipecah ke empat folder

Pemisahannya mengikuti **siapa yang membuat file** dan **boleh tidaknya file dibuat ulang**. Tujuannya supaya file yang tidak tergantikan tidak tertimpa kode.

| Folder | Dibuat oleh | Boleh dibuat ulang? | Isi dan perannya |
|---|---|---|---|
| `data/raw/` | Scraper (2 Des 2026) | **Tidak**, immutable | Data asli apa adanya, termasuk kolom identitas yang di-hash. Satu-satunya bukti sumber data dan menjadi luaran "dataset mentah" |
| `data/arsip_scraping/` | Scraper | Tidak (arsip) | File state agar scraper bisa melanjutkan (checkpoint, kandidat video). Bukan dataset, jadi dipisah agar `raw/` hanya berisi data |
| `data/labeled/` | Notebook 02 (antrean, file diskusi) **dan manusia** (label, isian diskusi) | Antrean boleh dibuat ulang; **file `label_*.csv` dan file diskusi yang sudah diisi tim tidak** | Satu-satunya tempat kerja manusia. Dipisah dari `processed/` agar menjalankan ulang notebook tidak pernah menimpa hasil pelabelan |
| `data/processed/` | Notebook 02 | **Ya**, kapan saja | Turunan kode: dataset bersih, berlabel, train, dan test. Bisa dihapus dan dibuat ulang dari `raw/` + `labeled/` dengan seed 42 |

Perjalanan sebuah komentar:

```
data/raw/yt_comments_raw.csv / tt_comments_raw.csv
  → (02 A: gabung, buang kosong, dedup) data/processed/dataset_bersih.csv
  → (02 A: acak, bagi tiga) data/labeled/antrean_*.csv
  → (tim: manual + Gemini + periksa ulang) data/labeled/label_*.csv
  → (02 B/C: kappa, keputusan overlap, pembahasan `ragu`, gabung label, buang `buang`) data/processed/dataset_berlabel.csv
  → (02 C: split 80:20) data/processed/train.csv + test.csv
  → (03, 04) results/
```

## 4. Rincian file per lokasi

### `data/raw/`

| File | Isi |
|---|---|
| `yt_comments_raw.csv` | 11.094 komentar YouTube, 13 kolom (termasuk `author_hash`, `channel_id` yang tidak pernah dibawa ke dataset) |
| `yt_videos.csv` | 82 video YouTube beserta `query` dan `category` |
| `yt_video_probes.csv` | Hasil pemeriksaan video saat scraping bertarget |
| `tt_comments_raw.csv` | 3.503 komentar TikTok, 14 kolom (3.227 scraper proyek + 276 scraper rekan) |
| `tt_videos.csv` | 44 video TikTok beserta `source` (baris rekan berawalan `rekan:`) dan `video_category` |
| `tt_video_probes.csv` | Hasil pemeriksaan video TikTok |

### `data/arsip_scraping/`

`yt_scrape_checkpoint.json`, `yt_targeted_candidates.csv`, `yt_targeted_checkpoint.json`, `tt_candidates.csv`, dan `tt_scrape_checkpoint.json`. Isinya file state agar scraper bisa melanjutkan, bukan dataset.

### `data/labeled/`

| File | Dibuat oleh | Isi |
|---|---|---|
| `antrean_overlap.csv` | Notebook 02 A | 150 komentar untuk kappa (75 berindikator, 75 tidak) |
| `antrean_{hafidz,fajar,fawwaz}.csv` | Notebook 02 A | Antrean acak per pelabel, porsi platform sama |
| `label_{hafidz,fajar,fawwaz}.csv` | Tiga anotator (manual, lalu dibantu Gemini dan diperiksa ulang) | Antrean yang sudah diisi kolom `label` dan `catatan` |
| `label_overlap_fajar.csv`, `label_overlap_fawwaz.csv` | Fajar, Fawwaz (manual penuh) | Isian overlap terpisah untuk kappa |
| `ketidaksepakatan_overlap.csv` | Notebook 02 B (dibuat sekali), lalu `label_final` diisi tim | Komentar overlap yang beda label (`comment_id, platform, text_original, label_fajar, label_fawwaz, label_final` kosong), bahan diskusi |
| `label_overlap_final.csv` | Notebook 02 B, disalin dari `label_final` di `ketidaksepakatan_overlap.csv` | Kolom `comment_id, label_final`, hanya untuk baris yang tidak disepakati |
| `ragu_untuk_dibahas.csv` | Notebook 02 C (dibuat sekali), lalu diisi tim | Semua komentar `ragu` dari antrean + overlap (`comment_id, platform, text_original, pelabel, catatan, label_final`) |
| `ragu_untuk_dibahas_answered.csv` | Tim (17 Des), salinan `ragu_untuk_dibahas.csv` dengan `label_final` terisi | Keputusan 177 komentar `ragu`; dibaca notebook 02 C, tidak pernah ditulis kode |

Kolom antrean dan label: `urutan, comment_id, platform, text_original, label, catatan`. Nilai `label` yang dipakai: `judol`, `umum`, `buang`, `ragu`.

### `data/processed/`

| File | Dibuat oleh | Isi |
|---|---|---|
| `dataset_bersih.csv` | Notebook 02 A | 13.162 komentar unik, kolom `comment_id, platform, video_id, kueri_sumber, is_reply, published_at, text_original` |
| `dataset_berlabel.csv` | Notebook 02 C (P5) | Dataset bersih + `label` (judol/umum) + `pelabel` (hafidz/fajar/fawwaz/overlap, keterangan asal, bukan fitur), tanpa `buang`; 11.187 baris |
| `train.csv`, `test.csv` | Notebook 02 C (P5) | Split 80:20 stratified label + platform, seed 42; 8.949 / 2.238 baris |

### `notebooks/`

| Notebook | Tahap CRISP-DM | Pemilik | Status |
|---|---|---|---|
| `00_scraping.ipynb` | Data collection (arsip) | Hafidz | Selesai; `JALANKAN_SCRAPING = False` |
| `01_data_understanding.ipynb` | Business + Data Understanding | Fajar | Selesai (Business Understanding, A mentah, B berlabel 2×2) |
| `02_data_preparation.ipynb` | Data Preparation | Hafidz | Selesai (A, B kappa, C gabung label + split) |
| `03_modeling.ipynb` | Modeling | Hafidz | Selesai (Dummy, S1–S5 CV, keputusan lanjutan, test sekali) |
| `04_evaluation.ipynb` | Evaluation | Fawwaz | Selesai (A error analysis OOF, B perbandingan akhir) |

### `src/utils.py`

Konstanta dan fungsi indikator heuristik judol: `KEYWORDS`, tabel leetspeak, tabel huruf mirip Sirilik/Yunani, `BRAND_PATTERN`, dan rentang Unicode matematika. Fungsi utamanya `detect_signals(text) -> dict` dengan kunci `keyword_hit`, `brand_hit`, `math_alnum`, `styled_digit`, dan `flagged` (keyword OR brand OR styled_digit). Hasilnya identik dengan `judol_probe` lama pada 14.597 komentar. **Ini indikator, bukan label.**

Penanda teks tersamar:
- `has_styled_chars`: huruf/angka matematika atau lebar penuh;
- `has_mixed_script`: kata yang mencampur Latin dengan Sirilik/Yunani.

`normalisasi_teks` (dipindah dari notebook 03 pada 2026-12-17 karena juga dipakai notebook 04): NFKC, huruf kecil, lalu gabung huruf tunggal berspasi. Dipakai sebagai `preprocessor` S5.

Fungsi simpan (ditambahkan 2026-12-17 atas permintaan pengguna): `simpan_csv(data, path, **opsi)` dan `simpan_gambar(fig, path)`. Keduanya menyimpan file lalu mencetak `Tersimpan: <path relatif> (n baris)`. Semua penulisan CSV dan grafik di notebook 00-04 memakai keduanya. File isian tim yang sudah ada mencetak "Sudah ada (isian tim), tidak ditimpa".

### `scraping/`

Arsip kode yang menghasilkan `data/raw/`. Tidak dijalankan ulang.
- `README.md`, `requirements.txt` (pandas, python-dotenv, playwright, google-api-python-client), dan `file_io.py` (helper baca-tulis + logger).
- `youtube/`:
  - direkonstruksi dari log sesi (D-021): `pengaturan.py`, `jalankan_scraping.py` (mode all/discover/comments/targeted), `api_retry.py`, `youtube_client.py`, `video_discovery.py`, `video_catalog.py`, `collector.py`, `targeted.py`, `targeted_selection.py`, dan `targeted_state.py`;
  - `judol_probe.py` versi lama sengaja disimpan.
- `tiktok/`: `pengaturan.py`, `jalankan_scraping.py` (mode all/discover/comments), `privacy.py`, `probe_video.py`, `scrape_state.py`, `tiktok_browser.py`, `tiktok_collector.py`, dan `tiktok_parsing.py`.
- Cara menjalankan dari root: `python -m scraping.youtube.jalankan_scraping` dan `python -m scraping.tiktok.jalankan_scraping`.
- Scraper butuh `AUTHOR_HASH_SALT` (dan `YOUTUBE_API_KEY` untuk YouTube); tanpa itu akan berhenti dengan `ValueError`.
- Jika dijalankan, scraper **menulis ulang seluruh file** di `data/raw/`.

### `results/`

| File | Dibuat oleh | Isi |
|---|---|---|
| `tables/ringkasan_data_mentah.csv` | 00 | Baris, kolom, video, dan tanggal per platform |
| `tables/asal_data_mentah.csv` | 00 | Komentar per mode scraper |
| `tables/eda_mentah.csv` | 01 A | 25 metrik per platform (indikator ditandai "bukan label") |
| `tables/eda_kategori_video.csv` | 01 A | Video, komentar, dan porsi indikator per kategori video |
| `tables/log_cleaning.csv` | 02 A | Baris sebelum/sesudah per langkah per platform |
| `tables/ringkasan_antrean.csv` | 02 A | Ukuran antrean per pelabel per platform |
| `tables/kappa.csv` | 02 B | Kappa semua kategori dan biner (`jenis, n, kappa, persen_setuju, tafsir`) |
| `tables/kappa_silang.csv` | 02 B | Tabel silang label Fajar × Fawwaz |
| `tables/keputusan_overlap.csv` | 02 B | Jumlah keputusan final per pasangan label overlap |
| `tables/ringkasan_ragu.csv` | 02 C | Jumlah komentar `ragu` per pelabel per platform |
| `tables/keputusan_ragu.csv` | 02 C | Keputusan pembahasan `ragu` per pelabel (judol/umum/buang) |
| `tables/distribusi_split.csv` | 02 C | Judol/umum per split × platform, persen judol, rasio umum per judol |
| `tables/eda_2x2.csv` | 01 B | Per kelompok platform × label: komentar, persen, duplikat dibuang (label wakil), panjang median, porsi tersamar, porsi mention, video, porsi top-10 video |
| `tables/eda_berlabel_platform.csv` | 01 B | Per platform + gabungan: imbalance, buang, ragu, presisi/recall indikator (bukan label), porsi judol tersamar di train (dasar S5) |
| `tables/kualitas_data_mentah.csv` | 01 A | Jumlah dan persen nilai kosong per kolom pada data mentah YouTube dan TikTok |
| `tables/top_ngram_kelas.csv` | 01 B | 15 unigram/bigram teratas (document frequency) kelas `judol` dan `umum` pada `train.csv` |
| `figures/01_distribusi_2x2.png`, `01_top_ngram_kelas.png` | 01 B | Porsi judol per platform + gabungan, dan 15 kata/frasa teratas per kelas |
| `tables/fold_cv.csv` | 03 | Isi 5 fold CV (judol per fold validasi/latih per platform) |
| `tables/hasil_skenario.csv` | 03 | Satu baris per skenario: id, deskripsi, pembanding, faktor, `cv_<metrik>_mean/std`, `test_<metrik>` (kosong sampai test dibuka). Metrik: f1_judol, recall_judol, precision_judol, pr_auc, macro_f1, accuracy |
| `tables/oof_<id>.csv` | 03 | Prediksi out-of-fold train (`comment_id, platform, label, pred, skor`); sudah ada `oof_dummy.csv` |
| `tables/recall_terdampak_normalisasi.csv` | 03 (S5) | Recall judol OOF S2 vs S5 pada komentar yang berubah oleh normalisasi |
| `tables/error_analysis_<id>.csv` | 04 A | Per FN/FP × pola (tiktok, tersamar, ada_mention, ada_angka, pendek): n, porsi di kesalahan, porsi di pembanding; s1–s5 |
| `figures/01_panjang_teks.png`, `01_konsentrasi_video.png`, `01_indikator_kategori.png` | 01 A | Grafik EDA mentah |

File hasil evaluasi akhir (dibuat 17 Des):

| File | Notebook | Isi |
|---|---|---|
| `tables/cm_<id>.csv` | 03 | Confusion matrix test (aktual_judol/umum × prediksi_judol/umum) |
| `tables/prediksi_test_<id>.csv` | 03 | Prediksi test (`comment_id, platform, label, pred, skor`) |
| `tables/error_analysis_test_<id>.csv` | 04 B | Error analysis test, format sama dengan OOF |
| `tables/metrik_per_platform.csv` | 04 B | Per skenario × platform: komentar, judol, F1/recall/precision judol test |
| `tables/kebocoran_templat.csv` | 04 B | Judol test bertemplat lama vs baru, F1 per subset |
| `tables/fold_per_video.csv` | 04 B | Isi fold StratifiedGroupKFold per video (judol per fold, per platform) |
| `tables/cv_per_video.csv` | 04 B | S2 dan S5: metrik CV acak vs CV per video (mean, std, selisih) |
| `tables/cv_per_video_platform.csv` | 04 B | F1 judol out-of-fold acak vs per video, per platform |
| `tables/fitur_terpenting_s5.csv` | 04 B | 15 fitur pendorong `judol` (bobot positif) dan 15 fitur pendorong `umum` (bobot negatif) dari Logistic Regression S5 pada `train.csv` |
| `figures/04_f1_skenario.png`, `04_confusion_matrix.png`, `04_fitur_terpenting_s5.png` | 04 B | F1 CV ± std + test, heatmap confusion matrix test, dan bobot kata terpenting S5 |

### `contexts/` dan `docs/`

Daftar file `contexts/` ada di `AGENTS.md` bagian 8. `docs/` hanya berisi Panduan FP resmi dan subfolder `luaran/` untuk berkas yang dikumpulkan.

## 5. Alur data antar-notebook

| Langkah | Membaca | Menulis |
|---|---|---|
| 00 | `data/raw/` | `results/tables/ringkasan_data_mentah.csv`, `asal_data_mentah.csv` |
| 02 A | `data/raw/` | `data/processed/dataset_bersih.csv`, `data/labeled/antrean_*.csv`, `results/tables/log_cleaning.csv`, `ringkasan_antrean.csv` |
| Pelabelan (tiga anotator, dibantu Gemini, diperiksa ulang) | `data/labeled/antrean_*.csv` | `data/labeled/label_*.csv` |
| 02 B (kappa, P4) | `label_overlap_*.csv` | `results/tables/kappa.csv` |
| 02 C (P5) | `dataset_bersih.csv`, `label_*.csv`, `label_overlap_final.csv`, `ragu_untuk_dibahas_answered.csv` | `data/processed/dataset_berlabel.csv`, `train.csv`, `test.csv`, baris tambahan di `log_cleaning.csv` |
| 01 A | `data/raw/` | `results/tables/eda_mentah.csv`, `eda_kategori_video.csv`, `results/figures/01_*.png` |
| 01 B (P6) | `dataset_berlabel.csv`, `train.csv`, `results/tables/log_cleaning.csv`, `ringkasan_ragu.csv` | `results/tables/eda_2x2.csv`, `eda_berlabel_platform.csv`, `results/figures/01_distribusi_2x2.png` |
| 03 | `train.csv`, `test.csv` | `fold_cv.csv`, `hasil_skenario.csv`, `cm_<id>.csv`, `oof_<id>.csv`, `prediksi_test_<id>.csv` |
| 04 | `results/tables/`, `train.csv`, `test.csv` | `error_analysis_<id>.csv`, `metrik_per_platform.csv`, `kebocoran_templat.csv`, `fold_per_video.csv`, `cv_per_video*.csv`, `results/figures/04_*.png` |
| `streamlit_app.py` | `results/tables/` | Tidak menulis apa pun |

## 6. Urutan pengerjaan

Urutan kerja mengikuti CRISP-DM. Kolom "Langkah" merujuk prompt di `prompts/prompts_crispdm.md`. Status terkini ada di `00_INDEX.md`.

| No | Tahap CRISP-DM | Langkah | Notebook/bagian | Pemilik | Butuh |
|---|---|---|---|---|---|
| 1 | Data collection | Scraping (selesai 2 Des) | `00_scraping` + `scraping/` | Hafidz | – |
| 2 | Business Understanding | P1 | `01` awal | Fajar (dikerjakan AI) | – |
| 3 | Data Understanding (mentah) | P2 | `01` A | Fajar (dikerjakan AI) | `data/raw/` |
| 4 | Data Preparation | P3: gabung, dedup, antrean | `02` A | Hafidz | `data/raw/` |
| 5 | Data Preparation | Pelabelan tim | di luar notebook | Semua | antrean |
| 6 | Data Preparation | P4: kappa + diskusi overlap | `02` B | Hafidz (penengah) | label overlap |
| 7 | Data Preparation | P5: gabung label, split | `02` C | Hafidz | `label_overlap_final.csv` |
| 8 | Data Understanding (berlabel) | P6: EDA 2×2 | `01` B | Fajar | `train.csv` |
| 9 | Modeling | P7: fungsi evaluasi + Dummy | `03` | Hafidz | `train.csv` (kerangka bisa lebih dulu) |
| 10 | Modeling | P8–P10: S1, S2, S3 (CV) | `03` | Hafidz | P7 |
| 11 | Evaluation (train) | P11: error analysis out-of-fold | `04` A | Fawwaz | `oof_<id>.csv` |
| 12 | Modeling | P12: memilih skenario lanjutan | `03` | Semua | P11 |
| 13 | Modeling | P13 S4, P14 S5 (bersyarat) | `03` | Hafidz | P12 |
| 14 | Evaluation | P15: buka test sekali | `03` akhir | Hafidz | daftar skenario dikunci |
| 15 | Evaluation | P16: perbandingan, CM, per platform, kebocoran templat | `04` B | Fawwaz | P15 |
| 16 | Deployment | P17: Streamlit + deploy | `streamlit_app.py` | Fajar | `results/` |
| 17 | Laporan | P18: laporan, luaran, QA | `docs/luaran/` | Fawwaz + semua | semua |

Urutan menjalankan ulang notebook (Restart & Run All) setelah label tersedia: 00 → 02 → 01 → 03 → 04. Notebook 01 dijalankan setelah 02, karena bagian B membaca `train.csv`.

## 7. Lingkungan

- Python 3.14.3 di `.venv/`.
- Library yang dipin di `requirements.txt`:
  - pandas 3.1.1, numpy 2.5.5, scikit-learn 1.9.1, imbalanced-learn 0.14.2;
  - matplotlib 3.11.2, seaborn 0.13.2, streamlit 1.67.0;
  - notebook 7.6.6, ipykernel 7.4.0, nbconvert 7.18.0.
- Library scraping (`google-api-python-client`, `playwright`, `python-dotenv`) dipin terpisah di `scraping/requirements.txt`.
- Menjalankan notebook: `.venv/Scripts/jupyter.exe nbconvert --to notebook --execute --inplace notebooks/<nama>.ipynb`.
- Sistem operasinya Windows. Konsol memakai cp1252, jadi set `PYTHONIOENCODING=utf-8` saat mencetak teks komentar.

## 8. Konvensi penamaan

- `snake_case` berbahasa Indonesia; ID skenario huruf kecil (`s1`…`s5`).
- Grafik diberi awalan nomor notebook.
- File label `label_<nama>.csv`; overlap `label_overlap_<nama>.csv` dan `label_overlap_final.csv`.
- Luaran memakai pola `FP-DM-C-01-<JENIS>[-<n>]`, disimpan di `docs/luaran/`.
- File context bernomor `NN_nama.md`. Prompt disimpan di `contexts/prompts/`.
