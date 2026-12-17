@AGENTS.md

## Tambahan Khusus Claude Code

1. Semua aturan proyek ada di AGENTS.md di atas. File ini hanya berisi tambahan untuk Claude Code.
2. Memori proyek disimpan di `contexts/`, bukan di auto memory Claude. Model lain tidak bisa membaca auto memory, jadi status, keputusan, preferensi pengguna, dan catatan wajib ditulis ke `contexts/` sesuai AGENTS.md bagian 8.
3. Sistem operasinya Windows. Jalankan Python dari `.venv/Scripts/python.exe` dan Jupyter dari `.venv/Scripts/jupyter.exe`. Saat mencetak teks komentar (emoji, huruf Unicode bergaya), set `PYTHONIOENCODING=utf-8` dan jangan pakai flag `-I`, karena flag itu mengabaikan variabel lingkungan. Kalau tidak, konsol cp1252 akan error.
4. Untuk menulis atau mengubah sel notebook, gunakan skrip `nbformat` di folder scratchpad sesi, lalu jalankan notebook dengan `nbconvert --execute --inplace`. Jangan menyunting JSON `.ipynb` secara manual.
5. Untuk membaca Panduan FP (PDF), pakai tool Read. Panduannya hanya 2 halaman, jadi boleh dibaca utuh.
6. Sebelum membuat grafik, muat skill `dataviz`. Sebelum membuat atau mengubah `.docx` laporan, muat skill docx jika tersedia.
7. Jangan memakai subagent untuk pekerjaan yang bisa dikerjakan langsung. Subagent mulai dari nol dan tidak membaca `contexts/` kecuali diperintahkan.
8. Pertanyaan ke pengguna dikumpulkan dalam satu batch lewat AskUserQuestion jika tersedia (maksimal 4 pertanyaan per panggilan), dengan opsi rekomendasi di urutan pertama.
