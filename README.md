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
| `docs/TODO_NOTEBOOK.md` | Status notebook, lingkungan, dan luaran yang masih terbuka |
| `docs/DECISIONS.md` | Keputusan dan alasannya (yang berlaku: D-012–D-022) |
| `docs/PROGRESS.md` | Log kemajuan |

## Data

Data dibekukan pada scraping 2 Desember 2026 dan tidak ada scraping tambahan.

| Sumber | File komentar | File video | Baris mentah |
|---|---|---|---|
| YouTube (API resmi, kueri topik umum) | `data/raw/yt_comments_raw.csv` | `data/raw/yt_videos.csv` | 11.094 |
| TikTok (Playwright, kueri jargon; termasuk 276 komentar dari scraper rekan tim, D-019) | `data/raw/tt_comments_raw.csv` | `data/raw/tt_videos.csv` | 3.503 |

- `data/raw/*_video_probes.csv` adalah jejak audit pemilihan video. `data/arsip_scraping/` berisi file state untuk melanjutkan scraping. Keduanya bukan input model.
- Identitas akun hanya disimpan sebagai hash bersalt, dan dataset gabungan tidak membawa kolom identitas.
- Folder `data/` tidak masuk git, sehingga file data dan label dibagikan lewat folder bersama.

## Struktur

```
EAS/
├── README.md, AGENTS.md, requirements.txt, .env.example
├── streamlit_app.py      # (dibuat di P17) visualisasi EDA + hasil akhir; hanya membaca results/
├── data/
│   ├── raw/              # yt_* dan tt_*: hasil scraping asli (tidak pernah diubah)
│   ├── arsip_scraping/   # state scraping (checkpoint, kandidat video), bukan dataset
│   ├── labeled/          # antrean pelabelan + label isian manusia
│   └── processed/        # dataset_bersih, dataset_berlabel, train, test
├── notebooks/            # 00_scraping, 01_data_understanding, 02_data_preparation, 03_modeling, 04_evaluation
├── src/utils.py          # indikator heuristik judol (indikator, bukan label), dipakai notebook 01, 02, 04
├── scraping/             # arsip kode scraping YouTube dan TikTok (tidak dijalankan ulang, lihat scraping/README.md)
├── results/tables/       # semua angka hasil (CSV)
├── results/figures/      # grafik laporan
└── docs/
```

| File | Isi |
|---|---|
| `notebooks/00_scraping.ipynb` | Arsip proses scraping: metode, pengaturan, ringkasan file mentah (sakelar `JALANKAN_SCRAPING = False`) |
| `notebooks/01_data_understanding.ipynb` | Business Understanding + EDA data mentah per platform dan data berlabel 2×2 |
| `notebooks/02_data_preparation.ipynb` | Gabung, cleaning, dedup, antrean pelabelan, kappa, split |
| `notebooks/03_modeling.ipynb` | Kerangka evaluasi, Dummy, skenario S1–S5 (CV), gerbang, pembukaan test sekali |
| `notebooks/04_evaluation.ipynb` | Error analysis out-of-fold, perbandingan akhir, metrik per platform, kebocoran templat |
| `src/utils.py` | Fungsi `detect_signals`: indikator kata kunci, nama situs, huruf/angka bergaya |
| `scraping/` | Kode yang menghasilkan `data/raw/` (YouTube direkonstruksi dari log sesi, D-021) |

Notebook 01–04 masih berupa kerangka (heading + TODO per prompt). Isinya dikerjakan lewat `docs/PROMPTS.md`.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

`requirements.txt` sudah memuat semua kebutuhan notebook dan Streamlit, termasuk `imbalanced-learn`, `notebook`, `ipykernel`, dan `nbconvert`. Kebutuhan arsip scraping ada di `scraping/requirements.txt`, sedangkan `.env` (dari `.env.example`) hanya dibaca arsip scraping.

Restart & Run All dari terminal:

```powershell
jupyter nbconvert --to notebook --execute --inplace notebooks/0*.ipynb
```

## Urutan menjalankan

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
