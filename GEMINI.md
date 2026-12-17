# Tambahan Khusus Antigravity

1. Aturan utama proyek ada di AGENTS.md, yang sudah dimuat otomatis bersama file ini. Jangan memuat ulang atau menyalin isinya.
2. Memori proyek disimpan di `contexts/`, bukan di Knowledge Items atau memori Antigravity. Model lain tidak bisa membaca memori itu, jadi status, keputusan, preferensi pengguna, dan catatan wajib ditulis ke `contexts/` sesuai AGENTS.md bagian 8.
3. Implementation plan, task list, dan walkthrough ditulis dalam bahasa Indonesia.
4. Tunggu persetujuan pengguna atas implementation plan sebelum mengubah notebook, `src/`, `streamlit_app.py`, file di root, atau apa pun di `data/`. File di `contexts/` boleh diperbarui tanpa menunggu.
5. Sistem operasinya Windows. Jalankan Python dari `.venv\Scripts\python.exe` dan Jupyter dari `.venv\Scripts\jupyter.exe`. Saat mencetak teks komentar yang berisi emoji atau huruf Unicode bergaya, set `PYTHONIOENCODING=utf-8`.
6. Ubah notebook lewat skrip `nbformat`, lalu jalankan dengan `jupyter nbconvert --to notebook --execute --inplace`. Jangan menyunting JSON `.ipynb` secara manual.
7. Jangan membuka file CSV besar di `data/` dengan tool baca file. Ringkas dengan pandas sesuai AGENTS.md bagian 1.
8. Jangan menjalankan perintah git yang menulis (add, commit, push). Usulkan commit message saja (AGENTS.md bagian 13).
