# Fakta Proyek

Isi file ini adalah fakta beserta sumbernya. Data yang belum ada ditandai "(belum diketahui)". Detail teknis ada di `02_spesifikasi.md`, sedangkan alasan setiap pilihan ada di `04_keputusan.md`.

## Tugas

- Mata kuliah: Data Mining, Final Project (UAS), semester 7 (dari pengguna).
- Panduan resmi: `docs/Panduan Final Project Data Mining [UPDATED].pdf` (2 halaman).
  - Task yang dibolehkan: klasifikasi, cluster analysis, atau association rules.
  - Kelompok maksimal 3 orang.
  - Luaran: laporan PDF (BAB I–V), dataset mentah, file Python + READ-ME, dan link Streamlit (PDF).
  - Link Streamlit (deploy Community Cloud): https://dm-classification-judol.streamlit.app/ (dari pengguna, 2026-12-17). Akses tanpa login dari luar dialihkan ke halaman auth Streamlit; perlu dites di jendela penyamaran sebelum `LINKSTREAMLIT.pdf` dibuat.
  - Matriks penilaian ada di Panduan bagian D.
- Kelas **C**, kelompok **01**, sehingga awalan semua luaran adalah `FP-DM-C-01-`.
  - Sumber: `..\FP_DM\src\modus\config.py`, cocok dengan nama modul kuliah `Modul*-DM-C-*.pdf` (spesifikasi §10).
- Tenggat: **Kamis, 17 Desember 2026** (dari pengguna). Terlambat berarti nilai akhir dipotong 10 poin (Panduan bagian D).
- Presentasi FP ke dosen: **Jumat, 18 Desember 2026** (dari pengguna, 2026-12-17: "nanti kita langsung presentasi aja besok").
- Dosen: Amalia Anjani Arifiyanti, S.Kom., M.Kom. (dari sampul draf laporan tim `docs/draft_fp_datmin.docx`, 2026-12-17; sebelumnya belum diketahui). Arahan dosen dicatat di `06_catatan_dosen.md`.

## Anggota

| Nama | NPM | Peran | Pemilik |
|---|---|---|---|
| Hafidz Ridwan Cahya | 23082010093 | Lead teknis, orchestrator agent AI | `02_data_preparation`, `03_modeling`, lingkungan, git |
| Fajar Ramadhandi Hidayat | 23082010099 | Data, anotasi, Streamlit | `01_data_understanding`, `streamlit_app.py` |
| Muhammad Fawwaz Dhiaulhaq Hud | 23082010127 | Evaluasi dan perakitan laporan | `04_evaluation`, laporan, READ-ME luaran |

- Sumber nama dan peran: `07_panduan_tim.md` §1 dan `README.md`.
- Nama lengkap dan NPM dikonfirmasi pengguna, 2026-12-17 (sebelumnya NPM Hafidz/Fajar diambil dari proyek lain dan NPM Fawwaz belum diketahui). Dipakai di sampul laporan.
- Pengerjaan notebook 01 bagian Business Understanding dan A dialihkan ke Hafidz (AI) pada 17 Des, karena Fajar sedang melabeli (dari pengguna, 2026-12-17).

## Cara kerja tim dan agent

- Pengguna (Hafidz) mengerjakan semua operasi git sendiri (setup, add, commit, push). Agent hanya mengusulkan commit message di akhir tugas, tidak menjalankan perintah git yang menulis, dan tidak mengangkat setup git (init, restore `.git`, branch) sebagai pertanyaan atau penghambat. Jika suatu langkah bergantung pada git (misalnya deploy Streamlit butuh repo GitHub), cukup sebutkan ketergantungannya (dari pengguna, 2026-12-11; dipindah dari auto memory Claude 2026-12-17).
- Pengguna bisa berganti model AI atau agent (Claude Code, Antigravity, dan lainnya), sehingga semua memori disimpan di `contexts/` (dari pengguna, 2026-12-17).
- Pengguna meminta agent bertanya dan menggali kebutuhan saat ada yang belum jelas, bukan memutuskan sendiri (dari pengguna, 2026-12-17).
- Branch kerja saat ini: `main` (diperbarui 2026-12-17, sebelumnya `feat/refactor-architecture`).
- Standar penulisan laporan dan daftar pustaka (dari pengguna, 2026-12-17, D-034):
  - mengacu pada standar tata letak dan bahasa dari proyek UAS Audit (`reference_audit/AGENTS.md` dan `reference_audit/contexts/04_keputusan.md`: *aligned grid* 1,15 cm, bahasa natural tanpa terjemahan literal kaku, tidak meninggalkan skrip generator laporan di repositori publik);
  - istilah teknis Data Mining/ML memakai bentuk baku internasional (dimiringkan di laporan sesuai EYD: *Logistic Regression*, *LinearSVC*, *confusion matrix*, *cross-validation*, *fold*, *False Negative*, *False Positive*, *trade-off*, *loss function*, *preprocessing*, *hyperparameter tuning*);
  - referensi jurnal/artikel ilmiah dibatasi terbitan **2022 ke atas** (buku dan sumber internet kredibel boleh lebih lama; semua tautan wajib diperiksa aksesibilitas dan kredibilitasnya).

## Data

- Sumber:
  - Komentar YouTube lewat YouTube Data API v3.
  - Komentar TikTok lewat Playwright mode tamu (sebagian dari scraper rekan tim).
  - Semuanya di-scrape 2 Desember 2026, lalu dibekukan (D-016).
- Data mentah (`results/tables/ringkasan_data_mentah.csv`, `asal_data_mentah.csv`):

  | Platform | Komentar | Video dengan komentar |
  |---|---|---|
  | YouTube | 11.094 | 78 |
  | TikTok | 3.503 (scraper proyek 3.227, scraper rekan 276) | 44 |

- Setelah pembersihan (`results/tables/log_cleaning.csv`):
  - 14.597 komentar mentah;
  - 14.526 setelah teks kosong dibuang (YouTube 3, TikTok 68);
  - **13.162 setelah duplikat dibuang** (YouTube 10.313, TikTok 2.849).
- Antrean pelabelan (`results/tables/ringkasan_antrean.csv`):
  - overlap 150 komentar (YouTube 103, TikTok 47), separuh berindikator;
  - antrean Hafidz 4.338, Fajar 4.337, Fawwaz 4.337.

## Pelabelan (selesai 17 Desember 2026)

Sumber: dari pengguna, 2026-12-17 (diperbarui di hari yang sama setelah klarifikasi). Keputusan terkait: D-023 dan D-025.

### Siapa dan bagaimana

- **Anotator: tiga orang**, yaitu Hafidz, Fajar, dan Fawwaz. Setiap orang mengerjakan antreannya sendiri (sekitar 4.337 komentar).
- **LLM bukan anotator.** LLM adalah alat bantu yang dipakai setiap anotator untuk melanjutkan antreannya.
- Langkah setiap anotator:
  1. Melabeli manual minimal sekitar 1.500 komentar dari antreannya.
     - Pengerjaannya tidak selalu berurutan: kadang melompat, mulai dari bawah, atau mengisi bagian tengah.
     - Jumlah pastinya tidak dicatat.
  2. Membuka web Gemini, memilih model "Neon" dengan effort high.
     - Mengunggah CSV antrean yang sebagian sudah dilabeli manual, dan melampirkan panduan pelabelan (`07_panduan_tim.md` §3).
     - Prompt-nya menyebut jumlah baris yang sudah dan belum dilabeli, lalu meminta Gemini mempelajari pola dari label manual dan melabeli baris yang kosong.
  3. **Memeriksa ulang dan mengoreksi semua label usulan Gemini.**
- Akibatnya:
  - setiap label akhir sudah disetujui anotator manusia;
  - tidak ada penanda per baris mana yang dilabeli langsung dan mana yang awalnya diusulkan Gemini.
- **Nama teknik:** *LLM-assisted annotation* dengan verifikasi manusia (*human-in-the-loop*), berupa *pre-annotation* lewat *few-shot prompting* dari label manual dan pedoman anotasi.

### Overlap untuk kappa

- 150 komentar dilabeli **manual penuh** oleh **Fajar dan Fawwaz** secara terpisah, tanpa diskusi:
  - Fawwaz selama 4 menit 48 detik;
  - Fajar selama 5 menit 12 detik;
  - rata-rata sekitar 2 detik per komentar.
- Hafidz sengaja tidak ikut menilai, karena ia yang menyiapkan sampel dan menghitung kappa. Saat perbedaan label dibahas, Hafidz menjadi penengah netral (D-025).
- **Nama teknik:**
  - *double annotation* pada subset untuk mengukur *inter-annotator agreement* (IAA);
  - Cohen's Kappa (dirancang untuk dua penilai; untuk tiga penilai dipakai Fleiss' Kappa);
  - sampel diperkaya indikator supaya kappa tidak didominasi kelas umum;
  - ketidaksepakatan diselesaikan lewat *adjudication*, menghasilkan `label_overlap_final.csv`.

### Isi file label

Dicek agent pada 2026-12-17. Ini bukan angka resmi; angka resmi dihasilkan P4/P5 ke `results/`.

| File | Baris | umum | judol | buang | ragu |
|---|---|---|---|---|---|
| `label_hafidz.csv` | 4.338 | 3.439 | 213 | 651 | 35 |
| `label_fajar.csv` | 4.337 | 3.374 | 183 | 671 | 109 |
| `label_fawwaz.csv` | 4.337 | 3.529 | 185 | 591 | 32 |
| `label_overlap_fajar.csv` | 150 | 96 | 40 | 12 | 2 |
| `label_overlap_fawwaz.csv` | 150 | 94 | 41 | 14 | 1 |

- Semua baris terisi, dan kolomnya sama dengan antrean (`urutan, comment_id, platform, text_original, label, catatan`).
- Nama file overlap Fajar sempat mengandung spasi (`label_overlap_fajar .csv`). Pengguna sudah menggantinya menjadi `label_overlap_fajar.csv` (2026-12-17).
- Antrean selesai penuh, jadi tidak ada cutoff, dan 150 baris overlap ikut masuk dataset model dengan label final.

### Keterbatasan yang wajib ditulis di laporan

1. Kappa hanya mengukur kesepakatan pada overlap yang dilabeli manual penuh, bukan pada bagian yang dibantu LLM.
2. Label usulan LLM bisa memengaruhi keputusan pemeriksa (*anchoring/automation bias*).
3. Tidak ada penanda per baris, sehingga bagian manual dan bagian bantuan LLM tidak bisa dibandingkan.

## Preferensi Kerja Pengguna

- Untuk menghemat token, pengguna menjalankan notebook berat sendiri. Agent memberi langkah dan kode atau menyiapkan sel, lalu membaca hasil dari `results/` setelah pengguna bilang selesai (dari pengguna, 2026-12-17).

Sumber: dari pengguna, 2026-12-17.

- **Selalu bertanya** saat ada yang belum jelas, termasuk lewat wawancara bertahap. Jangan mengambil keputusan sendiri, karena pengguna ingin ikut menentukan.
- Teks notebook, README, Streamlit, dan laporan:
  - berbahasa natural, jelas, tidak berlebihan, dan tidak terkesan dibuat AI;
  - tidak merujuk artefak internal maupun file contexts, supaya tidak terlihat memakai metode berbasis contexts (AGENTS.md §7.3).
- Semua hal penting dicatat di `contexts/`, supaya model atau agent pengganti langsung paham.

## Status per tahap

Status terkini dan posisi prompt ada di `00_INDEX.md`. Rincian per notebook ada di `08_todo.md`.
