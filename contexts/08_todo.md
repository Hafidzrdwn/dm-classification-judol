# TODO: Notebook, Kode, dan Lingkungan

Dokumen ini berisi daftar pekerjaan, bukan hasil. Refactor arsitektur sudah selesai pada 11 Des (D-022): struktur folder, arsip scraping, lingkungan, dan kerangka notebook sudah siap. Pekerjaan berikutnya mengikuti prompt di `contexts/prompts/prompts_crispdm.md`.

## 1. Notebook

Kelima notebook sudah ada dan lolos `jupyter nbconvert --execute`. Notebook 01–04 masih berupa kerangka berisi heading dan TODO per prompt.

| Notebook | Pemilik | Isi | Status | Prompt |
|---|---|---|---|---|
| `00_scraping.ipynb` | Hafidz | Arsip proses scraping: metode, pengaturan, ringkasan file mentah. `JALANKAN_SCRAPING = False` | Selesai | refactor |
| `01_data_understanding.ipynb` | Fajar | Business understanding (P1); A: EDA data mentah per platform (P2); B: EDA berlabel 2×2 (P6) | Selesai: P1, A, B (dikerjakan Hafidz/AI karena Fajar melabeli) | P1, P2, P6 |
| `02_data_preparation.ipynb` | Hafidz | A: gabung, cleaning, dedup, antrean (P3); B: kappa (P4); C: gabung label, cutoff, split (P5) | Selesai (A, B, C); lolos Run All 17 Des | P3, P4, P5 |
| `03_modeling.ipynb` | Hafidz | Kerangka evaluasi + Dummy (P7); S1–S5 (P8–P10, P13, P14); gerbang (P12); test sekali (P15) | Selesai 17 Des (test dibuka sekali ±14.40) | P7–P15 |
| `04_evaluation.ipynb` | Fawwaz | A: error analysis out-of-fold per skenario (P11); B: perbandingan, CM, error analysis test, per platform, kebocoran templat (P16) | Selesai 17 Des | P11, P16 |
| `streamlit_app.py` | Fajar | Visualisasi EDA + hasil akhir, hanya membaca `results/` (D-018); deploy ke Streamlit Community Cloud | Dashboard direvisi dan lolos uji lokal 17 Des (AppTest + screenshot browser); **deploy menunggu pengguna** | P17 |

## 2. Kode

- [x] Kode lama yang tidak sesuai spesifikasi sudah dihapus: `src/config.py` (3 kelas, `f1_macro`, grid tuning), `scripts/run_all.py`, `Makefile`, paket kosong, `tests/`, `app/`, `models/`, `reports/`. Semuanya masih tersimpan di riwayat branch `main`.
- [x] `src/utils.py` berisi `detect_signals`. Hasilnya identik dengan `judol_probe` lama pada seluruh 14.597 komentar mentah.
- [x] Kode scraping YouTube + TikTok diarsipkan di `scraping/`. Kode YouTube direkonstruksi dari log sesi (D-021).
- [ ] Fungsi bersama lain (misalnya normalisasi dedup atau normalisasi templat) baru dipindah ke `src/utils.py` jika memang dipakai ≥ 2 notebook saat P2/P3/P16 dikerjakan.

## 3. Lingkungan

- [x] `imbalanced-learn==0.14.2`, `notebook`, `ipykernel`, dan `nbconvert` sudah terpasang dan terpin di `requirements.txt`. Kompatibilitasnya dengan `scikit-learn==1.9.1` (Python 3.14) sudah dicek lewat `pip check` dan import `SMOTE` + `imblearn.pipeline.Pipeline`.
- [x] Library yang tidak dipakai sudah dibuang: `emoji`, `plotly`, `joblib`, `rapidfuzz`, `datasketch`, `shap`. `python-dotenv` dan `playwright` pindah ke `scraping/requirements.txt`.
- [ ] `requirements.txt` juga dipakai Streamlit Community Cloud saat deploy. Saat P17, pastikan versi Python di Cloud mendukung pin yang ada (pandas 3.x butuh Python ≥ 3.11).
- [ ] Git diurus orchestrator sendiri (add/commit/push); AI hanya mengusulkan commit message. Deploy Streamlit butuh repo GitHub yang memuat `results/`, `streamlit_app.py`, dan `requirements.txt`.

## 4. Data dan berbagi file

- [x] Data mentah ada di `data/raw/` dengan awalan `yt_`/`tt_`, isinya byte-identik (hash diverifikasi). File state scraping dipindah ke `data/arsip_scraping/`.
- [ ] **`.gitignore` mengabaikan isi `data/`.** File data, antrean, dan label **tidak tersebar lewat git**, jadi gunakan folder bersama (misalnya Google Drive, lihat `07_panduan_tim.md` §5). Setiap anggota menaruh file mentah dengan nama yang sama di `data/raw/`.
- [x] Folder `prompt/` dipindah ke `contexts/prompts/` dan dikeluarkan dari `.gitignore` (17 Des, D-024).
- [x] Pemetaan kolom `kueri_sumber`: YouTube → `yt_videos.query`, TikTok → `tt_videos.source` (baris rekan: `rekan:search:<query>`). Selesai di P3.
- [x] Pelabelan selesai 17 Des (manual + dibantu LLM, D-023). Semua `label_*.csv` ada di `data/labeled/`. Nama file overlap Fajar sudah dirapikan pengguna (tanpa spasi).
- [x] Data rekan tim digabung ke file TikTok, dan folder `judol-classification-dm/` dihapus (11 Des, D-019).

## 5. Luaran pengumpulan (Panduan FP)

- [x] Kelas C, kelompok 01, sehingga semua nama berawalan `FP-DM-C-01-` (dari `..\FP_DM\src\modus\config.py`).
- [x] Bentuk dataset: file per platform apa adanya, `DATASET-1..4` + file label (spesifikasi §10.3, D-020). Salinan bernama luaran dibuat 17 Des: `DATASET-1..11` (D-033).
- [x] READ-ME luaran `FP-DM-C-01-READ-ME.pdf` dibuat agent atas pilihan pengguna, 17 Des (sebelumnya dijadwalkan Fawwaz). Isinya:
  - daftar setiap `KODEPROGRAM-<n>` beserta isinya;
  - urutan menjalankan;
  - pemetaan nama file luaran ke path di kode, termasuk `src/utils.py` dan arsip `scraping/`.
- [ ] Notebook tetap bisa dijalankan setelah diganti nama. Path input ditulis di sel awal; jangan ada notebook yang meng-import notebook lain.
- [x] `LINKSTREAMLIT.pdf` dibuat (17 Des) dengan https://dm-classification-judol.streamlit.app/
- [ ] Link Streamlit dites dari jendela penyamaran (cek dari alat otomatis dialihkan ke halaman auth Streamlit).
- [x] Laporan DOCX `docs/luaran/FP-DM-C-01-REPORT.docx` dibuat dari `docs/laporan/buat_laporan.py` (17 Des, D-032).
- [x] `FP-DM-C-01-REPORT.pdf` diekspor 17 Des (45 halaman).
- [ ] Tim membaca ulang laporan; jika DOCX diubah, ekspor ulang PDF (Word: Simpan Sebagai PDF, atau `docs/laporan/perbarui_field.ps1`).
