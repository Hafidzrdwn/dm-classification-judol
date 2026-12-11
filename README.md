# Klasifikasi Komentar Judi Online (Judol) pada YouTube dan TikTok Berbahasa Indonesia: Studi Ketidakseimbangan Kelas

Final Project Data Mining. Proyek ini mengklasifikasikan komentar **biner `judol` vs `umum`** dari YouTube dan TikTok, yang digabung menjadi satu dataset (`platform` hanya metadata).

Fokusnya bukan skor tertinggi. Proyek ini meneliti:
- seberapa besar ketidakseimbangan kelas memengaruhi deteksi judol;
- penanganan mana yang efektif (pembobotan kelas vs SMOTE);
- apakah pilihan algoritma berpengaruh.

Pendekatannya CRISP-DM di Jupyter Notebook lokal: TF-IDF kata (1–2 gram), Logistic Regression dan LinearSVC, metrik utama F1 kelas judol. Tenggat: Kamis, 17 Desember 2026.

## Dokumen

| File | Isi |
|---|---|
| `docs/Panduan Final Project Data Mining [UPDATED].pdf` | Panduan resmi FP: luaran wajib, penamaan, matriks penilaian |
| `docs/Blueprint_Proyek.md` | **Spesifikasi teknis** (sumber kebenaran): kasus, RQ, data, aturan teknis, kartu skenario S1–S5, gerbang, metrik, struktur |
| `AGENTS.md` | Aturan kerja AI programmer |
| `docs/PANDUAN_TIM.md` | Peran, jadwal 11–17 Des, titik sinkronisasi, panduan pelabelan |
| `docs/PROMPTS.md` | Prompt bertahap P0–P18 dengan kriteria selesai |
| `docs/TEMPLATE_TEMUAN.md` | Templat temuan per skenario dan rangkuman RQ |
| `docs/TODO_NOTEBOOK.md` | Notebook yang harus dibuat, ketidaksesuaian kode lama, lingkungan |
| `docs/DECISIONS.md` | Keputusan dan alasannya (yang berlaku: D-012–D-020) |
| `docs/PROGRESS.md` | Log kemajuan |

## Data

Data dibekukan pada scraping 2 Desember 2026 dan tidak ada scraping tambahan.

| Sumber | Lokasi sekarang | Baris mentah |
|---|---|---|
| YouTube (API resmi) | `data/archive/youtube/comments_raw.csv` | 11.094 |
| TikTok (Playwright, query jargon; termasuk 276 komentar dari scraper rekan tim, D-019) | `data/raw/comments_raw.csv` | 3.503 |

- Data YouTube akan dipindah ke `data/raw/` saat refactor; isinya tidak diubah.
- Identitas akun hanya disimpan sebagai hash bersalt, dan dataset gabungan tidak membawa kolom identitas.
- Folder `data/` tidak masuk git, sehingga file label dibagikan lewat folder bersama.

## Struktur

**Target** (dibuat lewat `prompt/prompt_refactor_arsitektur_sederhana.md`):

```
data/raw/ · data/labeled/ · data/processed/
notebooks/00_scraping · 01_data_understanding · 02_data_preparation · 03_modeling · 04_evaluation
streamlit_app.py · src/utils.py (opsional) · results/tables/ · results/figures/ · docs/
```

**Saat ini (sebelum refactor):**
- `src/scraping/`, `scripts/01_scrape.py`, `tests/`, dan `Makefile` adalah arsip kode pengumpulan data dan **tidak dijalankan ulang**.
- `notebooks/` masih kosong.
- `scripts/run_all.py` dan `Makefile` masih merujuk skrip lama yang tidak ada (lihat `docs/TODO_NOTEBOOK.md`).

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Library yang belum terpasang dan masih perlu ditambahkan ke requirements (lihat `docs/TODO_NOTEBOOK.md` §3): `imbalanced-learn`, `jupyter`, `ipykernel`, `nbconvert`. File `.env` (dari `.env.example`) hanya dibutuhkan kode scraping arsip.

## Urutan menjalankan (target)

1. `02_data_preparation.ipynb` bagian A: gabung, cleaning, dedup → `dataset_bersih.csv` + antrean pelabelan.
2. **Pelabelan manual** (`docs/PANDUAN_TIM.md` §3) → `data/labeled/label_*.csv`.
3. `02_data_preparation.ipynb` bagian B–C: kappa, gabung label, split → `train.csv`, `test.csv`.
4. `01_data_understanding.ipynb`: EDA mentah per platform + EDA berlabel 2×2.
5. `03_modeling.ipynb`: Dummy, S1–S5 (CV), gerbang, lalu test dibuka sekali.
6. `04_evaluation.ipynb`: perbandingan, confusion matrix, error analysis, metrik per platform, kebocoran templat.

7. `streamlit run streamlit_app.py`: visualisasi EDA dan hasil akhir, hanya membaca `results/`.

Setelah label tersedia, Restart & Run All dilakukan berurutan 02 → 01 → 03 → 04. Semua angka laporan dan Streamlit dibaca dari `results/`.

## Luaran pengumpulan

Format nama: `FP-DM-[KELAS]-[NO. KELOMPOK]-[JENIS]`. Kelompok ini: kelas C, kelompok 01, sehingga semua nama file berawalan `FP-DM-C-01-`.

| Luaran | Nama file |
|---|---|
| Laporan | `REPORT.pdf` |
| Dataset mentah | `DATASET-<n>.csv`: per platform, apa adanya, ditambah file videos dan label (D-020) |
| Notebook | `KODEPROGRAM-<n>.ipynb` |
| Link Streamlit | `LINKSTREAMLIT.pdf` |

Karena kode program lebih dari satu file, sertakan juga READ-ME yang menjelaskan isi setiap file. Daftar lengkap dan syaratnya ada di `docs/Blueprint_Proyek.md` §10.
