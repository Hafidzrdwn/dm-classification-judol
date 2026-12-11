# TODO: Notebook, Kode, dan Lingkungan

Dokumen ini adalah daftar pekerjaan, bukan hasil. Belum ada yang dijalankan. Tugas revisi dokumen 11 Des sengaja **tidak** mengubah notebook, data, kode, atau `prompt/`. Semua perubahan di bawah dikerjakan lewat `prompt/prompt_refactor_arsitektur_sederhana.md` dan prompt di `docs/PROMPTS.md`.

## 1. Notebook yang harus dibuat

Saat ini `notebooks/` masih kosong.

| Notebook | Pemilik | Isi | Prompt |
|---|---|---|---|
| `00_scraping.ipynb` | Hafidz | Arsip proses scraping: ringkasan cara kerja, sumber, dan tanggal. **Tidak dijalankan ulang** (data dibekukan, D-016). Cukup markdown + kode arsip dengan flag `JALANKAN_SCRAPING = False` | refactor |
| `01_data_understanding.ipynb` | Fajar | Business understanding (P1); A: EDA data mentah per platform (P2); B: EDA berlabel 2×2 (P6) | P1, P2, P6 |
| `02_data_preparation.ipynb` | Hafidz | A: gabung, cleaning, dedup, antrean (P3); B: kappa (P4); C: gabung label, cutoff, split (P5) | P3, P4, P5 |
| `03_modeling.ipynb` | Hafidz | Kerangka evaluasi + Dummy (P7); S1–S5 (P8–P10, P13, P14); gerbang (P12); test sekali (P15) | P7–P15 |
| `04_evaluation.ipynb` | Fawwaz | A: error analysis out-of-fold per skenario (P11); B: perbandingan, CM, error analysis test, per platform, kebocoran templat (P16) | P11, P16 |
| `streamlit_app.py` | Fajar | Visualisasi EDA + hasil akhir, hanya membaca `results/` (D-018); deploy ke Streamlit Community Cloud | P17 |

## 2. Ketidaksesuaian kode lama dengan spesifikasi baru

Semua ditangani saat refactor. **Jangan diperbaiki satu per satu** sebelum refactor.

| Lokasi | Masalah | Tindakan saat refactor |
|---|---|---|
| `src/config.py:9` | `TARGET_LABELS = ("judol", "spam_lain", "normal")`, masih 3 kelas | Label biner `judol`/`umum` (+ status `buang`/`ragu`) ditulis di sel awal notebook |
| `src/config.py:13` | `PRIMARY_METRICS = ("f1_macro", "recall_judol")` | Metrik utama F1 judol (spesifikasi §5.5) |
| `src/config.py:72`, `:137–138` | `cluster_id`, `cv_folds`, `scoring = "f1_macro"` (rancangan StratifiedGroupKFold lama) | Dihapus; CV mengikuti spesifikasi §5.2 |
| `scripts/run_all.py:21–24`, `Makefile:12–18` | Merujuk `02_labeling.py`, `03_prepare.py`, `04_train.py`, `05_evaluate.py`, yang tidak ada | Diganti urutan notebook di README |
| `src/labeling/`, `src/preprocessing/`, `src/modeling/`, `src/evaluation/`, `app/`, `models/`, `reports/` | Paket/folder kosong dari rancangan lama | Dihapus atau diganti `results/` dan `streamlit_app.py` (butuh persetujuan orchestrator karena menghapus) |
| `src/scraping/`, `src/config.py`, `src/utils/io.py`, `scripts/01_scrape.py` | Panduan FP: semua proses di laporan, **termasuk pengumpulan data**, harus bisa ditelusuri ke kode yang dikumpulkan | Saat refactor, kode scraping tetap ada di luaran, baik di dalam `00_scraping.ipynb` maupun sebagai file yang disebut di READ-ME. Jangan dihapus tanpa pengganti |
| `src/scraping/judol_probe.py` | Dipakai di 01 (EDA indikator) dan 02 (sampel overlap), tetapi bergantung pada `src.config.PROBE` | Kandidat `src/utils.py` (dipakai ≥ 2 notebook): fungsi `detect_signals` + konstanta pola yang dibutuhkan |
| `tests/` | Menguji kode scraping/konfigurasi lama | Diarsipkan bersama kode scraping atau disesuaikan, mengikuti keputusan refactor |

## 3. Lingkungan

Dicek 11 Des pada `.venv`: `scikit-learn`, `pandas`, `matplotlib`, dan `seaborn` sudah ada. `imblearn`, `jupyter`, `notebook`, `ipykernel`, dan `nbconvert` **belum** ada.

- [ ] Pasang `imbalanced-learn` (dibutuhkan S3, Pipeline dengan SMOTE). Pastikan versinya kompatibel dengan `scikit-learn==1.9.1`, lalu pin di `requirements.txt`.
- [ ] Pasang `jupyter` (atau `notebook`) + `ipykernel` + `nbconvert` untuk Restart & Run All dan verifikasi `jupyter nbconvert --execute`. Pin di `requirements.txt` atau `requirements-dev.txt`.
- [ ] Tinjau library yang tidak lagi dipakai (`rapidfuzz`, `datasketch`, `shap`, `plotly`, `joblib`, `streamlit`). Buang dari `requirements.txt` hanya dengan persetujuan. `streamlit` tetap dipakai (wajib, D-018). `requirements.txt` juga dipakai Streamlit Community Cloud saat deploy, jadi isinya harus bisa dipasang di Linux.
- [ ] Git diurus orchestrator sendiri (add/commit/push); AI hanya mengusulkan commit message. Deploy Streamlit butuh repo GitHub yang memuat `results/`, `streamlit_app.py`, dan `requirements.txt`.

## 4. Data dan berbagi file

- [ ] **`.gitignore` mengabaikan `data/raw/*`, `data/labeled/*`, `data/processed/*`, dan `data/archive/`.** Akibatnya:
  - `git mv` untuk data mentah di prompt refactor tidak berlaku, karena filenya tidak dilacak git. Cukup pindahkan biasa dan catat di PROGRESS.
  - File antrean dan label **tidak tersebar lewat git**. Gunakan folder bersama (mis. Google Drive). Lihat `PANDUAN_TIM.md` §5.
- [ ] **`.gitignore` juga mengabaikan `prompt/*`.** Prompt refactor tidak ikut ke repo. Jika anggota lain butuh, bagikan terpisah atau keluarkan dari ignore.
- [ ] Pindahkan data mentah ke `data/raw/` (kedalaman maksimal 2 tingkat, isi tidak diubah). Usulan nama:
  - `yt_comments_raw.csv`, `yt_videos.csv` ← `data/archive/youtube/`
  - `tt_comments_raw.csv`, `tt_videos.csv` ← `data/raw/comments_raw.csv`, `videos.csv` (sudah memuat data rekan, D-019)
  - File state scraping (`_candidates.csv`, `_scrape_checkpoint.json`, `video_probes.csv`) ikut diarsipkan sebagai jejak audit, bukan input notebook.
- [ ] Pemetaan kolom `kueri_sumber`: YouTube → `videos.query`, TikTok → `videos.source` (baris rekan: `rekan:search:<query>`).
- [x] Data rekan tim digabung ke file TikTok, dan folder `judol-classification-dm/` dihapus (11 Des, D-019).

## 5. Luaran pengumpulan (Panduan FP)

- [x] Kelas C, kelompok 01, sehingga semua nama berawalan `FP-DM-C-01-` (dari `..\FP_DM\src\modus\config.py`).
- [x] Bentuk dataset: file per platform apa adanya, `DATASET-1..4` + file label (spesifikasi §10.3, D-020). Salinan bernama luaran dibuat saat P18.
- [ ] READ-ME luaran, ditulis Fawwaz pada Rabu 16 Des. Isinya: daftar setiap `KODEPROGRAM-<n>`, isinya, urutan menjalankan, dan pemetaan nama file luaran ke path di kode.
- [ ] Notebook tetap bisa dijalankan setelah diganti nama. Path input ditulis di sel awal; jangan ada notebook yang meng-import notebook lain.
- [ ] `LINKSTREAMLIT.pdf` berisi link yang sudah dites dari browser lain.

## 6. Dokumen yang perlu disinkronkan setelah refactor

- [ ] `README.md`: bagian "Struktur saat ini" diganti struktur hasil refactor.
- [ ] `AGENTS.md` §4: hapus catatan "sebelum refactor".
- [ ] `docs/PROGRESS.md`: entri refactor.
