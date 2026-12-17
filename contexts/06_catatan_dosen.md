# Catatan Dosen

Arahan dosen dicatat apa adanya, beserta tanggal dan sumbernya. Tafsiran tim ditulis terpisah dan diberi label "tafsiran".

## Konsultasi 11 Desember 2026

Sumber: catatan konsultasi yang dirangkum di `prompts/prompt_konsultasi_dosen.md` §3, dari pengguna.

### Inti perkataan dosen

- "Data imbalanced tidak apa-apa. Di kasus nyata, di lapangan, data memang jelek dan tidak seimbang. Justru itu tantangannya: merenungkan mau dibawa ke mana penelitiannya dan mau mencari apa."
- "Klasifikasi tidak melulu soal hasil prediksi bagus atau buruk. Cakupannya lebih luas dari itu."
- "Untuk UAS, minimal buat 2 skenario. Misalnya: mau pakai algoritma apa, ditambah apa, lalu dijalankan. Skenario 2 bisa pakai algoritma yang sama dengan tambahan lain karena ingin tahu efeknya. Atau buat skenario 3 dengan model lain untuk melihat hasilnya."
- "Kalau hasilnya jelek atau timpang, coba ditangani dengan suatu cara, lalu lihat hasilnya setelah ditangani. Itu bisa jadi temuan penelitian."
- "Arah penelitian bisa untuk memperbaiki celah penelitian lain, misalnya merekomendasikan cara yang bagus untuk menangani data timpang."
- "Lanjutkan saja klasifikasi judol. Imbalance tidak masalah dan bisa diarahkan menjadi banyak temuan. Data riil tidak ada yang bagus dan rapi."
- "Komentar YouTube dan TikTok yang sudah di-scrape digabung saja, daripada mubazir. Saat EDA, bedakan per kelompok (umum-YouTube, judol-YouTube, umum-TikTok, judol-TikTok). Untuk training dan testing, tetap digabung."
- Dosen meminta tahap modeling sudah berjalan pada minggu kedua Desember.

### Arahan yang wajib diikuti

1. Studi kasus tetap klasifikasi komentar judol.
2. Data timpang diperlakukan sebagai sumber temuan, bukan alasan untuk mengganti topik.
3. Minimal 2 skenario eksperimen.
4. Setiap skenario harus punya maksud ("ingin tahu apa"), dan hasilnya ditafsirkan sebagai temuan, termasuk ketika hasilnya buruk.
5. Data YouTube dan TikTok digabung.
   - Pembeda platform hanya dipakai untuk analisis di EDA.
   - Training dan testing memakai data gabungan.
6. Hasil akhir berupa temuan dan rekomendasi, bukan sekadar model dengan skor tertinggi.

### Tafsiran tim

- **Deployment.** Arahan konsultasi "dashboard/deployment di luar cakupan" ditafsirkan sebagai larangan membangun sistem deployment model (model tersimpan, demo prediksi live, API). Streamlit minimal tetap dibuat karena diwajibkan Panduan FP B.4 (D-018).
- **Label kata kunci.** Arahan "label dari kata kunci harus divalidasi, label manual lebih kuat" menjadi dasar keputusan indikator tidak dipakai sebagai label (D-015).

## Catatan dosen tentang Streamlit (sekitar awal Desember 2026)

Sumber: catatan pengguna dari dosen, sekitar dua minggu sebelum 17 Des 2026 (disampaikan pengguna 2026-12-17). Kutipan apa adanya:

> "STRIMLIT (MINIMAL 2) EDA, DESKRIPSI, CHART² INFORMASI DAPAT EKSPLISIT, HASIL PEMODELAN, itu minimalnya kalo mau kreatif dan jelas namun tidak over ya boleh"

Tafsiran (dikoreksi pengguna 2026-12-17, sebelumnya agent menafsirkan "minimal 2" sebagai 2 halaman):
- "Minimal 2" = **dua hal**, yaitu EDA dan hasil pemodelan, bukan dua halaman.
- Chart informasinya eksplisit: angka langsung di grafik.
- Bentuknya dashboard yang jelas dan langsung, sedikit teks. Penjelasan panjang masuk laporan, bukan Streamlit (pengguna, 2026-12-17).
- Boleh kreatif asal jelas dan tidak berlebihan.

## Komunikasi dengan dosen

- Teknik pelabelan (tiga anotator, manual lalu dibantu LLM dengan pemeriksaan ulang, D-023) **tidak disampaikan terpisah ke dosen**. Tim langsung memaparkannya saat presentasi FP pada Jumat, 18 Desember 2026 (keputusan pengguna, 2026-12-17). Laporan dan presentasi tetap menulisnya dengan jujur sesuai Aturan Emas 3.
