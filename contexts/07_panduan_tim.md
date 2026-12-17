# Panduan Tim: Pembagian Tugas, Jadwal 11–17 Desember, dan Pelabelan

Acuan teknis: `contexts/02_spesifikasi.md`. Tenggat: **Kamis, 17 Desember 2026**. Pembagian peran mengikuti kesepakatan tim sebelumnya: Hafidz lead teknis, Fajar data dan anotasi, Fawwaz evaluasi dan perakitan laporan.

---

## 1. Peran dan kepemilikan

Satu notebook dipegang satu pemilik, sehingga tidak ada dua orang yang mengedit `.ipynb` yang sama. Anggota lain berkontribusi lewat file CSV atau lewat pemiliknya.

| Anggota | Peran | Pemilik | Ikut mengerjakan |
|---|---|---|---|
| **Hafidz** | Lead teknis | `02_data_preparation.ipynb`, `03_modeling.ipynb`, lingkungan (Jupyter, library, git) | Pelabelan 1/3 antrean; BAB II (desain eksperimen), BAB III (modeling) |
| **Fajar** | Data, anotasi & Streamlit | `01_data_understanding.ipynb`, `streamlit_app.py`, panduan pelabelan (§3), koordinasi pelabelan | Pelabelan 1/3 antrean + 150 overlap; BAB I, BAB III (data & EDA) |
| **Fawwaz** | Evaluasi & laporan | `04_evaluation.ipynb`, perakitan laporan, READ-ME luaran | Pelabelan 1/3 antrean + 150 overlap; BAB IV (draf temuan), BAB V |

**Semua anggota** ikut membahas BAB IV dan melakukan cross-review: Hafidz mereview 01/04, Fajar mereview 03, Fawwaz mereview 02 dan Streamlit.

Streamlit dipegang Fajar karena tabel EDA yang ditampilkannya berasal dari notebook 01, dan bebannya paling ringan pada Selasa–Rabu.

---

## 2. Jadwal harian

| Hari | Hafidz | Fajar | Fawwaz | Target akhir hari |
|---|---|---|---|---|
| **Jum 11 Des (malam)** | Siapkan git dan repo GitHub (dibutuhkan untuk deploy Streamlit); pasang `jupyter`, `ipykernel`, `imbalanced-learn` | Baca §3, siapkan Google Sheets pelabelan | Baca §3 dan `09_template_temuan.md` | Dokumen disetujui; lingkungan siap |
| **Sab 12 Des** | Pagi: 02 bagian A → `dataset_bersih.csv`, antrean, log cleaning (struktur notebook dan lingkungan sudah siap sejak 11 Des, D-022). Siang: kappa (02 bagian B awal) | Siang: label 150 overlap (terpisah). Sore: 01 bagian A (EDA tanpa label). Malam: label antrean | Siang: label 150 overlap (terpisah). Malam: label antrean | Antrean siap ±12:00; kappa dihitung; pelabelan berjalan |
| **Min 13 Des** | Label antrean; kerangka 03 (P7: fungsi evaluasi bersama + Dummy). Kode boleh diuji pada label yang sudah masuk hanya untuk memastikan berjalan; **angkanya tidak dilaporkan dan tidak dipakai untuk keputusan** | Label antrean | Label antrean; kerangka 04 (membaca `hasil_skenario.csv`) | **Cutoff pelabelan 21:00** |
| **Sen 14 Des** | 02 bagian B/C: gabung label, log cleaning, split → `train.csv`/`test.csv`. Jalankan S1, S2, S3 (CV) | 01 bagian B: EDA berlabel 2×2, duplikat per kelompok. Draf BAB I | Error analysis out-of-fold S1–S3; draf BAB II bagian data | Hasil CV S1–S3 di `hasil_skenario.csv`; keputusan gerbang |
| **Sel 15 Des** | S4 (+S5 jika syarat terpenuhi, threshold jika perlu). Siang: **buka test sekali** untuk semua skenario final | BAB III bagian data dan EDA; Streamlit halaman Ringkasan + EDA (P17) | 04: confusion matrix, error analysis test, metrik per platform, kebocoran templat | Semua tabel dan grafik final di `results/` |
| **Rab 16 Des** | BAB III modeling; Restart & Run All semua notebook | Streamlit halaman Hasil + Temuan; **deploy** dan uji link dari browser lain; review 03 | Rakit laporan; isi `09_template_temuan.md` → BAB IV–V; READ-ME luaran | Draf laporan lengkap; audit konsistensi selesai |
| **Kam 17 Des** | QA akhir, penamaan file | Cek ulang link Streamlit; buat `LINKSTREAMLIT.pdf` | Ekspor PDF, kumpulkan semua luaran (spesifikasi §10.1) | **Terkumpul sebelum tenggat** |

Jika pelabelan tertinggal, cutoff Minggu 21:00 tetap berlaku. Yang sudah terlabeli dipakai sebagai sampel acak (`02_spesifikasi.md` §3.5), dan jadwal Senin ke depan tidak bergeser.

---

## 3. Panduan pelabelan (biner)

> **Catatan 17 Des 2026.**
> - Pelabelan sudah selesai. Setiap anotator melabeli manual minimal sekitar 1.500 komentar, lalu melanjutkan sisanya dengan Gemini lewat *few-shot* (file label manual + panduan ini), dan **memeriksa ulang semua label usulan Gemini** (D-023).
> - Overlap 150 dilabeli manual penuh oleh Fajar (5 menit 12 detik) dan Fawwaz (4 menit 48 detik). Hafidz menjadi penengah netral (D-025).
> - Panduan di bawah tetap menjadi definisi label dan dikutip di laporan.

### 3.1 Definisi

**`judol`**: komentar yang **mempromosikan** judi online. Ciri-cirinya:
- menyebut atau mengarahkan ke nama situs/akun/agen judi, misalnya `LOyalbET88`, `T0GEL62`, `GARUDAhoki`;
- testimoni atau klaim menang, WD, maxwin, atau jackpot yang mengarah ke tempat main;
- ajakan "cek bio", "link di bio", atau "daftar sekarang";
- mention akun bernama situs, sering dengan huruf bergaya, misalnya `@𝗠𝗔𝗧𝗔𝟭𝟯 Baru kali ini ngerasain WD sampe 34,5juta`.

Penyamaran (huruf bergaya, angka pengganti huruf, huruf dispasi, huruf Sirilik) **tetap `judol`**.

**`umum`**: semua yang bukan promosi judi, termasuk:
- komentar biasa, emoji saja, atau mention biasa;
- komentar yang **membahas, mengkritik, atau bercerita** tentang judol tanpa mempromosikan ("judol bikin hancur keluarga");
- spam **bukan judi** (pinjol, giveaway, sub4sub, jualan);
- konteks keuangan sah ("deposit nya minimal dari 1jt ya") dan konteks game non-judi ("jackpot" di Roblox, "scatter" di game biasa);
- "RTP" yang merujuk program atau campaign kreator, bukan slot.

### 3.2 Status tambahan

| Status | Kapan dipakai | Nasib |
|---|---|---|
| `buang` | Kalimat utamanya **bukan bahasa Indonesia** (Inggris, Portugis, Tagalog, dst.), atau tidak bermakna (hanya tanda baca/karakter acak). Bahasa Indonesia campur slang atau sedikit bahasa Inggris **tetap dilabeli** | Dikeluarkan; dihitung di log cleaning |
| `ragu` | Tidak yakin antara `judol` dan `umum` | Tulis alasannya di `catatan`, lalu dibahas di titik sinkronisasi. Yang tetap ragu diperlakukan sebagai `buang` |

### 3.3 Kasus tepi

| Kasus | Label |
|---|---|
| Promosi dicampur kalimat biasa ("Bersyukur untuk hari ini… 𝐆𝐎𝐎𝐆𝐋𝐄𝟖𝟖") | `judol` |
| Hanya mention akun bernama situs, tanpa kalimat | `judol` jika nama akunnya jelas nama situs (huruf/angka khas, akhiran `toto/hoki/win/slot/bet/88`); jika tidak jelas → `ragu` |
| "ak jg maxwin main di fantasi55 bet 2k" (testimoni + nama situs) | `judol` |
| Pertanyaan atau curhat soal kalah judi, tanpa situs/ajakan | `umum` |
| "JACKPOOOOT" di video game/slot tanpa situs/ajakan | `umum` (reaksi). Jika diikuti nama situs atau ajakan → `judol` |
| Promosi pinjol atau investasi bodong | `umum` (bukan judi) |

### 3.4 Cara kerja

1. Buka `data/labeled/antrean_<nama>.csv` di **Google Sheets**. Kolomnya: `urutan, comment_id, platform, text_original, label, catatan`.
   - Jangan buka langsung di Excel. Excel mengubah `comment_id` TikTok (19 digit) menjadi notasi ilmiah dan bisa merusak huruf Unicode.
   - Atur kolom `comment_id` sebagai **teks biasa**.
2. Buat dropdown di kolom `label` lewat Data validation: `judol, umum, buang, ragu`.
3. **Kerjakan berurutan dari baris teratas tanpa melompat.** Antrean sudah diacak. Melompat merusak sifat acak yang dibutuhkan jika cutoff terjadi.
4. Label berdasarkan **teks komentar saja**, tanpa membuka video atau profil.
5. Unduh sebagai CSV (UTF-8) dengan nama `label_<nama>.csv`, lalu taruh di `data/labeled/`. Lakukan setidaknya tiap malam; file boleh berisi baris yang labelnya masih kosong.
6. **Overlap (Fajar dan Fawwaz):**
   - Kerjakan `antrean_overlap.csv` **sendiri-sendiri tanpa berdiskusi**, lalu simpan sebagai `label_overlap_fajar.csv` dan `label_overlap_fawwaz.csv`.
   - Catat waktu mengerjakan 150 komentar ini. Angkanya dipakai untuk memperkirakan kecepatan pelabelan.
   - Setelah kappa dihitung, bahas perbedaannya bertiga, lalu simpan hasil kesepakatan sebagai `label_overlap_final.csv`.

---

## 4. Titik sinkronisasi

| Waktu | Peserta | Agenda | Keluaran |
|---|---|---|---|
| Jum 11 malam | Semua | Setujui dokumen; pembagian antrean; bentuk file dataset mentah (spesifikasi §10.3) | Keputusan tercatat di `05_log_sesi.md` |
| Sab 12 siang (setelah overlap) | Semua | Kappa; bahas ketidaksepakatan; revisi panduan §3 bila perlu | `label_overlap_final.csv`; kappa di `results/tables/kappa.csv` |
| Min 13, 12:00 | Semua | Progres pelabelan per orang; bahas kasus `ragu` | Perkiraan jumlah terlabeli saat cutoff |
| Sen 14 malam | Semua | **Gerbang setelah S1–S3:** gejala imbalance, penanganan terbaik (F1 judol CV), perlu S4/S5/threshold? | Keputusan di `04_keputusan.md` |
| Sel 15 siang | Semua | **Kunci daftar skenario final**, lalu test dibuka sekali | `prediksi_test_*.csv`, `hasil_skenario.csv` final |
| Rab 16 malam | Semua | Audit konsistensi: angka laporan = angka Streamlit = `results/`; Restart & Run All; link Streamlit terbuka dari browser lain | Daftar perbaikan terakhir |

---

## 5. Aturan kolaborasi

- Tukar data hanya lewat file di `data/` dan `results/`, bukan lewat salin-tempel angka.
- **Folder `data/` tidak masuk git** (diabaikan `.gitignore`). File antrean dan `label_*.csv` dibagikan lewat folder bersama (mis. Google Drive), lalu Hafidz menyalinnya ke `data/labeled/` sebelum P4/P5.
- Jangan mengedit notebook milik orang lain. Minta perubahan ke pemiliknya.
- Angka di laporan wajib berasal dari `results/`. Jika belum ada, tulis `TIDAK DITEMUKAN`.
- Commit kecil dengan pesan satu baris (lihat `AGENTS.md` §10).
