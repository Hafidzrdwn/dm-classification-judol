"""Menyiapkan berkas luaran FP di docs/luaran/: salinan dataset dan kode program, READ-ME, dan LINKSTREAMLIT.

Salinan dataset dan kode dibuat byte-identik dengan file aslinya (dicek dengan hash). READ-ME dan LINKSTREAMLIT
dibuat sebagai DOCX di folder ini, lalu diekspor ke PDF lewat perbarui_field.ps1.
"""

import hashlib
import shutil
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

import format_docx as F

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parent.parent
LUARAN = ROOT / "docs" / "luaran"
AWALAN = "FP-DM-C-01"
LINK_STREAMLIT = "https://dm-classification-judol.streamlit.app/"
LINK_REPO = "https://github.com/Hafidzrdwn/dm-classification-judol"
ANGGOTA = [("Hafidz Ridwan Cahya", "23082010093"), ("Fajar Ramadhandi Hidayat", "23082010099"),
           ("Muhammad Fawwaz Dhiaulhaq Hud", "23082010127")]
JUDUL = ("Klasifikasi Komentar Judi Online pada YouTube dan TikTok Berbahasa Indonesia: "
         "Studi Ketidakseimbangan Kelas")

# nama luaran, path asli di repositori, isi singkat
DATASET = [
    ("data/raw/yt_comments_raw.csv", "Komentar YouTube mentah hasil YouTube Data API v3 (11.094 komentar, 78 video)"),
    ("data/raw/tt_comments_raw.csv", "Komentar TikTok mentah hasil Playwright tanpa login (3.503 komentar, 44 video)"),
    ("data/raw/yt_videos.csv", "Daftar video YouTube beserta kueri dan kategori asalnya"),
    ("data/raw/tt_videos.csv", "Daftar video TikTok beserta kueri dan kategori asalnya"),
    ("data/labeled/label_hafidz.csv", "Label antrean anotator Hafidz (manual, lalu dibantu Gemini dan diperiksa ulang)"),
    ("data/labeled/label_fajar.csv", "Label antrean anotator Fajar (manual, lalu dibantu Gemini dan diperiksa ulang)"),
    ("data/labeled/label_fawwaz.csv", "Label antrean anotator Fawwaz (manual, lalu dibantu Gemini dan diperiksa ulang)"),
    ("data/labeled/label_overlap_fajar.csv", "Label manual Fajar untuk 150 komentar overlap (untuk Cohen's Kappa)"),
    ("data/labeled/label_overlap_fawwaz.csv", "Label manual Fawwaz untuk 150 komentar overlap (untuk Cohen's Kappa)"),
    ("data/labeled/ketidaksepakatan_overlap.csv", "Keputusan diskusi tim untuk 4 komentar overlap yang labelnya berbeda"),
    ("data/labeled/ragu_untuk_dibahas_answered.csv", "Keputusan diskusi tim untuk 177 komentar berlabel ragu"),
]
KODE = [
    ("notebooks/00_scraping.ipynb", "Cara data dikumpulkan (ringkasan kode scraping) dan ringkasan data mentah"),
    ("notebooks/01_data_understanding.ipynb", "Business Understanding, EDA data mentah, dan EDA data berlabel"),
    ("notebooks/02_data_preparation.ipynb", "Penggabungan, pembersihan, antrean pelabelan, Cohen's Kappa, "
                                            "penggabungan label, dan pembagian data latih dan uji"),
    ("notebooks/03_modeling.ipynb", "Skenario Dummy dan S1-S5, validasi silang, dan pengujian sekali pada data uji"),
    ("notebooks/04_evaluation.ipynb", "Analisis kesalahan, metrik per platform, kebocoran templat, "
                                      "validasi silang per video, dan temuan akhir"),
    ("src/utils.py", "Fungsi bersama: indikator heuristik judol, penanda teks tersamar, normalisasi teks, "
                     "dan penyimpan tabel/grafik"),
    ("streamlit_app.py", "Dashboard Streamlit yang menampilkan EDA dan hasil pemodelan dari folder results"),
]


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def salin_berkas() -> tuple[list, list]:
    tabel_dataset, tabel_kode = [], []
    for nomor, (asal, isi) in enumerate(DATASET, start=1):
        nama = f"{AWALAN}-DATASET-{nomor}.csv"
        tabel_dataset.append((nama, asal, isi))
    for nomor, (asal, isi) in enumerate(KODE, start=1):
        nama = f"{AWALAN}-KODEPROGRAM-{nomor}{Path(asal).suffix}"
        tabel_kode.append((nama, asal, isi))
    for nama, asal, _ in tabel_dataset + tabel_kode:
        tujuan = LUARAN / nama
        shutil.copyfile(ROOT / asal, tujuan)
        assert md5(ROOT / asal) == md5(tujuan), nama
    return tabel_dataset, tabel_kode


def paragraf(doc, teks, gaya=None, tebal=False, rata=None, ukuran=None, indent=True):
    p = doc.add_paragraph(style=gaya)
    F.tulis(p, teks, {}, tebal=tebal, ukuran=ukuran)
    if rata is not None:
        p.alignment = rata
    if not indent:
        p.paragraph_format.first_line_indent = 0
    return p


def subjudul(doc, teks):
    p = paragraf(doc, teks, tebal=True, rata=WD_ALIGN_PARAGRAPH.LEFT, indent=False)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.keep_with_next = True


def tabel(doc, kolom, baris, lebar):
    t = doc.add_table(rows=1 + len(baris), cols=len(kolom))
    F.atur_tabel(t, lebar)
    F.tandai_header(t.rows[0])
    for sel, teks in zip(t.rows[0].cells, kolom):
        sel.paragraphs[0].style = "Isi Tabel"
        sel.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        F.tulis(sel.paragraphs[0], teks, {}, ukuran=10, tebal=True)
    for baris_tabel, isi in zip(t.rows[1:], baris):
        F.baris_tidak_terpotong(baris_tabel)
        for sel, teks in zip(baris_tabel.cells, isi):
            sel.paragraphs[0].style = "Isi Tabel"
            F.tulis(sel.paragraphs[0], teks, {}, ukuran=10)
    doc.add_paragraph(style="Isi Tabel")


def kepala(doc, judul):
    paragraf(doc, judul, tebal=True, rata=WD_ALIGN_PARAGRAPH.CENTER, ukuran=14, indent=False)
    paragraf(doc, f"Final Project Data Mining Kelas C Kelompok 01\n{JUDUL}", rata=WD_ALIGN_PARAGRAPH.CENTER,
             indent=False)
    paragraf(doc, "; ".join(f"{nama} ({npm})" for nama, npm in ANGGOTA), rata=WD_ALIGN_PARAGRAPH.CENTER,
             indent=False, ukuran=11)


def buat_readme(tabel_dataset, tabel_kode) -> Path:
    doc = F.siapkan_dokumen()
    F.atur_nomor_halaman(doc.sections[0], "decimal")
    kepala(doc, "READ-ME")

    subjudul(doc, "1. Daftar berkas luaran")
    paragraf(doc, f"Laporan dikumpulkan sebagai {AWALAN}-REPORT.pdf dan tautan aplikasi Streamlit sebagai "
                  f"{AWALAN}-LINKSTREAMLIT.pdf. Dataset dan kode program dikumpulkan dengan nama luaran sesuai "
                  "panduan. Setiap berkas adalah salinan utuh dari file di repositori proyek, hanya namanya yang "
                  "berbeda. Kolom path asli menunjukkan nama dan lokasi file yang dibaca oleh kode.")
    subjudul(doc, "2. Dataset")
    paragraf(doc, "DATASET-1 sampai DATASET-4 adalah data mentah hasil pengambilan data pada 2 Desember 2026, "
                  "sebelum Data Preparation. DATASET-5 sampai DATASET-11 adalah hasil pelabelan oleh tiga anotator. "
                  "Pelabelan dilakukan manual, lalu dilanjutkan dengan bantuan LLM (Gemini) yang hasilnya "
                  "diperiksa ulang oleh anotator yang sama. File label ikut dikumpulkan karena notebook Data "
                  "Preparation membacanya untuk membentuk dataset berlabel. Identitas akun hanya tersimpan "
                  "sebagai hash.")
    tabel(doc, ["Nama luaran", "Path asli", "Isi"], [list(b) for b in tabel_dataset], [4.4, 4.4, 5.2])
    subjudul(doc, "3. Kode program")
    tabel(doc, ["Nama luaran", "Path asli", "Isi"], [list(b) for b in tabel_kode], [4.4, 4.4, 5.2])
    paragraf(doc, "Kode scraping lengkap (YouTube Data API v3 dan Playwright) disimpan sebagai arsip di folder "
                  "scraping pada repositori dan tidak perlu dijalankan ulang, karena data sudah dibekukan. "
                  "Ringkasan cara kerjanya ada di KODEPROGRAM-1. Repositori proyek: "
                  f"[[url:{LINK_REPO}|{LINK_REPO}]].")

    subjudul(doc, "4. Cara menjalankan")
    paragraf(doc, "Notebook membaca data dan fungsi bersama melalui path relatif terhadap folder proyek. Karena "
                  "itu, sebelum dijalankan setiap berkas dikembalikan ke nama dan lokasi aslinya sesuai kolom "
                  "path asli, dengan susunan folder berikut.")
    struktur = ("proyek/\n   notebooks/  (KODEPROGRAM-1 sampai 5)\n   src/utils.py  (KODEPROGRAM-6)\n"
                "   streamlit_app.py  (KODEPROGRAM-7)\n   data/raw/  (DATASET-1 sampai 4)\n"
                "   data/labeled/  (DATASET-5 sampai 11)\n   data/processed/, results/tables/, results/figures/  "
                "(dibuat oleh notebook)")
    p = paragraf(doc, struktur, gaya="Isi Tabel", indent=False)
    p.paragraph_format.left_indent = F.Cm(1.0)
    for run in p.runs:
        run.font.name = "Consolas"
        run.font.size = Pt(10)
    paragraf(doc, "Lingkungan yang dipakai adalah Python 3.14 dengan pustaka pandas 3.1.1, numpy 2.5.5, "
                  "scikit-learn 1.9.1, imbalanced-learn 0.14.2, matplotlib 3.11.2, seaborn 0.13.2, "
                  "streamlit 1.67.0, notebook 7.6.6, ipykernel 7.4.0, dan nbconvert 7.18.0. Semua proses acak "
                  "memakai seed 42. Urutan menjalankan notebook adalah sebagai berikut.")
    num_id = F.num_daftar_baru(doc)
    for teks in [
        "KODEPROGRAM-1 (00_scraping): ringkasan data mentah. Dapat dijalankan kapan saja.",
        "KODEPROGRAM-3 (02_data_preparation): pembersihan, antrean, kappa, penggabungan label, dan pembagian "
        "data latih dan uji. Membutuhkan DATASET-1 sampai 11.",
        "KODEPROGRAM-2 (01_data_understanding): EDA data mentah dan data berlabel. Dijalankan setelah "
        "KODEPROGRAM-3 karena EDA data berlabel membaca data latih.",
        "KODEPROGRAM-4 (03_modeling): skenario dan pengujian pada data uji.",
        "KODEPROGRAM-5 (04_evaluation): analisis kesalahan dan temuan akhir.",
        "KODEPROGRAM-7 (streamlit_app): dijalankan dengan perintah streamlit run streamlit_app.py dari folder "
        "proyek. Aplikasi hanya membaca tabel di folder results.",
    ]:
        p = paragraf(doc, teks, indent=False)
        ppr = p._p.get_or_add_pPr()
        numpr = F.el("w:numPr")
        numpr.append(F.el("w:ilvl", w_val=0))
        numpr.append(F.el("w:numId", w_val=num_id))
        ppr.insert(0, numpr)
        p.paragraph_format.left_indent = F.Cm(1.6)
        p.paragraph_format.first_line_indent = F.Cm(-0.6)
    paragraf(doc, "Notebook tidak menulis ulang data mentah maupun file label. File diskusi tim hanya dibuat "
                  "jika belum ada, sehingga keputusan tim yang sudah tersimpan tidak tertimpa.")
    tujuan = FOLDER / "readme_luaran.docx"
    doc.save(tujuan)
    return tujuan


def buat_link_streamlit() -> Path:
    doc = F.siapkan_dokumen()
    kepala(doc, "TAUTAN APLIKASI STREAMLIT")
    subjudul(doc, "Tautan")
    paragraf(doc, f"[[url:{LINK_STREAMLIT}|{LINK_STREAMLIT}]]", indent=False)
    subjudul(doc, "Isi aplikasi")
    paragraf(doc, "Dashboard menampilkan ringkasan metrik utama serta dua tab. Tab EDA berisi alur data dari "
                  "pengumpulan sampai pembagian data, porsi komentar judol per platform, serta porsi teks "
                  "tersamar, mention, dan duplikat per kelompok. Tab hasil pemodelan berisi F1 kelas judol pada "
                  "validasi silang dan data uji, *recall* dan *precision*, matriks kebingungan per skenario, dan F1 "
                  "per platform. Semua angka dibaca dari tabel hasil notebook yang sama dengan laporan.")
    tujuan = FOLDER / "link_streamlit.docx"
    doc.save(tujuan)
    return tujuan


if __name__ == "__main__":
    tabel_dataset, tabel_kode = salin_berkas()
    print("Disalin:", len(tabel_dataset), "dataset dan", len(tabel_kode), "kode program (hash sama)")
    print("Dibuat:", buat_readme(tabel_dataset, tabel_kode).name, buat_link_streamlit().name)
