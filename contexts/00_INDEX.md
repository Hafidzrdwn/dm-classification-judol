# Index Context Proyek FP Data Mining (Judol)

Baca file ini pertama kali di setiap sesi, setelah `AGENTS.md`. Lanjutkan dengan entri **teratas** `05_log_sesi.md`.

## Status Proyek

- Terakhir diperbarui: 2026-12-17.
- Tenggat: **Kamis, 17 Desember 2026** (hari ini per pembaruan terakhir). Presentasi ke dosen: Jumat, 18 Desember 2026.
- **Sudah selesai:**
  - fondasi dan refactor;
  - notebook 00–04 (termasuk audit kualitas data mentah, *top n-gram* kelas, dan interpretasi fitur S5 pada data latih — D-034);
  - pelabelan tiga anotator (manual + dibantu Gemini + pemeriksaan ulang, D-023), kappa overlap 150 (D-025), pembahasan 177 `ragu` (D-026);
  - pemodelan S1–S5, pengujian data uji sekali, evaluasi akhir + *grouped cross-validation* per video (D-027, D-028, D-031);
  - dashboard Streamlit + deploy (`https://dm-classification-judol.streamlit.app/`, D-029);
  - perombakan `README.md` portofolio (bebas penyebutan skrip generator laporan) dan pembaruan `.gitignore` (Step 1, D-034).
- **Sedang berjalan / Belum (perombakan bertahap 17 Des malam):**
  - Step 2: perbaikan diagram CRISP-DM (arah siklus & panah iteratif) + diagram alur data & skenario;
  - Step 3: rombak besar laporan akhir mengikuti standar `reference_audit/` (gaya bahasa alami tanpa terjemahan kaku, kedalaman teori/praktikal, jurnal ≥ 2022, tanpa meninggalkan skrip generator di repo);
  - Step 4: pembaruan & QA menyeluruh `docs/luaran/` (`READ-ME.pdf`, `LINKSTREAMLIT.pdf`, salinan `KODEPROGRAM` terbaru) + cek akses publik Streamlit & GitHub.
- Langkah berikutnya: lanjut ke **Step 2 (Perbaikan Diagram CRISP-DM, Alur Data, dan Skenario)**.

## Posisi di Urutan Prompt

Prompt lengkap ada di `prompts/prompts_crispdm.md`.

| Prompt | Isi | Status |
|---|---|---|
| P0 + refactor | Master prompt, struktur, lingkungan, notebook 00 | Selesai (11–12 Des) |
| P1 | Business Understanding (notebook 01) | Selesai (17 Des) |
| P2 | EDA data mentah (notebook 01 A) | Selesai (17 Des) |
| P3 | Gabung, cleaning, dedup, antrean (notebook 02 A) | Selesai (17 Des) |
| Pelabelan | Tiga anotator: manual, lalu dibantu Gemini dan diperiksa ulang; overlap manual oleh dua anotator | Selesai (17 Des) |
| P4 | Kappa overlap (notebook 02 B) | Selesai (17 Des); 4 ketidaksepakatan diputuskan tim → `label_overlap_final.csv` |
| P5 | Gabung label, split (notebook 02 C); antrean selesai penuh sehingga tanpa cutoff | Selesai (17 Des); 177 `ragu` diputuskan tim (judol 77, umum 53, buang 47) |
| P6 | EDA berlabel 2×2 (notebook 01 B) | Selesai (17 Des) |
| P7 | Kerangka evaluasi + Dummy (notebook 03) | Selesai (17 Des) |
| P8–P10 | S1, S2, S3 (CV) | Selesai (17 Des, dijalankan pengguna); S2 terbaik (D-027) |
| P11 | Error analysis out-of-fold (notebook 04 A) | Selesai (17 Des) untuk s1–s5 |
| P12 | Gerbang setelah S1–S3 | Selesai (D-027) berdasarkan CV + cek cepat OOF; error analysis formal tetap di P11 |
| P13, P14 | S4 (LinearSVC), S5 (bersyarat) | Selesai (17 Des); daftar final dikunci D-028 |
| P15 | Membuka test sekali | Selesai (17 Des ±14.40, dijalankan pengguna; rerun deterministik) |
| P16 | Notebook evaluasi dan temuan | Selesai (17 Des); `09_template_temuan.md` terisi |
| P17 | Streamlit + deploy | Sudah di-deploy pengguna (17 Des): https://dm-classification-judol.streamlit.app/ . Akses publik belum terkonfirmasi |
| P18 | Laporan, luaran, QA | Semua luaran ada di `docs/luaran/` (17 Des, D-032, D-033): REPORT.pdf, DATASET-1..11, KODEPROGRAM-1..7, READ-ME.pdf, LINKSTREAMLIT.pdf. Tersisa: tim membaca ulang, cek akses publik Streamlit, kumpulkan |

## Pertanyaan Terbuka

1. (Terjawab 2026-12-17) Gaya sitasi: APA, sesuai permintaan pengguna saat meminta laporan akhir.

Terjawab 2026-12-17: NPM ketiga anggota (`01_proyek.md`); nama file overlap Fajar sudah dirapikan; dosen tidak diberi tahu terpisah soal pelabelan karena langsung dipaparkan saat presentasi 18 Des; `agent_references/` sudah dihapus pengguna.

## Daftar File Context

| File | Isi |
|---|---|
| `01_proyek.md` | Fakta proyek: tugas, tim, tenggat, data, proses dan teknik pelabelan, preferensi kerja pengguna |
| `02_spesifikasi.md` | Spesifikasi teknis, sumber kebenaran (RQ, data, aturan, skenario, luaran) |
| `03_arsitektur.md` | Fungsi setiap folder, alasan data dipecah empat folder, rincian file, alur data, urutan pengerjaan, lingkungan |
| `04_keputusan.md` | Keputusan D-001–D-025 beserta alasan |
| `05_log_sesi.md` | Log sesi kerja, terbaru di atas |
| `06_catatan_dosen.md` | Arahan dosen dan tafsiran tim |
| `07_panduan_tim.md` | Peran, jadwal, panduan pelabelan, kolaborasi |
| `08_todo.md` | Status notebook, kode, lingkungan, luaran |
| `09_template_temuan.md` | Templat temuan per skenario |
| `prompts/prompts_crispdm.md` | Prompt P0–P18 + kriteria selesai |
| `prompts/prompt_konsultasi_dosen.md` | Arsip prompt penyelarasan setelah konsultasi 11 Des |
| `prompts/prompt_refactor_arsitektur.md` | Arsip prompt refactor arsitektur (sudah dijalankan) |

## Pemetaan Path Lama

Sebelum 17 Des 2026 (D-024), file berikut ada di lokasi lama. Entri log dan keputusan lama sudah diarahkan ke path baru.

| Lama | Baru |
|---|---|
| `docs/Blueprint_Proyek.md` | `contexts/02_spesifikasi.md` |
| `docs/DECISIONS.md` | `contexts/04_keputusan.md` |
| `docs/PROGRESS.md` | `contexts/05_log_sesi.md` |
| `docs/PANDUAN_TIM.md` | `contexts/07_panduan_tim.md` |
| `docs/TODO_NOTEBOOK.md` | `contexts/08_todo.md` |
| `docs/TEMPLATE_TEMUAN.md` | `contexts/09_template_temuan.md` |
| `docs/PROMPTS.md` | `contexts/prompts/prompts_crispdm.md` |
| `prompt/prompt_konsultasi_dosen_fp_datmin.md` | `contexts/prompts/prompt_konsultasi_dosen.md` |
| `prompt/prompt_refactor_arsitektur_sederhana.md` | `contexts/prompts/prompt_refactor_arsitektur.md` |

## Struktur Tambahan

File atau folder yang belum tercantum di `AGENTS.md` bagian 3:
- (tidak ada)
- `agent_references/` sudah dihapus pengguna (2026-12-17).
