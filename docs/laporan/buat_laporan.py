"""Membuat laporan akhir FP-DM-C-01-REPORT.docx dari tabel dan grafik di results/.

Semua angka di laporan dibaca dari results/tables/ lewat skrip ini, tidak diketik ulang.
Membutuhkan python-docx dan pandas. Setelah dibuat, field (daftar isi, daftar tabel/gambar,
nomor caption, rujukan silang) diperbarui lewat Word: buka dokumen lalu Ctrl+A, F9,
atau jalankan perbarui_field.ps1 di folder ini.
"""

from pathlib import Path

import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import format_docx as F

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parent.parent
TABEL = ROOT / "results" / "tables"
GRAFIK = ROOT / "results" / "figures"
KELUARAN = ROOT / "docs" / "luaran" / "FP-DM-C-01-REPORT.docx"

JUDUL = ("KLASIFIKASI KOMENTAR JUDI ONLINE PADA YOUTUBE DAN TIKTOK BERBAHASA INDONESIA: "
         "STUDI KETIDAKSEIMBANGAN KELAS")
ANGGOTA = [
    ("Hafidz Ridwan Cahya", "23082010093"),
    ("Fajar Ramadhandi Hidayat", "23082010099"),
    ("Muhammad Fawwaz Dhiaulhaq Hud", "23082010127"),
]
DOSEN = "Amalia Anjani Arifiyanti, S.Kom., M.Kom."


# ---------- format angka Indonesia ----------

def a(x, k=3):
    """Desimal dengan koma, k angka di belakang koma."""
    return f"{float(x):.{k}f}".replace(".", ",")


def b(x):
    """Bilangan bulat dengan titik ribuan."""
    return f"{int(round(float(x))):,}".replace(",", ".")


def pr(frac, k=1):
    """Pecahan 0-1 menjadi persen."""
    return a(float(frac) * 100, k) + "%"


def pp(persen, k=1):
    """Nilai yang sudah dalam persen."""
    return a(float(persen), k) + "%"


def ms(mean, std):
    # spasi tak-terputus agar "rata-rata ± std" tidak terpecah di akhir baris
    return f"{a(mean)}\u00a0±\u00a0{a(std)}"


def r3(x):
    return round(float(x) + 1e-12, 3)


# ---------- data dari results/ ----------

def baca(nama, **opsi):
    return pd.read_csv(TABEL / f"{nama}.csv", **opsi)


HASIL = baca("hasil_skenario").set_index("id")
LOG = baca("log_cleaning")
MENTAH = baca("eda_mentah").set_index("metrik")
ASAL = baca("asal_data_mentah")
RINGKAS_MENTAH = baca("ringkasan_data_mentah").set_index("platform")
KATEGORI = baca("eda_kategori_video")
DUA_DUA = baca("eda_2x2").set_index(["platform", "label"])
BERLABEL = baca("eda_berlabel_platform").set_index("metrik")
ANTREAN = baca("ringkasan_antrean").set_index("antrean")
KAPPA = baca("kappa").set_index("jenis")
SILANG = baca("kappa_silang").set_index("label_fajar")
KEP_OVERLAP = baca("keputusan_overlap")
RAGU = baca("keputusan_ragu").set_index("pelabel")
SPLIT = baca("distribusi_split").set_index(["split", "platform"])
FOLD = baca("fold_cv")
PLATFORM = baca("metrik_per_platform").set_index(["id", "platform"])
TEMPLAT = baca("kebocoran_templat").set_index("id")
TERDAMPAK = baca("recall_terdampak_normalisasi").set_index("id")
CV_VIDEO = baca("cv_per_video").set_index(["id", "metrik"])
CV_VIDEO_PLATFORM = baca("cv_per_video_platform").set_index(["id", "platform"])
FOLD_VIDEO = baca("fold_per_video")
CM = {i: baca(f"cm_{i}", index_col=0) for i in ["dummy", "s1", "s2", "s3", "s4", "s5"]}
ERR = {i: baca(f"error_analysis_{i}").set_index(["kelompok", "pola"]) for i in ["s1", "s2", "s3", "s4", "s5"]}
ERR_UJI_S5 = baca("error_analysis_test_s5").set_index(["kelompok", "pola"])

SKENARIO = ["dummy", "s1", "s2", "s3", "s4", "s5"]
NAMA = {"dummy": "Dummy", "s1": "S1", "s2": "S2", "s3": "S3", "s4": "S4", "s5": "S5"}


def h(i, kolom):
    return HASIL.loc[i, kolom]


def cm(i, aktual, prediksi):
    return int(CM[i].loc[f"aktual_{aktual}", f"prediksi_{prediksi}"])


def dibuang(langkah):
    return int(LOG[LOG["langkah"] == langkah]["dibuang"].sum())


def log_sesudah(langkah, platform=None):
    data = LOG[LOG["langkah"] == langkah]
    if platform:
        data = data[data["platform"] == platform]
    return int(data["baris_sesudah"].sum())


# angka turunan yang dipakai berulang
N_LATIH = int(SPLIT.xs("train")["total"].sum())
JUDOL_LATIH = int(SPLIT.xs("train")["judol"].sum())
UMUM_LATIH = int(SPLIT.xs("train")["umum"].sum())
N_UJI = int(SPLIT.xs("test")["total"].sum())
JUDOL_UJI = int(SPLIT.xs("test")["judol"].sum())
UMUM_UJI = int(SPLIT.xs("test")["umum"].sum())
BOBOT_JUDOL = N_LATIH / (2 * JUDOL_LATIH)
BOBOT_UMUM = N_LATIH / (2 * UMUM_LATIH)

# cek klaim teks terhadap data sebelum laporan ditulis
assert all(abs(h(i, "test_f1_judol") - h(i, "cv_f1_judol_mean")) <= h(i, "cv_f1_judol_std") for i in ["s2", "s3", "s4", "s5"])
assert abs(h("s1", "test_f1_judol") - h("s1", "cv_f1_judol_mean")) > h("s1", "cv_f1_judol_std")
assert abs(h("s2", "cv_f1_judol_mean") - h("s3", "cv_f1_judol_mean")) < 0.01
assert h("s4", "cv_f1_judol_mean") - h("s2", "cv_f1_judol_mean") < max(h("s4", "cv_f1_judol_std"), h("s2", "cv_f1_judol_std"))
assert h("s5", "cv_f1_judol_mean") - h("s2", "cv_f1_judol_mean") > max(h("s5", "cv_f1_judol_std"), h("s2", "cv_f1_judol_std"))
assert h("s4", "cv_pr_auc_mean") - h("s2", "cv_pr_auc_mean") > max(h("s4", "cv_pr_auc_std"), h("s2", "cv_pr_auc_std"))
assert [i for i in ["s5", "s4", "s2", "s3", "s1"]] == list(HASIL.loc[["s1", "s2", "s3", "s4", "s5"], "test_f1_judol"].sort_values(ascending=False).index)
assert int(ERR["s1"].loc[("FN", "semua"), "n"]) == JUDOL_LATIH - round(h("s1", "cv_recall_judol_mean") * JUDOL_LATIH)


# ---------- penyusun dokumen ----------

S = {}


def mulai(rujukan_akhir, persamaan_akhir):
    S.clear()
    S.update(doc=F.siapkan_dokumen(), bab=0, nomor={}, rujukan={}, rujukan_akhir=rujukan_akhir,
             persamaan={}, label_persamaan={}, persamaan_akhir=persamaan_akhir)


def doc():
    return S["doc"]


def ganti_label_persamaan(teks):
    for label, nomor in S["persamaan_akhir"].items():
        teks = teks.replace("{eq:" + label + "}", f"({nomor})")
    return teks


def par(teks, gaya=None):
    p = doc().add_paragraph(style=gaya)
    F.tulis(p, ganti_label_persamaan(teks), S["rujukan_akhir"])
    return p


def h1(judul, bernomor=True):
    S["bab"] += 1 if bernomor else 0
    p = doc().add_paragraph(style="Heading 1")
    if bernomor:
        p.add_run().add_break(WD_BREAK.LINE)
    else:
        numpr = F.el("w:numPr")
        numpr.append(F.el("w:ilvl", w_val=0))
        numpr.append(F.el("w:numId", w_val=0))
        p._p.get_or_add_pPr().insert(0, numpr)
    p.add_run(judul)


def h2(judul):
    doc().add_paragraph(judul, style="Heading 2")


def h3(judul):
    doc().add_paragraph(judul, style="Heading 3")


def daftar(butir, huruf=False):
    num_id = F.num_daftar_baru(doc(), huruf=huruf)
    for teks in butir:
        p = par(teks)
        ppr = p._p.get_or_add_pPr()
        numpr = F.el("w:numPr")
        numpr.append(F.el("w:ilvl", w_val=0))
        numpr.append(F.el("w:numId", w_val=num_id))
        ppr.insert(0, numpr)
        p.paragraph_format.left_indent = Cm(F.INDENT_CM + 0.6)
        p.paragraph_format.first_line_indent = Cm(-0.6)


def caption(jenis, judul, label):
    bab = S["bab"]
    kunci = (jenis, bab)
    S["nomor"][kunci] = S["nomor"].get(kunci, 0) + 1
    nomor = S["nomor"][kunci]
    bookmark = f"ref_{label}"
    tampil = f"{jenis} {bab}.{nomor}"
    S["rujukan"][label] = (bookmark, tampil)
    p = doc().add_paragraph(style="Caption")

    def isi():
        p.add_run(f"{jenis} {bab}.")
        F.tambah_field(p, f"SEQ {jenis} \\* ARABIC \\s 1", str(nomor))

    F.tambah_bookmark(p, bookmark, isi)
    F.tulis(p, " " + judul, S["rujukan_akhir"])
    return p


def tabel(label, judul, kolom, baris, lebar, rata=None, ukuran=11, utuh=True):
    cap = caption("Tabel", judul, label)
    cap.paragraph_format.keep_with_next = True
    cap.paragraph_format.space_before = Pt(12)
    rata = rata or ["l"] + ["c"] * (len(kolom) - 1)
    peta_rata = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}
    t = doc().add_table(rows=1 + len(baris), cols=len(kolom))
    F.atur_tabel(t, lebar)
    F.tandai_header(t.rows[0])
    for sel, teks in zip(t.rows[0].cells, kolom):
        p = sel.paragraphs[0]
        p.style = "Isi Tabel"
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        F.tulis(p, teks, S["rujukan_akhir"], ukuran=ukuran, tebal=True)
        p.paragraph_format.keep_with_next = True
    for indeks, isi_baris in enumerate(baris, start=1):
        baris_tabel = t.rows[indeks]
        F.baris_tidak_terpotong(baris_tabel)
        terakhir = indeks == len(baris)
        if isinstance(isi_baris, str):
            # baris kelompok: satu sel selebar tabel
            sel = baris_tabel.cells[0].merge(baris_tabel.cells[-1])
            p = sel.paragraphs[0]
            p.style = "Isi Tabel"
            F.tulis(p, isi_baris, S["rujukan_akhir"], ukuran=ukuran, tebal=True)
            p.paragraph_format.keep_with_next = True
            continue
        for sel, teks, r in zip(baris_tabel.cells, isi_baris, rata):
            p = sel.paragraphs[0]
            p.style = "Isi Tabel"
            p.alignment = peta_rata[r]
            F.tulis(p, str(teks), S["rujukan_akhir"], ukuran=ukuran)
            p.paragraph_format.keep_with_next = utuh and not terakhir
    jarak = doc().add_paragraph(style="Isi Tabel")
    jarak.paragraph_format.space_after = Pt(6)


def gambar(label, judul, path, lebar_cm):
    p = doc().add_paragraph(style="Gambar")
    p.add_run().add_picture(str(path), width=Cm(lebar_cm))
    cap = caption("Gambar", judul, label)
    cap.paragraph_format.space_after = Pt(12)


def persamaan(label, isi_math):
    bab = S["bab"]
    S["persamaan"][bab] = S["persamaan"].get(bab, 0) + 1
    nomor = f"{bab}.{S['persamaan'][bab]}"
    S["label_persamaan"][label] = nomor
    F.tambah_persamaan(doc(), isi_math, nomor)


def tengah(teks, ukuran=12, tebal=True, sebelum=0, sesudah=0):
    p = doc().add_paragraph(style="Sampul")
    p.paragraph_format.space_before = Pt(sebelum)
    p.paragraph_format.space_after = Pt(sesudah)
    F.tulis(p, teks, {}, ukuran=ukuran, tebal=tebal)
    return p


# ---------- isi laporan ----------

def sampul():
    tengah("LAPORAN FINAL PROJECT", 14)
    tengah("MATA KULIAH DATA MINING", 14, sesudah=24)
    tengah(JUDUL, 14, sesudah=30)
    logo = doc().add_paragraph(style="Gambar")
    logo.add_run().add_picture(str(FOLDER / "logo_upn.png"), width=Cm(5.0))
    tengah("Dosen Pengampu:", tebal=False, sebelum=30)
    tengah(DOSEN, sesudah=18)
    tengah("Disusun oleh:", tebal=False)
    tengah("Kelas C, Kelompok 01", sesudah=6)
    t = doc().add_table(rows=len(ANGGOTA), cols=2)
    F.atur_tabel(t, [7.6, 3.4], garis=False)
    for baris, (nama, npm) in zip(t.rows, ANGGOTA):
        for sel, teks in zip(baris.cells, [nama, npm]):
            p = sel.paragraphs[0]
            p.style = "Sampul"
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            F.tulis(p, teks, {}, tebal=False)
    tengah("PROGRAM STUDI SISTEM INFORMASI", sebelum=48)
    tengah("FAKULTAS ILMU KOMPUTER")
    tengah("UNIVERSITAS PEMBANGUNAN NASIONAL “VETERAN”\nJAWA TIMUR")
    tengah("2026")


def halaman_daftar():
    for judul, instruksi in [
        ("DAFTAR ISI", 'TOC \\o "1-3" \\h \\z \\u'),
        ("DAFTAR TABEL", 'TOC \\h \\z \\c "Tabel"'),
        ("DAFTAR GAMBAR", 'TOC \\h \\z \\c "Gambar"'),
    ]:
        doc().add_paragraph(judul, style="Judul Depan")
        p = doc().add_paragraph(style="Isi Tabel")
        F.tambah_field(p, instruksi, "Perbarui field (F9) untuk menampilkan daftar.")


def bab_1():
    h1("PENDAHULUAN")
    h2("Latar Belakang")
    par("Kolom komentar media sosial di Indonesia kini menjadi saluran promosi judi online (judol). Kementerian "
        "Komunikasi dan Digital (Kemkomdigi) mencatat lonjakan komentar spam judol sebesar 128 persen dan menemukan "
        "bahwa komentar tersebut disebarkan bot otomatis yang memantau akun dengan interaksi tinggi (Kementerian "
        "Komunikasi dan Digital, 2026). Pemantauan Kemkomdigi juga menunjukkan bahwa sebaran komentar spam judol "
        "terbanyak ada di TikTok (35 persen), disusul Facebook (28 persen), Instagram (22 persen), YouTube "
        "(10 persen), dan X (5 persen) (Sirait, 2026). Pakar keamanan siber menilai serbuan ini sebagai operasi "
        "terorganisasi, dengan bot atau akun bayangan yang dikendalikan terpusat untuk menyebarkan tautan ke ribuan "
        "unggahan (Subekti, 2026). Pada September 2026, Bareskrim Polri mengungkap jaringan judi daring yang "
        "memakai spam komentar untuk mengarahkan pengguna ke situs perjudian (Ramadhan, 2026).")
    par("Pemerintah menegaskan bahwa intervensi terhadap kolom komentar berada di tangan platform, dan meminta "
        "platform memperkuat moderasi, deteksi bot, dan penyaringan spam (Haryanto, 2026; Sudoyo, 2026). Karena "
        "komentar promosi dikirim secara otomatis dalam jumlah besar, pemeriksaan satu per satu oleh manusia tidak "
        "sebanding dengan volumenya. Moderasi membutuhkan deteksi otomatis di tingkat komentar, yaitu memutuskan "
        "apakah sebuah komentar merupakan promosi judol atau bukan. Keputusan seperti ini termasuk masalah "
        "klasifikasi teks.")
    par("Beberapa penelitian di Indonesia sudah membangun model deteksi komentar promosi judol. Nagalay dkk. (2025) "
        "mengklasifikasikan 2.708 komentar YouTube berlabel manual dengan Random Forest, menggabungkan TF-IDF dengan "
        "fitur anomali dan perilaku, serta menerapkan SMOTE pada data latih, dan memperoleh F1 kelas judol 0,89. "
        "Aldi Pratama dkk. (2026) memakai 10.230 komentar YouTube dengan representasi TF-IDF dan melaporkan akurasi "
        "97,16 persen untuk Support Vector Machine. Kedua penelitian tersebut melaporkan kinerja model akhir. "
        "Penelitian ini mengambil sudut yang berbeda, yaitu mengukur seberapa besar ketidakseimbangan kelas "
        "memengaruhi deteksi dan membandingkan cara menanganinya melalui pembanding yang hanya berbeda satu faktor.")
    tersamar_min = min(DUA_DUA.loc[("youtube", "judol"), "porsi_tersamar"], DUA_DUA.loc[("tiktok", "judol"), "porsi_tersamar"])
    par("Dalam data nyata, komentar promosi judol adalah kelas minoritas. Pada data yang timpang, model klasifikasi "
        "cenderung condong ke kelas mayoritas, sehingga akurasi dapat tinggi meskipun sebagian besar anggota kelas "
        "minoritas salah diklasifikasikan (He & Garcia, 2009). Ketidakseimbangan ini dapat ditangani di level "
        "algoritma, misalnya dengan memberi bobot lebih besar pada kesalahan kelas minoritas, atau di level data, "
        "misalnya dengan membuat sampel sintetis kelas minoritas melalui SMOTE (Chawla dkk., 2002; He & Garcia, "
        "2009). Masalah lain datang dari cara pelaku menulis promosi. Nama situs sering disamarkan dengan huruf "
        "bergaya Unicode, huruf mirip dari aksara lain, atau huruf yang dipisah spasi, sehingga kata yang sama "
        f"tampil dalam banyak bentuk. Pada data penelitian ini, sedikitnya {pr(tersamar_min)} komentar judol di "
        "setiap platform memakai bentuk tersamar tersebut.")
    par("Berdasarkan kondisi tersebut, penelitian ini mengklasifikasikan komentar YouTube dan TikTok berbahasa "
        "Indonesia ke dalam kelas judol dan umum, dengan ketidakseimbangan kelas sebagai objek kajian. Hasil yang "
        "dituju bukan sekadar model dengan skor tertinggi, melainkan temuan tentang dampak ketidakseimbangan kelas "
        "dan rekomendasi penanganannya untuk data komentar media sosial berbahasa Indonesia.")

    h2("Rumusan Masalah")
    par("Rumusan masalah penelitian ini adalah sebagai berikut.")
    daftar([
        "Seberapa besar dampak ketidakseimbangan kelas terhadap kemampuan model mendeteksi komentar judol jika "
        "tidak ditangani (RQ1)?",
        "Untuk data ini, mana yang lebih efektif antara penanganan di level algoritma (pembobotan kelas) dan di "
        "level data (SMOTE), dan berapa besar pertukaran (*trade-off*) antara *recall* dan *precision* kelas judol "
        "yang harus dibayar (RQ2)?",
        "Dengan penanganan terbaik, apakah pilihan algoritma klasifikasi memberi perbedaan yang berarti (RQ3)?",
        "Apakah normalisasi teks tersamar meningkatkan kemampuan model mendeteksi komentar judol yang disamarkan "
        "(RQ tambahan)?",
    ])
    par("Rumusan keempat bersifat bersyarat. Rumusan ini baru diuji setelah eksplorasi data berlabel dan analisis "
        "kesalahan skenario awal menunjukkan bahwa komentar judol tersamar banyak lolos dari deteksi.")

    h2("Tujuan")
    par("Tujuan penelitian ini adalah sebagai berikut.")
    daftar([
        "Mengukur dampak ketidakseimbangan kelas terhadap deteksi komentar judol dengan membandingkan model tanpa "
        "penanganan terhadap pembanding acuan.",
        "Membandingkan pembobotan kelas dan SMOTE, serta mengukur pertukaran *recall* dan *precision* kelas judol "
        "yang menyertainya.",
        "Menguji apakah penggantian algoritma, dengan penanganan ketidakseimbangan yang sama, mengubah kinerja "
        "secara berarti.",
        "Menguji pengaruh normalisasi teks tersamar terhadap deteksi komentar judol yang disamarkan.",
        "Menyusun rekomendasi penanganan ketidakseimbangan kelas untuk deteksi komentar promosi judol berbahasa "
        "Indonesia.",
    ])

    h2("Kesesuaian Task Data Mining")
    par("Masalah ini diselesaikan dengan task klasifikasi biner. Target penelitian berupa kategori per komentar, "
        "yaitu judol sebagai kelas positif dan umum sebagai kelas negatif, dan keputusan moderasi juga diambil per "
        "komentar, yaitu ditandai atau dibiarkan. Label kelas dapat dibuat oleh anotator manusia, sehingga tersedia "
        "acuan benar dan salah untuk mengukur kinerja model. Analisis klaster tidak dipilih karena tidak memiliki "
        "acuan label untuk mengukur ketepatan pengelompokan, sedangkan aturan asosiasi ditujukan untuk menemukan pola "
        "kemunculan bersama antar-item, bukan untuk memutuskan kelas setiap teks.")

    h2("Batasan Masalah")
    par("Batasan masalah penelitian ini adalah sebagai berikut.")
    daftar([
        "Objek penelitian adalah teks komentar berbahasa Indonesia, termasuk bahasa gaul dan campuran istilah "
        "asing. Komentar yang kalimat utamanya bukan bahasa Indonesia atau tidak bermakna dikeluarkan dari dataset.",
        "Data berasal dari satu kali pengambilan pada 2 Desember 2026 dan tidak ditambah setelahnya. Fitur model "
        "hanya teks komentar, tanpa gambar, profil akun, tautan tujuan, maupun informasi platform.",
        "Video dipilih secara terarah (*purposive*), sehingga porsi komentar judol di dataset tidak mewakili porsi "
        "judol di seluruh YouTube maupun TikTok.",
        "Representasi teks dibatasi pada TF-IDF kata 1-2 gram dengan model linear, yaitu regresi logistik dan "
        "Support Vector Machine linear, yang memakai parameter bawaan pustaka. Pembelajaran mendalam, *ensemble*, "
        "dan penyetelan *hyperparameter* tidak dicakup.",
        "Penanganan ketidakseimbangan yang dibandingkan adalah pembobotan kelas dan SMOTE, dengan ambang keputusan "
        "tetap 0,5.",
        "Aplikasi Streamlit hanya menampilkan hasil EDA dan hasil pemodelan, tanpa layanan prediksi.",
    ])


def bab_2():
    h1("METODOLOGI")
    h2("Alur Penelitian")
    par("Penelitian ini mengikuti kerangka Cross-Industry Standard Process for Data Mining (CRISP-DM) yang terdiri "
        "atas enam fase, yaitu Business Understanding, Data Understanding, Data Preparation, Modeling, Evaluation, "
        "dan Deployment (Schröer dkk., 2021). Pengerjaannya dibagi ke dalam lima Jupyter Notebook, masing-masing "
        "untuk pengumpulan data, Data Understanding, Data Preparation, Modeling, dan Evaluation, serta satu "
        "aplikasi Streamlit untuk fase Deployment. Notebook saling terhubung melalui tabel hasil yang disimpan, "
        "sehingga setiap proses di laporan ini dapat ditelusuri ke kode programnya. Alur penelitian ditunjukkan "
        "pada [[ref:g_crisp]].")
    gambar("g_crisp", "Alur penelitian berdasarkan CRISP-DM", FOLDER / "diagram_crispdm.png", 14.0)
    par("CRISP-DM bersifat iteratif, sehingga pengerjaan dapat kembali ke fase sebelumnya (Schröer dkk., 2021). "
        "Pada penelitian ini, label kelas baru tersedia setelah pelabelan di fase Data Preparation. Karena itu, "
        "eksplorasi data berlabel dilakukan sebagai putaran kedua Data Understanding, dan angka yang memengaruhi "
        "keputusan pemodelan pada putaran ini hanya dihitung dari data latih.")

    h2("Business Understanding")
    par("Fase ini menetapkan masalah, tujuan, dan ukuran keberhasilan penelitian seperti yang diuraikan pada BAB I. "
        "Ukuran keberhasilannya adalah setiap rumusan masalah terjawab dengan bukti dari pembanding yang adil, "
        "termasuk jika jawabannya menunjukkan bahwa suatu teknik tidak membantu. F1 kelas judol ditetapkan sebagai "
        "metrik utama karena dalam moderasi kedua jenis kesalahan sama-sama merugikan. Komentar judol yang lolos "
        "(negatif palsu) tetap terlihat penonton, sedangkan komentar wajar yang ditandai (positif palsu) mengganggu "
        "pengguna biasa.")

    h2("Data Understanding")
    h3("Sumber Data")
    yt_all = ASAL[(ASAL["platform"] == "youtube") & (ASAL["asal"] == "mode all")].iloc[0]
    yt_tgt = ASAL[(ASAL["platform"] == "youtube") & (ASAL["asal"] == "mode targeted")].iloc[0]
    tt_pro = ASAL[(ASAL["platform"] == "tiktok") & (ASAL["asal"] == "scraper proyek")].iloc[0]
    tt_rek = ASAL[(ASAL["platform"] == "tiktok") & (ASAL["asal"] == "scraper rekan")].iloc[0]
    par("Dataset dikumpulkan sendiri oleh tim melalui pengambilan data (*scraping*) pada 2 Desember 2026 dari dua "
        "platform, kemudian dibekukan tanpa penambahan data. Ringkasan sumber data ditunjukkan pada [[ref:t_sumber]].")
    tabel("t_sumber", "Sumber data penelitian",
          ["Platform", "Cara pengumpulan", "Pemilihan video", "Video", "Komentar"],
          [["YouTube", "YouTube Data API v3 resmi (Google for Developers, t.t.)",
            "Mode umum memakai kueri topik umum (berita, olahraga, hiburan, gim, musik, edukasi). Mode bertarget "
            "memeriksa sampel komentar video kandidat, lalu memanen video dengan indikator judol terbanyak.",
            b(RINGKAS_MENTAH.loc["youtube", "video_berkomentar"]), b(RINGKAS_MENTAH.loc["youtube", "baris_komentar"])],
           ["TikTok", "Halaman web publik dengan Playwright tanpa login (Microsoft, t.t.)",
            "Kueri jargon judol (antara lain maxwin, rtp, gacor, scatter, togel) dan beberapa topik umum.",
            b(RINGKAS_MENTAH.loc["tiktok", "video_berkomentar"]), b(RINGKAS_MENTAH.loc["tiktok", "baris_komentar"])]],
          [1.8, 3.2, 5.3, 1.4, 2.3], rata=["l", "l", "l", "c", "c"])
    par(f"Pada YouTube, {b(yt_all['baris_komentar'])} komentar berasal dari {b(yt_all['video_berkomentar'])} video "
        f"mode umum dan {b(yt_tgt['baris_komentar'])} komentar dari {b(yt_tgt['video_berkomentar'])} video mode "
        f"bertarget. Pada TikTok, {b(tt_pro['baris_komentar'])} komentar berasal dari "
        f"{b(tt_pro['video_berkomentar'])} video hasil scraper utama dan {b(tt_rek['baris_komentar'])} komentar dari "
        f"{b(tt_rek['video_berkomentar'])} video hasil scraper salah satu anggota tim. Kata kunci judol hanya dipakai "
        "untuk memilih video. Seluruh komentar pada video terpilih diambil apa adanya, dan label tidak pernah dibuat "
        "dari kata kunci. Karena cara pemilihan video kedua platform berbeda, porsi judol antar-platform sebagian "
        "dipengaruhi cara pengambilan data, bukan semata sifat platform.")
    h3("Etika dan Privasi")
    par("Data YouTube diambil melalui API resmi. Data TikTok diambil dari halaman publik dengan peramban berjendela, "
        "kecepatan dibatasi, tanpa teknik untuk mengelabui sistem anti-bot, dan CAPTCHA diselesaikan manusia. "
        "Pengambilan data TikTok tidak melalui API resmi, sehingga ada risiko terhadap ketentuan layanan platform. "
        "Data dipakai untuk keperluan akademik nonkomersial atas persetujuan dosen pengampu. Identitas akun hanya "
        "disimpan dalam bentuk hash SHA-256 bersalt, dan dataset gabungan untuk pemodelan tidak membawa kolom "
        "identitas, nama pengguna, maupun foto.")
    h3("Eksplorasi Data")
    par("Eksplorasi data (EDA) dilakukan dua kali. Putaran pertama pada data mentah per platform mengukur jumlah "
        "komentar, teks kosong, duplikat, panjang teks, porsi balasan, huruf bergaya Unicode, huruf mirip dari "
        "aksara Sirilik atau Yunani, perkiraan teks bukan bahasa Indonesia, dan konsentrasi komentar per video. Pada "
        "putaran ini label belum tersedia, sehingga gambaran awal komentar judol diperoleh dari indikator heuristik "
        "berbasis kata kunci dan pola nama situs. Angka indikator ini bukan label dan tidak dipakai sebagai fitur "
        "model. Putaran kedua dilakukan setelah pelabelan dan membandingkan empat kelompok, yaitu judol YouTube, "
        "umum YouTube, judol TikTok, dan umum TikTok.")

    h2("Data Preparation")
    h3("Penggabungan dan Pembersihan")
    par("Data kedua platform digabung menjadi satu tabel. Fitur model hanya diambil dari teks komentar asli. "
        "Informasi platform, video, dan kueri disimpan sebagai metadata untuk analisis, stratifikasi, dan evaluasi "
        "per platform, tetapi tidak dipakai sebagai fitur karena kueri jargon TikTok hampir identik dengan label "
        "sehingga dapat menjadi jalan pintas bagi model. Data disiapkan dengan urutan berikut.")
    daftar([
        "Membuang komentar yang teksnya kosong atau hanya berisi spasi.",
        "Membuang duplikat. Teks dibandingkan setelah diubah ke huruf kecil dan spasinya dirapikan. Duplikat dibuang "
        "secara global lintas platform dengan prioritas YouTube lalu TikTok, dan kemunculan pertama dipertahankan.",
        "Melabeli komentar yang tersisa.",
        "Membuang komentar berlabel buang.",
        "Membagi data menjadi data latih dan data uji.",
    ])
    par("Duplikat dibuang sebelum pelabelan dan pembagian data. Urutan ini mencegah komentar yang sama muncul di "
        "data latih dan data uji sekaligus, sekaligus menghemat tenaga pelabelan. Jumlah baris sebelum dan sesudah "
        "setiap langkah dicatat dalam log pembersihan.")
    h3("Definisi Label dan Proses Pelabelan")
    par("Label ditentukan berdasarkan definisi pada [[ref:t_label]].")
    tabel("t_label", "Definisi label",
          ["Label", "Definisi", "Contoh pola"],
          [["judol", "Komentar yang mempromosikan judi online, yaitu menyebut atau mengarahkan ke situs, akun, atau "
            "agen judi, klaim menang atau penarikan dana yang mengarah ke tempat bermain, dan ajakan mengecek bio, "
            "termasuk yang disamarkan.", "Nama situs berhuruf bergaya atau berangka, mention akun disertai "
            "testimoni menang"],
           ["umum", "Semua komentar lain, termasuk yang membahas atau mengkritik judol tanpa promosi, spam bukan "
            "judi, pertanyaan keuangan, dan istilah jackpot dalam gim bukan judi.", "Kritik terhadap judol, "
            "pertanyaan deposito bank"],
           ["buang", "Komentar yang kalimat utamanya bukan bahasa Indonesia atau tidak bermakna.", "Kalimat "
            "berbahasa asing, karakter acak"],
           ["ragu", "Komentar yang belum dapat diputuskan dan dibahas bersama.", "Kode referral, mention berhuruf "
            "janggal"]],
          [1.6, 7.6, 4.8], rata=["l", "l", "l"])
    par("Komentar bersih diacak dengan seed 42. Sebanyak 150 komentar dipisahkan sebagai sampel tumpang tindih "
        "(*overlap*) untuk mengukur kesepakatan antar-anotator, dan sisanya dibagi secara terstratifikasi per "
        f"platform menjadi tiga antrean berisi {b(ANTREAN.loc['hafidz', 'total'])}, {b(ANTREAN.loc['fajar', 'total'])}, "
        f"dan {b(ANTREAN.loc['fawwaz', 'total'])} komentar. Sampel overlap diambil separuh dari komentar "
        "berindikator dan separuh dari komentar tanpa indikator, dengan proporsi platform terjaga. Komposisi ini "
        "dipilih agar kesepakatan tidak didominasi kelas umum. Indikator hanya dipakai untuk memilih sampel, dan "
        "nilainya tidak ditampilkan kepada anotator.")
    par("Pelabelan dilakukan oleh tiga anggota tim sebagai anotator. Setiap anotator melabeli secara manual "
        "sekurang-kurangnya sekitar 1.500 komentar dari antreannya. Sisa antrean dilanjutkan dengan bantuan LLM, "
        "yaitu Gemini, melalui *few-shot prompting*. Gemini diberi label manual anotator tersebut beserta panduan "
        "pelabelan, lalu diminta mengusulkan label untuk baris yang masih kosong. Semua label usulan Gemini kemudian "
        "diperiksa ulang dan dikoreksi oleh anotator yang sama, sehingga setiap label akhir telah disetujui manusia. "
        "Anotasi berbantuan LLM sudah dikaji dalam penelitian anotasi teks (Gilardi dkk., 2023), tetapi dalam "
        "penelitian ini LLM hanya berperan sebagai alat bantu, bukan pelabel mandiri. Tidak ada penanda per baris "
        "yang membedakan label yang dibuat langsung dari label yang awalnya diusulkan Gemini.")
    par("Komentar overlap dilabeli secara manual penuh oleh Fajar dan Fawwaz secara terpisah tanpa diskusi. Hafidz "
        "tidak ikut menilai karena menyiapkan sampel dan menghitung kesepakatan, lalu menjadi penengah saat perbedaan "
        "label dibahas. Komentar berlabel ragu tidak langsung dibuang. Seluruhnya dibahas bersama dan diputuskan "
        "menjadi judol, umum, atau buang.")
    h3("Validasi Label")
    par("Kesepakatan antar-anotator pada sampel overlap diukur dengan Cohen's Kappa (Cohen, 1960), yang mengoreksi "
        "kesepakatan yang mungkin terjadi secara kebetulan.")
    persamaan("kappa", F.m_teks("κ") + F.m_teks("=") + F.m_pecahan(
        F.m_sub(F.m_teks("p"), F.m_teks("o")) + F.m_teks("−") + F.m_sub(F.m_teks("p"), F.m_teks("e")),
        F.m_teks("1") + F.m_teks("−") + F.m_sub(F.m_teks("p"), F.m_teks("e"))))
    par("Pada Persamaan {eq:kappa}, *p*~{o} adalah proporsi komentar yang diberi label sama oleh kedua anotator, "
        "sedangkan *p*~{e} adalah proporsi kesepakatan yang diharapkan secara kebetulan berdasarkan sebaran label "
        "masing-masing anotator. Kappa dihitung untuk empat kategori (judol, umum, buang, ragu) dan untuk versi biner "
        "yang hanya memuat komentar berlabel judol atau umum dari kedua anotator. Nilainya ditafsirkan dengan skala "
        "Landis dan Koch (1977), yaitu 0,61-0,80 kuat dan 0,81-1,00 hampir sempurna. Kappa ini hanya mengukur "
        "kesepakatan pada komentar yang dilabeli manual penuh, bukan kualitas bagian yang dibantu LLM.")
    h3("Pembagian Data")
    par("Dataset berlabel dibagi menjadi 80 persen data latih dan 20 persen data uji secara terstratifikasi "
        "berdasarkan gabungan label dan platform, dengan seed 42. Stratifikasi gabungan ini menjaga porsi judol "
        "setiap platform tetap sama di data latih dan data uji, karena porsi judol YouTube dan TikTok berbeda cukup "
        "jauh. Semua skenario memakai pembagian yang sama. Alur data dari pengumpulan sampai pembagian ditunjukkan "
        "pada [[ref:g_alur]].")
    gambar("g_alur", "Alur data dari pengumpulan sampai pembagian data", FOLDER / "diagram_alur_data.png", 7.6)
    h3("Pencegahan Kebocoran Data")
    par("Kebocoran data terjadi ketika informasi dari data evaluasi ikut memengaruhi pelatihan, sehingga kinerja "
        "yang dilaporkan lebih tinggi dari kinerja sebenarnya (Kaufman dkk., 2012). Penelitian ini mencegahnya dengan "
        "tiga aturan. Pertama, duplikat dibuang sebelum pembagian data. Kedua, semua langkah yang belajar dari data, "
        "yaitu TF-IDF dan SMOTE, ditempatkan di dalam *pipeline* sehingga hanya dilatih pada data latih atau lipatan "
        "latih validasi silang. Untuk SMOTE dipakai *pipeline* dari pustaka imbalanced-learn agar sampel sintetis "
        "hanya dibuat di lipatan latih (Lemaître dkk., 2017). Ketiga, data uji hanya dibuka satu kali setelah daftar "
        "skenario dikunci, dan tidak dipakai untuk memilih skenario, ambang keputusan, maupun arah analisis "
        "berikutnya.")

    h2("Modeling")
    h3("Representasi Teks")
    par("Teks komentar diubah menjadi vektor TF-IDF kata dengan unigram dan bigram (Salton & Buckley, 1988). Bobot "
        "setiap term *t* pada komentar *d* dihitung dengan Persamaan {eq:tfidf} dan {eq:idf}, sesuai implementasi "
        "scikit-learn (Pedregosa dkk., 2011).")
    persamaan("tfidf", F.m_teks("tfidf") + F.m_kurung(F.m_teks("t,d")) + F.m_teks("=") + F.m_teks("tf")
              + F.m_kurung(F.m_teks("t,d")) + F.m_teks("×") + F.m_teks("idf") + F.m_kurung(F.m_teks("t")))
    persamaan("idf", F.m_teks("idf") + F.m_kurung(F.m_teks("t")) + F.m_teks("=") + F.m_fungsi("ln", F.m_kurung(
        F.m_pecahan(F.m_teks("1+n"), F.m_teks("1+df") + F.m_kurung(F.m_teks("t"))))) + F.m_teks("+1"))
    par("Pada persamaan tersebut, tf(*t*,*d*) adalah jumlah kemunculan term *t* pada komentar *d*, *n* adalah jumlah "
        "komentar latih, dan df(*t*) adalah jumlah komentar latih yang memuat *t*. Setiap vektor kemudian "
        "dinormalisasi dengan norma L2. Parameter lain mengikuti nilai bawaan, termasuk pengubahan ke huruf kecil dan "
        "frekuensi dokumen minimum 1, agar nama situs yang jarang muncul tidak terbuang.")
    h3("Algoritma Klasifikasi")
    par("Model utama adalah regresi logistik (*logistic regression*), yang memodelkan peluang sebuah komentar "
        "termasuk judol dengan Persamaan {eq:logistik} (James dkk., 2021).")
    persamaan("logistik", F.m_teks("P") + F.m_kurung(F.m_teks("y=1") + F.m_teks("|", tegak=True) + F.m_teks("x"))
              + F.m_teks("=") + F.m_pecahan(F.m_teks("1"), F.m_teks("1+") + F.m_pangkat(
                  F.m_teks("e", tegak=True), F.m_teks("−") + F.m_kurung(F.m_teks("w·x+b")))))
    par("Dalam persamaan ini, *x* adalah vektor TF-IDF komentar, *w* adalah bobot setiap term, dan *b* adalah "
        "intersep. Komentar diprediksi judol jika peluangnya minimal 0,5. Regresi logistik dipilih sebagai model "
        "dasar karena bobot setiap kata dapat dibaca dan peluang yang dihasilkannya dapat dipakai untuk menghitung "
        "PR-AUC. Sebagai pembanding dipakai Support Vector Machine linear (LinearSVC), yang mencari bidang pemisah "
        "dengan margin terbesar dan umum dipakai untuk teks berdimensi tinggi dan jarang (Joachims, 1998). "
        "Implementasinya memakai pustaka LIBLINEAR melalui scikit-learn (Fan dkk., 2008). Kedua model memakai "
        "parameter bawaan, dengan iterasi maksimum regresi logistik 1.000 dan seed 42.")
    h3("Penanganan Ketidakseimbangan Kelas")
    par("Penanganan di level algoritma dilakukan dengan pembobotan kelas seimbang, yaitu opsi *balanced* pada "
        "scikit-learn. Bobot setiap kelas *k* dihitung dengan Persamaan {eq:bobot} (scikit-learn developers, 2026).")
    persamaan("bobot", F.m_sub(F.m_teks("w"), F.m_teks("k")) + F.m_teks("=") + F.m_pecahan(
        F.m_teks("n"), F.m_teks("K×") + F.m_sub(F.m_teks("n"), F.m_teks("k"))))
    par("Dalam persamaan ini, *n* adalah jumlah sampel latih, *K* adalah jumlah kelas (dua), dan *n*~{k} adalah "
        "jumlah sampel kelas *k*. Dengan pembobotan ini, kesalahan pada kelas judol yang sedikit mendapat penalti "
        "lebih besar dalam fungsi kerugian. Penanganan di level data dilakukan dengan SMOTE (Chawla dkk., 2002), yang "
        "membuat sampel judol sintetis di ruang fitur melalui interpolasi antara sampel judol *x*~{i} dan salah satu "
        "dari *k* tetangga judol terdekatnya *x*~{zi} (Persamaan {eq:smote}).")
    persamaan("smote", F.m_sub(F.m_teks("x"), F.m_teks("baru", tegak=True)) + F.m_teks("=") + F.m_sub(F.m_teks("x"), F.m_teks("i"))
              + F.m_teks("+λ") + F.m_kurung(F.m_sub(F.m_teks("x"), F.m_teks("zi")) + F.m_teks("−")
                                            + F.m_sub(F.m_teks("x"), F.m_teks("i")))
              + F.m_teks(",  λ∈") + F.m_teks("[0,1]", tegak=True))
    par("Penelitian ini memakai *k* = 5. SMOTE hanya berjalan di dalam lipatan latih validasi silang dan tidak "
        "pernah menghasilkan teks komentar maupun file dataset baru. *Random undersampling* tidak dipilih karena "
        "membuang sebagian besar komentar umum yang asli.")
    h3("Desain Skenario")
    par("Skenario disusun bertahap dengan prinsip satu faktor pembeda antara setiap skenario dan pembandingnya. Semua "
        "skenario memakai data, lipatan validasi silang, seed, dan metrik yang sama. Daftar skenario ditunjukkan pada "
        "[[ref:t_skenario]], dan urutan pengerjaannya pada [[ref:g_skenario]].")
    tabel("t_skenario", "Daftar skenario eksperimen",
          ["Skenario", "Perlakuan", "Pembanding", "Faktor yang diubah", "RQ"],
          [["Dummy", "Selalu menebak kelas mayoritas (umum)", "-", "Acuan bawah", "RQ1"],
           ["S1", "TF-IDF + regresi logistik tanpa penanganan", "Dummy", "- (dasar)", "RQ1"],
           ["S2", "S1 + pembobotan kelas seimbang", "S1", "Pembobotan kelas", "RQ2"],
           ["S3", "S1 + SMOTE di lipatan latih", "S1, lalu S2", "Resampling", "RQ2"],
           ["S4", "S2 dengan LinearSVC", "S2", "Algoritma", "RQ3"],
           ["S5", "S2 + normalisasi teks tersamar", "S2", "Prapemrosesan", "RQ tambahan"]],
          [1.8, 4.5, 2.4, 3.1, 2.2], rata=["l", "l", "l", "l", "l"])
    par("Skenario S1 sampai S3 dijalankan lebih dulu. Penanganan terbaik dipilih dari F1 kelas judol rata-rata "
        "validasi silang, bukan dari data uji. Jika selisih F1 dua skenario lebih kecil dari simpangan baku "
        "terbesar di antara keduanya, keduanya dianggap tidak berbeda berarti dan dipilih yang lebih sederhana. S4 "
        "dan S5 dibangun di atas penanganan terbaik. S5 hanya dijalankan jika EDA data berlabel atau analisis "
        "kesalahan skenario sebelumnya menunjukkan bahwa komentar judol tersamar banyak lolos. Penyesuaian ambang "
        "keputusan hanya dipertimbangkan jika *recall* dan *precision* penanganan terbaik sangat timpang.")
    par("Normalisasi pada S5 dijalankan sebagai langkah prapemrosesan di dalam *pipeline*. Teks diubah dengan "
        "normalisasi Unicode NFKC yang memetakan huruf bergaya dan huruf lebar penuh ke bentuk dasarnya (Whistler, "
        "2026), lalu diubah ke huruf kecil, kemudian huruf tunggal yang dipisah spasi digabung kembali, misalnya "
        "m a x w i n menjadi maxwin.")
    gambar("g_skenario", "Urutan pengerjaan skenario", FOLDER / "diagram_skenario.png", 7.6)
    h3("Validasi Silang")
    par("Setiap skenario dievaluasi dengan validasi silang terstratifikasi lima lipatan (*stratified 5-fold "
        "cross-validation*) pada data latih (James dkk., 2021), dengan stratifikasi gabungan label dan platform serta "
        "seed 42. Lipatan dibuat sekali dan dipakai ulang oleh semua skenario, dengan syarat setiap lipatan validasi "
        "berisi minimal 10 komentar judol. Hasil validasi silang dilaporkan sebagai rata-rata dan simpangan baku lima "
        "lipatan. Prediksi *out-of-fold*, yaitu prediksi untuk setiap komentar latih saat komentar tersebut berada di "
        "lipatan validasi, disimpan untuk analisis kesalahan.")

    h2("Evaluation")
    h3("Metrik Evaluasi")
    par("Komentar judol adalah kelas positif. Dari matriks kebingungan (*confusion matrix*), TP adalah komentar "
        "judol yang ditebak judol, FN adalah komentar judol yang ditebak umum, FP adalah komentar umum yang ditebak "
        "judol, dan TN adalah komentar umum yang ditebak umum. Metrik utama adalah F1 kelas judol, dengan "
        "*precision*, *recall*, dan F1 dihitung melalui Persamaan {eq:precision} sampai {eq:f1}.")
    persamaan("precision", F.m_teks("Precision", tegak=True) + F.m_teks("=") + F.m_pecahan(
        F.m_teks("TP", tegak=True), F.m_teks("TP+FP", tegak=True)))
    persamaan("recall", F.m_teks("Recall", tegak=True) + F.m_teks("=") + F.m_pecahan(
        F.m_teks("TP", tegak=True), F.m_teks("TP+FN", tegak=True)))
    persamaan("f1", F.m_teks("F1", tegak=True) + F.m_teks("=") + F.m_pecahan(
        F.m_teks("2×Precision×Recall", tegak=True), F.m_teks("Precision+Recall", tegak=True)))
    par("Metrik pendukung adalah *recall* dan *precision* kelas judol untuk melihat pertukaran keduanya, PR-AUC, "
        "macro-F1, dan matriks kebingungan. PR-AUC dihitung sebagai *average precision* (Persamaan {eq:ap}), dengan "
        "*P*~{n} dan *R*~{n} adalah *precision* dan *recall* pada ambang ke-*n*.")
    persamaan("ap", F.m_teks("AP", tegak=True) + F.m_teks("=") + F.m_sigma(F.m_teks("n"), F.m_kurung(
        F.m_sub(F.m_teks("R"), F.m_teks("n")) + F.m_teks("−") + F.m_sub(F.m_teks("R"), F.m_teks("n−1")))
        + F.m_sub(F.m_teks("P"), F.m_teks("n"))))
    par("Pada data timpang, kurva *precision-recall* lebih informatif daripada kurva ROC karena tidak dipengaruhi "
        "banyaknya negatif benar dari kelas mayoritas (Saito & Rehmsmeier, 2015). Nilai PR-AUC untuk tebakan tanpa "
        "informasi sama dengan porsi kelas positif. Untuk LinearSVC, PR-AUC dihitung dari nilai fungsi keputusan "
        "karena model ini tidak menghasilkan peluang. Akurasi hanya dipakai sebagai acuan dan ditampilkan "
        "berdampingan dengan pengklasifikasi Dummy yang selalu menebak kelas mayoritas, untuk menunjukkan bahwa "
        "akurasi tinggi dapat dicapai tanpa mendeteksi satu pun komentar judol. Model tidak pernah dipilih "
        "berdasarkan akurasi.")
    h3("Analisis Kesalahan")
    par("Analisis kesalahan memakai lima penanda komentar, yaitu berasal dari TikTok, tersamar (memuat huruf "
        "bergaya, huruf lebar penuh, atau huruf Sirilik dan Yunani), memuat mention, memuat angka, dan pendek "
        "(paling banyak tiga kata). Porsi setiap penanda di antara kesalahan dibandingkan dengan porsinya di "
        "kelompok pembanding, yaitu seluruh komentar judol untuk negatif palsu dan seluruh komentar umum untuk "
        "positif palsu. Penanda dianggap sebagai sumber kesalahan jika porsinya di kesalahan jelas lebih tinggi "
        "daripada di pembanding. Contoh kesalahan juga dibaca untuk mengenali pola yang tidak tercakup penanda. "
        "Analisis untuk memilih skenario lanjutan memakai prediksi *out-of-fold* di data latih, sedangkan analisis "
        "pada data uji hanya dilakukan setelah data uji dibuka.")
    h3("Analisis Tambahan")
    par("Tiga analisis tambahan dilakukan setelah data uji dibuka. Pertama, metrik data uji dihitung terpisah per "
        "platform. Kedua, kebocoran templat diukur karena promosi judol sering berupa salinan dengan perubahan kecil. "
        "Templat komentar dibentuk dari teks yang dinormalisasi NFKC, diubah ke huruf kecil, dibuang mention-nya, "
        "diganti setiap angkanya dengan 0, dan dibuang tanda bacanya. Dari templat ini dihitung porsi komentar judol "
        "uji yang templatnya juga muncul di data latih serta F1 pada komentar bertemplat baru. Ketiga, ketahanan "
        "terhadap video baru diuji dengan validasi silang per video (*grouped cross-validation*) pada data latih "
        "untuk S2 dan S5, sehingga komentar dari satu video hanya berada di satu lipatan (Roberts dkk., 2017). Cek "
        "ketiga ini tidak memakai data uji dan tidak dipakai untuk memilih skenario.")

    h2("Deployment")
    par("Hasil EDA dan hasil pemodelan ditampilkan dalam dashboard Streamlit. Aplikasi ini hanya membaca tabel "
        "hasil yang dihasilkan notebook, sehingga angkanya sama dengan laporan. Aplikasi tidak memuat model dan "
        "tidak menyediakan layanan prediksi.")
    h2("Perangkat Lunak")
    par("Seluruh proses dijalankan dengan Python 3.14 di Jupyter Notebook. Pustaka utama yang dipakai adalah pandas "
        "3.1.1, scikit-learn 1.9.1 (Pedregosa dkk., 2011), imbalanced-learn 0.14.2 (Lemaître dkk., 2017), "
        "matplotlib 3.11.2, dan Streamlit 1.67.0. Semua proses acak memakai seed 42 agar hasilnya dapat diulang.")


def baris_profil():
    m = MENTAH
    return [
        ["Komentar", b(m.loc["baris", "youtube"]), b(m.loc["baris", "tiktok"])],
        ["Video berkomentar", b(m.loc["video", "youtube"]), b(m.loc["video", "tiktok"])],
        ["Teks kosong", b(m.loc["teks_kosong", "youtube"]), b(m.loc["teks_kosong", "tiktok"])],
        ["Duplikat ternormalisasi dalam platform", b(m.loc["duplikat_ternormalisasi", "youtube"]),
         b(m.loc["duplikat_ternormalisasi", "tiktok"])],
        ["Porsi balasan", pr(m.loc["porsi_balasan", "youtube"]), pr(m.loc["porsi_balasan", "tiktok"])],
        ["Median panjang teks (karakter)", b(m.loc["panjang_median", "youtube"]), b(m.loc["panjang_median", "tiktok"])],
        ["Persentil ke-90 panjang teks (karakter)", b(m.loc["panjang_p90", "youtube"]), b(m.loc["panjang_p90", "tiktok"])],
        ["Teks satu karakter", b(m.loc["teks_1_karakter", "youtube"]), b(m.loc["teks_1_karakter", "tiktok"])],
        ["Memuat huruf bergaya Unicode", pr(m.loc["porsi_huruf_bergaya", "youtube"]), pr(m.loc["porsi_huruf_bergaya", "tiktok"])],
        ["Memuat huruf mirip Sirilik atau Yunani", pr(m.loc["porsi_huruf_mirip", "youtube"]), pr(m.loc["porsi_huruf_mirip", "tiktok"])],
        ["Perkiraan bukan bahasa Indonesia", f"{b(m.loc['perkiraan_non_indonesia', 'youtube'])} ({pr(m.loc['porsi_non_indonesia', 'youtube'])})",
         f"{b(m.loc['perkiraan_non_indonesia', 'tiktok'])} ({pr(m.loc['porsi_non_indonesia', 'tiktok'])})"],
        ["Komentar berindikator judol (indikator, bukan label)",
         f"{b(m.loc['indikator_judol_mentah (bukan label)', 'youtube'])} ({pr(m.loc['porsi_indikator_mentah (bukan label)', 'youtube'])})",
         f"{b(m.loc['indikator_judol_mentah (bukan label)', 'tiktok'])} ({pr(m.loc['porsi_indikator_mentah (bukan label)', 'tiktok'])})"],
        ["Berindikator yang punya kembaran (indikator, bukan label)", pr(m.loc["kembaran_berindikator (bukan label)", "youtube"]),
         pr(m.loc["kembaran_berindikator (bukan label)", "tiktok"])],
        ["Tanpa indikator yang punya kembaran", pr(m.loc["kembaran_tanpa_indikator", "youtube"]), pr(m.loc["kembaran_tanpa_indikator", "tiktok"])],
        ["Porsi komentar dari 10 video teratas", pr(m.loc["top10_video_semua", "youtube"]), pr(m.loc["top10_video_semua", "tiktok"])],
        ["Porsi komentar berindikator dari 10 video teratas (indikator, bukan label)",
         pr(m.loc["top10_video_indikator (bukan label)", "youtube"]), pr(m.loc["top10_video_indikator (bukan label)", "tiktok"])],
    ]


def bab_3():
    m = MENTAH
    h1("HASIL")
    h2("Hasil Data Understanding")
    par(f"Data mentah berisi {b(m.loc['baris', 'youtube'] + m.loc['baris', 'tiktok'])} komentar, terdiri atas "
        f"{b(m.loc['baris', 'youtube'])} komentar YouTube dari {b(m.loc['video', 'youtube'])} video dan "
        f"{b(m.loc['baris', 'tiktok'])} komentar TikTok dari {b(m.loc['video', 'tiktok'])} video. Profil data "
        "mentah per platform ditunjukkan pada [[ref:t_profil]]. Persentase dihitung terhadap komentar yang tidak "
        "kosong.")
    tabel("t_profil", "Profil data mentah per platform", ["Ukuran", "YouTube", "TikTok"], baris_profil(),
          [8.4, 2.8, 2.8])
    par(f"Teks TikTok lebih pendek, dengan median {b(m.loc['panjang_median', 'tiktok'])} karakter dibanding "
        f"{b(m.loc['panjang_median', 'youtube'])} karakter pada YouTube, dan {b(m.loc['teks_1_karakter', 'tiktok'])} "
        "komentar TikTok hanya berisi satu karakter ([[ref:g_panjang]]). Perkiraan teks bukan bahasa Indonesia juga "
        f"jauh lebih tinggi di TikTok ({pr(m.loc['porsi_non_indonesia', 'tiktok'])}) daripada YouTube "
        f"({pr(m.loc['porsi_non_indonesia', 'youtube'])}).")
    gambar("g_panjang", "Sebaran panjang komentar mentah per platform", GRAFIK / "01_panjang_teks.png", 14.0)
    par(f"Komentar TikTok lebih terkonsentrasi pada sedikit video. Sepuluh video teratas menyumbang "
        f"{pr(m.loc['top10_video_semua', 'tiktok'])} komentar TikTok, sedangkan pada YouTube "
        f"{pr(m.loc['top10_video_semua', 'youtube'])} ([[ref:g_konsentrasi]]). Konsentrasi lebih tinggi lagi pada "
        f"komentar berindikator, yaitu {pr(m.loc['top10_video_indikator (bukan label)', 'youtube'])} di YouTube dan "
        f"{pr(m.loc['top10_video_indikator (bukan label)', 'tiktok'])} di TikTok berasal dari sepuluh video teratas "
        "(indikator, bukan label).")
    gambar("g_konsentrasi", "Konsentrasi komentar per video", GRAFIK / "01_konsentrasi_video.png", 11.5)
    par(f"Pada YouTube, {pr(m.loc['kembaran_berindikator (bukan label)', 'youtube'])} komentar berindikator memiliki "
        "kembaran setelah normalisasi, sedangkan komentar tanpa indikator hanya "
        f"{pr(m.loc['kembaran_tanpa_indikator', 'youtube'])}. Pola ini menunjukkan bahwa promosi judol banyak "
        "disalin-tempel (indikator, bukan label). Porsi komentar berindikator juga berbeda menurut kategori video "
        "([[ref:g_kategori]]).")
    kat = KATEGORI.set_index(["platform", "kategori_video"])["porsi_indikator"]
    gambar("g_kategori", "Porsi komentar berindikator per kategori video (indikator, bukan label)",
           GRAFIK / "01_indikator_kategori.png", 14.0)
    par(f"Pada TikTok, porsi tertinggi ada di kategori gim slot ({pr(kat[('tiktok', 'game_slot')])}) dan jargon "
        f"judol ({pr(kat[('tiktok', 'jargon_judol')])}), sedangkan pada YouTube di kategori hiburan "
        f"({pr(kat[('youtube', 'hiburan')])}). Perbedaan ini menunjukkan bahwa porsi judol per platform dipengaruhi "
        "cara pemilihan video.")

    h2("Hasil Data Preparation")
    h3("Log Pembersihan")
    langkah = [("gabung", "Penggabungan"), ("buang_kosong", "Buang teks kosong"), ("buang_duplikat", "Buang duplikat"),
               ("gabung_label", "Penggabungan label"), ("buang_label_buang", "Buang label buang")]
    baris = []
    for kode, nama in langkah:
        data = LOG[LOG["langkah"] == kode].set_index("platform")
        baris.append([nama, b(data.loc["youtube", "baris_sebelum"]), b(data.loc["youtube", "baris_sesudah"]),
                      b(data.loc["tiktok", "baris_sebelum"]), b(data.loc["tiktok", "baris_sesudah"]),
                      b(data["dibuang"].sum())])
    tabel("t_log", "Log pembersihan data", ["Langkah", "YouTube sebelum", "YouTube sesudah", "TikTok sebelum",
                                             "TikTok sesudah", "Dibuang"], baris, [3.9, 2.0, 2.0, 2.0, 2.0, 2.1])
    berlabel = BERLABEL
    par(f"Pembersihan membuang {b(dibuang('buang_kosong'))} teks kosong dan {b(dibuang('buang_duplikat'))} duplikat, "
        f"sehingga tersisa {b(log_sesudah('buang_duplikat'))} komentar unik (YouTube "
        f"{b(log_sesudah('buang_duplikat', 'youtube'))} dan TikTok {b(log_sesudah('buang_duplikat', 'tiktok'))}) untuk "
        f"dilabeli ([[ref:t_log]]). Setelah pelabelan, {b(dibuang('buang_label_buang'))} komentar berlabel buang "
        f"dikeluarkan, yaitu {b(berlabel.loc['dibuang_label_buang', 'youtube'])} komentar YouTube "
        f"({pp(berlabel.loc['persen_dibuang_label_buang', 'youtube'])}) dan "
        f"{b(berlabel.loc['dibuang_label_buang', 'tiktok'])} komentar TikTok "
        f"({pp(berlabel.loc['persen_dibuang_label_buang', 'tiktok'])}). Porsi buang TikTok yang tinggi sejalan dengan "
        "tingginya perkiraan teks bukan bahasa Indonesia pada EDA data mentah. Dataset berlabel akhir berisi "
        f"{b(log_sesudah('buang_label_buang'))} komentar.")
    h3("Kesepakatan Antar-Anotator")
    par("Hasil Cohen's Kappa pada sampel overlap ditunjukkan pada [[ref:t_kappa]].")
    tabel("t_kappa", "Kesepakatan antar-anotator pada sampel overlap",
          ["Jenis", "Jumlah komentar", "Persen setuju", "Kappa", "Tafsir"],
          [["Empat kategori", b(KAPPA.loc["semua_kategori", "n"]), pp(KAPPA.loc["semua_kategori", "persen_setuju"], 2),
            a(KAPPA.loc["semua_kategori", "kappa"]), KAPPA.loc["semua_kategori", "tafsir"].capitalize()],
           ["Biner (judol dan umum)", b(KAPPA.loc["biner_judol_umum", "n"]), pp(KAPPA.loc["biner_judol_umum", "persen_setuju"], 2),
            a(KAPPA.loc["biner_judol_umum", "kappa"]), KAPPA.loc["biner_judol_umum", "tafsir"].capitalize()]],
          [4.0, 2.6, 2.4, 2.0, 3.0])
    kategori = ["judol", "umum", "buang", "ragu"]
    beda = int(sum(SILANG.loc[x, y] for x in kategori for y in kategori if x != y))
    final = KEP_OVERLAP.groupby("label_final")["komentar"].sum()
    par(f"Kedua nilai kappa termasuk hampir sempurna. Dari 150 komentar overlap, hanya {beda} komentar yang berbeda "
        f"label ([[ref:t_silang]]). Setelah dibahas, {b(final.get('buang', 0))} komentar diputuskan buang dan "
        f"{b(final.get('judol', 0))} komentar judol.")
    tabel("t_silang", "Tabulasi silang label overlap (baris Fajar, kolom Fawwaz)",
          ["Fajar \\ Fawwaz", "judol", "umum", "buang", "ragu"],
          [[x] + [b(SILANG.loc[x, y]) for y in kategori] for x in kategori], [3.6, 2.6, 2.6, 2.6, 2.6])
    total_ragu = int(RAGU["total"].sum())
    par(f"Sebanyak {b(total_ragu)} komentar berlabel ragu ({b(berlabel.loc['ragu_dibahas', 'tiktok'])} TikTok dan "
        f"{b(berlabel.loc['ragu_dibahas', 'youtube'])} YouTube) dibahas bersama. Hasilnya, "
        f"{b(RAGU['judol'].sum())} komentar menjadi judol, {b(RAGU['umum'].sum())} umum, dan "
        f"{b(RAGU['buang'].sum())} buang ([[ref:t_ragu]]). Komentar ragu banyak berupa kode referral, mention "
        f"dengan huruf janggal, dan reaksi jackpot. Jika langsung dibuang, dataset akan kehilangan "
        f"{b(RAGU['judol'].sum())} contoh judol.")
    nama_pelabel = {"fajar": "Fajar", "fawwaz": "Fawwaz", "hafidz": "Hafidz", "overlap": "Overlap"}
    tabel("t_ragu", "Keputusan pembahasan komentar ragu",
          ["Asal antrean", "judol", "umum", "buang", "Total"],
          [[nama_pelabel[i]] + [b(RAGU.loc[i, k]) for k in ["judol", "umum", "buang", "total"]] for i in RAGU.index]
          + [["Jumlah"] + [b(RAGU[k].sum()) for k in ["judol", "umum", "buang", "total"]]],
          [3.6, 2.6, 2.6, 2.6, 2.6])
    h3("Pembagian Data Latih dan Uji")
    baris_split = []
    for bagian, nama_bagian in [("train", "Latih"), ("test", "Uji")]:
        for platform, nama_platform in [("youtube", "YouTube"), ("tiktok", "TikTok")]:
            d = SPLIT.loc[(bagian, platform)]
            baris_split.append([nama_bagian, nama_platform, b(d["judol"]), b(d["umum"]), b(d["total"]),
                                pp(d["persen_judol"], 2)])
    tabel("t_split", "Distribusi kelas pada data latih dan data uji",
          ["Bagian", "Platform", "Judol", "Umum", "Total", "Persen judol"], baris_split, [2.2, 2.6, 2.2, 2.2, 2.2, 2.6])
    par(f"Data latih berisi {b(N_LATIH)} komentar ({b(JUDOL_LATIH)} judol) dan data uji {b(N_UJI)} komentar "
        f"({b(JUDOL_UJI)} judol) ([[ref:t_split]]). Porsi judol YouTube sama di kedua bagian "
        f"({pp(SPLIT.loc[('train', 'youtube'), 'persen_judol'], 2)}), dan porsi judol TikTok hampir sama "
        f"({pp(SPLIT.loc[('train', 'tiktok'), 'persen_judol'], 2)} dan {pp(SPLIT.loc[('test', 'tiktok'), 'persen_judol'], 2)}). "
        f"Setiap lipatan validasi silang berisi {b(FOLD['judol_validasi'].min())}-{b(FOLD['judol_validasi'].max())} "
        "komentar judol, jauh di atas batas minimal 10.")

    h2("Hasil Data Understanding Putaran Kedua")
    g = BERLABEL
    par(f"Komentar judol berjumlah {b(g.loc['judol', 'gabungan'])} dari {b(g.loc['komentar_berlabel', 'gabungan'])} "
        f"komentar ({pp(g.loc['persen_judol', 'gabungan'])}), atau 1 judol untuk setiap "
        f"{a(g.loc['rasio_umum_per_judol', 'gabungan'], 1)} komentar umum. Porsi judol TikTok "
        f"({pp(g.loc['persen_judol', 'tiktok'])}) hampir dua kali YouTube ({pp(g.loc['persen_judol', 'youtube'])}) "
        "([[ref:g_distribusi]]).")
    gambar("g_distribusi", "Porsi komentar judol per platform setelah pelabelan", GRAFIK / "01_distribusi_2x2.png", 14.0)
    kelompok = [("youtube", "judol", "Judol YouTube"), ("youtube", "umum", "Umum YouTube"),
                ("tiktok", "judol", "Judol TikTok"), ("tiktok", "umum", "Umum TikTok")]
    par("Indikator kata kunci yang dipakai pada EDA awal juga dibandingkan dengan label tim (indikator, bukan label). "
        f"*Precision* indikator {a(g.loc['presisi_indikator (bukan label)', 'youtube'])} dan *recall* "
        f"{a(g.loc['recall_indikator (bukan label)', 'youtube'])} di YouTube, tetapi di TikTok hanya "
        f"{a(g.loc['presisi_indikator (bukan label)', 'tiktok'])} dan {a(g.loc['recall_indikator (bukan label)', 'tiktok'])}. "
        "Hasil ini menunjukkan bahwa label tidak dapat dibuat dari kata kunci, terutama untuk TikTok.")
    ukuran_2x2 = [("komentar", "Komentar", b), ("duplikat_dibuang", "Duplikat dibuang", b),
                  ("panjang_median", "Median panjang (karakter)", b), ("porsi_tersamar", "Memuat teks tersamar", pr),
                  ("porsi_mention", "Memuat mention", pr), ("video_berisi", "Jumlah video asal", b),
                  ("porsi_top10_video", "Porsi dari 10 video teratas", pr)]
    baris_2x2 = [[nama] + [fmt(DUA_DUA.loc[(platform, label), kolom]) for platform, label, _ in kelompok]
                 for kolom, nama, fmt in ukuran_2x2]
    par("Karakteristik keempat kelompok ditunjukkan pada [[ref:t_2x2]].")
    tabel("t_2x2", "Karakteristik data berlabel per kelompok",
          ["Ukuran"] + [nama for _, _, nama in kelompok], baris_2x2, [5.2, 2.2, 2.2, 2.2, 2.2])
    yj, tj = DUA_DUA.loc[("youtube", "judol")], DUA_DUA.loc[("tiktok", "judol")]
    yu, tu = DUA_DUA.loc[("youtube", "umum")], DUA_DUA.loc[("tiktok", "umum")]
    par("Ada tiga temuan yang memengaruhi desain pemodelan. Pertama, teks tersamar hampir hanya muncul di komentar "
        f"judol. Sebanyak {pr(yj['porsi_tersamar'])} judol YouTube dan {pr(tj['porsi_tersamar'])} judol TikTok memakai "
        f"huruf tersamar, dibandingkan {pr(yu['porsi_tersamar'])} dan {pr(tu['porsi_tersamar'])} pada komentar umum. "
        f"Di data latih terdapat {b(g.loc['judol_tersamar_train', 'gabungan'])} komentar judol tersamar "
        f"({pr(g.loc['porsi_judol_tersamar_train', 'gabungan'])} dari judol latih), sehingga syarat untuk menjalankan "
        f"S5 terpenuhi. Kedua, {pr(tj['porsi_mention'])} judol TikTok memuat mention, sedangkan judol YouTube hanya "
        f"{pr(yj['porsi_mention'])}. Promosi di TikTok banyak berupa mention akun yang disertai pujian umum. Ketiga, "
        f"judol TikTok hanya berasal dari {b(tj['video_berisi'])} video, sedangkan judol YouTube tersebar di "
        f"{b(yj['video_berisi'])} video.")

    h2("Hasil Modeling")
    par("Hasil validasi silang semua skenario ditunjukkan pada [[ref:t_cv]]. Setiap nilai ditulis sebagai rata-rata "
        "± simpangan baku dari lima lipatan.")
    metrik = ["f1_judol", "recall_judol", "precision_judol", "pr_auc", "macro_f1", "accuracy"]
    tabel("t_cv", "Hasil validasi silang lima lipatan pada data latih",
          ["Skenario", "F1 judol", "*Recall* judol", "*Precision* judol", "PR-AUC", "Macro-F1", "Akurasi"],
          [[NAMA[i]] + [f"{a(h(i, f'cv_{k}_mean'))}\n± {a(h(i, f'cv_{k}_std'))}" for k in metrik] for i in SKENARIO],
          [2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0], ukuran=10)
    h3("Dampak Ketidakseimbangan Kelas")
    par(f"Dummy mencapai akurasi {a(h('dummy', 'cv_accuracy_mean'), 4)} tanpa mendeteksi satu pun komentar judol "
        f"(F1 0), dan PR-AUC-nya {a(h('dummy', 'cv_pr_auc_mean'), 4)}, sama dengan porsi judol. S1 hanya menaikkan "
        f"akurasi menjadi {a(h('s1', 'cv_accuracy_mean'))}, tetapi F1 judolnya {ms(h('s1', 'cv_f1_judol_mean'), h('s1', 'cv_f1_judol_std'))} "
        f"karena *recall* hanya {a(h('s1', 'cv_recall_judol_mean'))}. *Precision* S1 tinggi "
        f"({a(h('s1', 'cv_precision_judol_mean'))}), artinya komentar yang ditebak judol hampir selalu benar, tetapi "
        f"sebagian besar judol tidak tertangkap. PR-AUC S1 sudah {a(h('s1', 'cv_pr_auc_mean'))}, jauh di atas Dummy, "
        "sehingga model sebenarnya mampu menempatkan komentar judol di atas komentar umum dalam urutan skor.")
    h3("Pembobotan Kelas dan SMOTE")
    par(f"Pembobotan kelas (S2) menaikkan F1 judol dari {a(h('s1', 'cv_f1_judol_mean'))} menjadi "
        f"{ms(h('s2', 'cv_f1_judol_mean'), h('s2', 'cv_f1_judol_std'))}. *Recall* naik dari "
        f"{a(h('s1', 'cv_recall_judol_mean'))} menjadi {a(h('s2', 'cv_recall_judol_mean'))}, sedangkan *precision* "
        f"turun dari {a(h('s1', 'cv_precision_judol_mean'))} menjadi {a(h('s2', 'cv_precision_judol_mean'))}. SMOTE "
        f"(S3) menghasilkan F1 {ms(h('s3', 'cv_f1_judol_mean'), h('s3', 'cv_f1_judol_std'))} dengan *recall* "
        f"{a(h('s3', 'cv_recall_judol_mean'))} dan *precision* {a(h('s3', 'cv_precision_judol_mean'))}. Selisih F1 S2 "
        "dan S3 kurang dari 0,01, jauh di bawah simpangan baku keduanya, sehingga keduanya tidak berbeda berarti. "
        "Sesuai aturan pemilihan, S2 dipilih sebagai penanganan terbaik karena lebih sederhana. *Recall* dan "
        f"*precision* S2 sudah seimbang ({a(h('s2', 'cv_recall_judol_mean'))} dan {a(h('s2', 'cv_precision_judol_mean'))}), "
        "sehingga ambang keputusan tetap 0,5.")
    h3("Pengaruh Algoritma")
    par(f"LinearSVC dengan pembobotan kelas (S4) menghasilkan F1 {ms(h('s4', 'cv_f1_judol_mean'), h('s4', 'cv_f1_judol_std'))}. "
        f"Selisihnya dengan S2 ({a(r3(h('s4', 'cv_f1_judol_mean')) - r3(h('s2', 'cv_f1_judol_mean')))}) masih di bawah "
        "simpangan baku, sehingga tidak berbeda berarti pada F1. Perbedaannya ada pada keseimbangan *recall* dan "
        f"*precision*. *Precision* S4 {a(h('s4', 'cv_precision_judol_mean'))} dibanding {a(h('s2', 'cv_precision_judol_mean'))} "
        f"pada S2, sedangkan *recall*-nya {a(h('s4', 'cv_recall_judol_mean'))} dibanding {a(h('s2', 'cv_recall_judol_mean'))}. "
        f"PR-AUC S4 ({a(h('s4', 'cv_pr_auc_mean'))}) juga lebih tinggi dari S2 ({a(h('s2', 'cv_pr_auc_mean'))}), dengan "
        "selisih yang melebihi simpangan bakunya.")
    h3("Normalisasi Teks Tersamar")
    e2, e5 = ERR["s2"], ERR["s5"]
    par("Sebelum S5 dijalankan, analisis kesalahan *out-of-fold* S2 menunjukkan bahwa komentar tersamar mengisi "
        f"{pr(e2.loc[('FN', 'tersamar'), 'porsi_di_kesalahan'])} negatif palsu, lebih tinggi dari porsinya di seluruh "
        f"judol latih ({pr(e2.loc[('FN', 'tersamar'), 'porsi_di_pembanding'])}) ([[ref:t_err]]). S5 menaikkan F1 "
        f"menjadi {ms(h('s5', 'cv_f1_judol_mean'), h('s5', 'cv_f1_judol_std'))}, naik "
        f"{a(r3(h('s5', 'cv_f1_judol_mean')) - r3(h('s2', 'cv_f1_judol_mean')))} dari S2 dan melebihi simpangan baku. "
        f"*Recall* naik menjadi {a(h('s5', 'cv_recall_judol_mean'))}, sedangkan *precision* "
        f"{a(h('s5', 'cv_precision_judol_mean'))}. Untuk melihat apakah kenaikan ini berasal dari normalisasi, "
        "*recall* dihitung terpisah pada komentar judol yang teksnya berubah oleh normalisasi ([[ref:t_terdampak]]).")
    n_terdampak = int(TERDAMPAK.loc["s5", "judol_terdampak"])
    tabel("t_terdampak", "*Recall* judol *out-of-fold* menurut dampak normalisasi",
          ["Kelompok judol latih", "Jumlah", "*Recall* S2", "*Recall* S5"],
          [["Teks berubah oleh normalisasi", b(n_terdampak), a(TERDAMPAK.loc["s2", "recall_terdampak"]),
            a(TERDAMPAK.loc["s5", "recall_terdampak"])],
           ["Teks tidak berubah", b(JUDOL_LATIH - n_terdampak), a(TERDAMPAK.loc["s2", "recall_tidak_terdampak"]),
            a(TERDAMPAK.loc["s5", "recall_tidak_terdampak"])]],
          [6.2, 2.4, 2.7, 2.7])
    par(f"*Recall* pada {b(n_terdampak)} judol yang terdampak normalisasi naik dari "
        f"{a(TERDAMPAK.loc['s2', 'recall_terdampak'])} menjadi {a(TERDAMPAK.loc['s5', 'recall_terdampak'])}, sedangkan "
        f"judol lainnya hampir tidak berubah ({a(TERDAMPAK.loc['s2', 'recall_tidak_terdampak'])} menjadi "
        f"{a(TERDAMPAK.loc['s5', 'recall_tidak_terdampak'])}). Kenaikan F1 S5 berasal dari komentar yang disamarkan.")
    h3("Pola Kesalahan Out-of-Fold")
    penanda = [("tiktok", "TikTok"), ("tersamar", "Tersamar"), ("ada_mention", "Memuat mention"),
               ("ada_angka", "Memuat angka"), ("pendek", "Pendek (maks. 3 kata)")]
    baris_err = ["Negatif palsu (judol lolos)"]
    baris_err.append(["Jumlah", "-"] + [b(ERR[i].loc[("FN", "semua"), "n"]) for i in ERR])
    for kode, nama in penanda:
        baris_err.append([nama, pr(ERR["s1"].loc[("FN", kode), "porsi_di_pembanding"])]
                         + [pr(ERR[i].loc[("FN", kode), "porsi_di_kesalahan"]) for i in ERR])
    baris_err.append("Positif palsu (umum ditandai)")
    baris_err.append(["Jumlah", "-"] + [b(ERR[i].loc[("FP", "semua"), "n"]) for i in ERR])
    for kode, nama in penanda:
        baris_err.append([nama, pr(ERR["s1"].loc[("FP", kode), "porsi_di_pembanding"])]
                         + [pr(ERR[i].loc[("FP", kode), "porsi_di_kesalahan"]) for i in ERR])
    par("Porsi penanda di antara kesalahan *out-of-fold* setiap skenario ditunjukkan pada [[ref:t_err]]. Kolom "
        "pembanding berisi porsi penanda di seluruh judol latih untuk negatif palsu dan di seluruh komentar umum "
        "latih untuk positif palsu.")
    tabel("t_err", "Porsi penanda pada kesalahan *out-of-fold*",
          ["Penanda", "Pembanding", "S1", "S2", "S3", "S4", "S5"], baris_err,
          [3.1, 2.4, 1.7, 1.7, 1.7, 1.7, 1.7], ukuran=10)
    par(f"Pada S1, porsi setiap penanda di antara negatif palsu hampir sama dengan pembandingnya karena "
        f"{b(ERR['s1'].loc[('FN', 'semua'), 'n'])} dari {b(JUDOL_LATIH)} judol latih lolos. Setelah normalisasi, porsi "
        f"komentar tersamar pada negatif palsu S5 turun menjadi {pr(e5.loc[('FN', 'tersamar'), 'porsi_di_kesalahan'])}, "
        "di bawah pembandingnya. Negatif palsu S5 yang tersisa lebih banyak berasal dari TikTok "
        f"({pr(e5.loc[('FN', 'tiktok'), 'porsi_di_kesalahan'])} dibanding {pr(e5.loc[('FN', 'tiktok'), 'porsi_di_pembanding'])}) "
        f"dan komentar pendek ({pr(e5.loc[('FN', 'pendek'), 'porsi_di_kesalahan'])} dibanding "
        f"{pr(e5.loc[('FN', 'pendek'), 'porsi_di_pembanding'])}). Pada positif palsu, komentar pendek memiliki porsi "
        f"di atas pembandingnya pada S2 sampai S5, misalnya {pr(e2.loc[('FP', 'pendek'), 'porsi_di_kesalahan'])} pada S2 "
        f"dibanding {pr(e2.loc[('FP', 'pendek'), 'porsi_di_pembanding'])}. Setelah hasil ini, daftar skenario Dummy dan "
        "S1-S5 dikunci, lalu data uji dibuka satu kali.")

    h2("Hasil Evaluation")
    h3("Kinerja pada Data Uji")
    par(f"Setiap skenario dilatih ulang pada seluruh data latih lalu diuji satu kali pada {b(N_UJI)} komentar uji yang "
        f"berisi {b(JUDOL_UJI)} komentar judol ([[ref:t_uji]]).")
    tabel("t_uji", "Kinerja skenario pada data uji",
          ["Skenario", "F1 judol", "*Recall* judol", "*Precision* judol", "PR-AUC", "Macro-F1", "Akurasi"],
          [[NAMA[i]] + [a(h(i, f"test_{k}")) for k in metrik] for i in SKENARIO],
          [2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0])
    urut = HASIL.loc[["s1", "s2", "s3", "s4", "s5"], "test_f1_judol"].sort_values(ascending=False)
    par("Urutan F1 judol pada data uji sama dengan validasi silang, yaitu "
        + ", ".join(f"{NAMA[i]} ({a(v)})" for i, v in list(urut.items())[:-1])
        + f", dan {NAMA[urut.index[-1]]} ({a(urut.iloc[-1])}). F1 S2 sampai S5 pada data uji masih berada dalam "
        "rentang rata-rata ± simpangan baku validasi silangnya ([[ref:g_f1]]).")
    gambar("g_f1", "F1 judol per skenario serta pertukaran *recall* dan *precision*", GRAFIK / "04_f1_skenario.png", 14.0)
    par(f"Matriks kebingungan pada [[ref:g_cm]] menunjukkan bahwa S1 hanya menangkap {cm('s1', 'judol', 'judol')} dari "
        f"{b(JUDOL_UJI)} komentar judol. S5 menangkap {cm('s5', 'judol', 'judol')} komentar judol dan meloloskan "
        f"{cm('s5', 'judol', 'umum')}, dengan {cm('s5', 'umum', 'judol')} komentar umum salah ditandai "
        f"({pr(cm('s5', 'umum', 'judol') / UMUM_UJI)} dari {b(UMUM_UJI)} komentar umum). S4 paling sedikit salah "
        f"menandai komentar umum ({cm('s4', 'umum', 'judol')} komentar), tetapi meloloskan {cm('s4', 'judol', 'umum')} "
        "komentar judol.")
    gambar("g_cm", "Matriks kebingungan setiap skenario pada data uji", GRAFIK / "04_confusion_matrix.png", 14.0)
    h3("Kinerja per Platform")
    jy, jt = int(PLATFORM.loc[("s5", "youtube"), "judol"]), int(PLATFORM.loc[("s5", "tiktok"), "judol"])
    tabel("t_platform", "Kinerja data uji per platform",
          ["Skenario", "F1 YouTube", "*Recall* YouTube", "*Precision* YouTube", "F1 TikTok", "*Recall* TikTok",
           "*Precision* TikTok"],
          [[NAMA[i]] + [a(PLATFORM.loc[(i, p), k]) for p in ["youtube", "tiktok"]
                        for k in ["f1_judol", "recall_judol", "precision_judol"]] for i in SKENARIO[1:]],
          [2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0], ukuran=10)
    par(f"Data uji berisi {b(jy)} judol YouTube dan {b(jt)} judol TikTok. F1 S5 di YouTube "
        f"{a(PLATFORM.loc[('s5', 'youtube'), 'f1_judol'])} dan di TikTok {a(PLATFORM.loc[('s5', 'tiktok'), 'f1_judol'])} "
        f"([[ref:t_platform]]). Pada TikTok, satu komentar judol setara dengan sekitar {a(1 / jt, 2)} *recall*, "
        "sehingga skor TikTok kurang stabil.")
    h3("Kebocoran Templat")
    t5 = TEMPLAT.loc["s5"]
    tabel("t_templat", "F1 judol data uji menurut templat komentar",
          ["Skenario", "F1 templat lama", "F1 templat baru", "*Recall* templat baru"],
          [[NAMA[i], a(TEMPLAT.loc[i, "f1_judol_templat_lama"]), a(TEMPLAT.loc[i, "f1_judol_templat_baru"]),
            a(TEMPLAT.loc[i, "recall_judol_templat_baru"])] for i in SKENARIO[1:]],
          [3.2, 3.6, 3.6, 3.6])
    par(f"Sebanyak {b(t5['judol_templat_lama'])} dari {b(t5['judol_test'])} komentar judol uji "
        f"({pr(t5['porsi_judol_templat_lama'])}) memiliki templat yang juga ada di data latih. F1 S5 pada komentar "
        f"bertemplat baru adalah {a(t5['f1_judol_templat_baru'])}, sedangkan pada templat lama "
        f"{a(t5['f1_judol_templat_lama'])} ([[ref:t_templat]]).")
    h3("Validasi Silang per Video")
    baris_video = []
    nama_metrik = {"f1_judol": "F1 judol", "recall_judol": "*Recall* judol", "precision_judol": "*Precision* judol",
                   "pr_auc": "PR-AUC"}
    for i in ["s2", "s5"]:
        for k, nama in nama_metrik.items():
            d = CV_VIDEO.loc[(i, k)]
            baris_video.append([NAMA[i], nama, ms(d["acak_mean"], d["acak_std"]), ms(d["per_video_mean"], d["per_video_std"]),
                                a(r3(d["per_video_mean"]) - r3(d["acak_mean"])).replace("-", "−")])
    tabel("t_video", "Validasi silang acak dan per video pada data latih",
          ["Skenario", "Metrik", "Acak", "Per video", "Selisih"], baris_video, [2.0, 3.0, 3.2, 3.2, 2.6],
          rata=["l", "l", "c", "c", "c"])
    f2, f5 = CV_VIDEO.loc[("s2", "f1_judol")], CV_VIDEO.loc[("s5", "f1_judol")]
    vy, vt = CV_VIDEO_PLATFORM.loc[("s5", "youtube")], CV_VIDEO_PLATFORM.loc[("s5", "tiktok")]
    par(f"Pada validasi silang per video, setiap lipatan tetap berisi {b(FOLD_VIDEO['judol'].min())}-"
        f"{b(FOLD_VIDEO['judol'].max())} komentar judol, termasuk {b(FOLD_VIDEO['judol_tiktok'].min())}-"
        f"{b(FOLD_VIDEO['judol_tiktok'].max())} dari TikTok. F1 S2 turun dari {a(f2['acak_mean'])} menjadi "
        f"{ms(f2['per_video_mean'], f2['per_video_std'])}, dan F1 S5 turun dari {a(f5['acak_mean'])} menjadi "
        f"{ms(f5['per_video_mean'], f5['per_video_std'])} ([[ref:t_video]]). Penurunan ini melebihi simpangan baku dan "
        f"terjadi di kedua platform. F1 *out-of-fold* S5 di YouTube turun dari {a(vy['f1_judol_acak'])} menjadi "
        f"{a(vy['f1_judol_per_video'])}, dan di TikTok dari {a(vt['f1_judol_acak'])} menjadi "
        f"{a(vt['f1_judol_per_video'])}. S5 tetap di atas S2, tetapi selisihnya "
        f"({a(r3(f5['per_video_mean']) - r3(f2['per_video_mean']))}) di bawah simpangan baku.")
    h3("Pola Kesalahan pada Data Uji")
    eu = ERR_UJI_S5
    tabel("t_err_uji", "Porsi penanda pada kesalahan S5 di data uji",
          ["Penanda", "Negatif palsu", "Pembanding (judol uji)", "Positif palsu", "Pembanding (umum uji)"],
          [["Jumlah", b(eu.loc[("FN", "semua"), "n"]), b(JUDOL_UJI), b(eu.loc[("FP", "semua"), "n"]), b(UMUM_UJI)]]
          + [[nama, pr(eu.loc[("FN", k), "porsi_di_kesalahan"]), pr(eu.loc[("FN", k), "porsi_di_pembanding"]),
              pr(eu.loc[("FP", k), "porsi_di_kesalahan"]), pr(eu.loc[("FP", k), "porsi_di_pembanding"])]
             for k, nama in penanda],
          [3.8, 2.4, 2.6, 2.4, 2.8])
    par("Pola kesalahan S5 pada data uji sama dengan pola *out-of-fold* ([[ref:t_err_uji]]). Komentar TikTok mengisi "
        f"{pr(eu.loc[('FN', 'tiktok'), 'porsi_di_kesalahan'])} negatif palsu (pembanding "
        f"{pr(eu.loc[('FN', 'tiktok'), 'porsi_di_pembanding'])}), komentar dengan mention "
        f"{pr(eu.loc[('FN', 'ada_mention'), 'porsi_di_kesalahan'])} ({pr(eu.loc[('FN', 'ada_mention'), 'porsi_di_pembanding'])}), "
        f"dan komentar pendek {pr(eu.loc[('FN', 'pendek'), 'porsi_di_kesalahan'])} "
        f"({pr(eu.loc[('FN', 'pendek'), 'porsi_di_pembanding'])}). Pada positif palsu, komentar TikTok "
        f"({pr(eu.loc[('FP', 'tiktok'), 'porsi_di_kesalahan'])}) dan komentar yang memuat angka "
        f"({pr(eu.loc[('FP', 'ada_angka'), 'porsi_di_kesalahan'])}) jauh di atas pembandingnya "
        f"({pr(eu.loc[('FP', 'tiktok'), 'porsi_di_pembanding'])} dan {pr(eu.loc[('FP', 'ada_angka'), 'porsi_di_pembanding'])}). "
        "Pembacaan contoh kesalahan menunjukkan bahwa negatif palsu yang tersisa berupa huruf dalam kotak atau "
        "lingkaran, huruf kapital kecil, nama situs yang ditulis biasa, kode referral, dan mention tanpa kata judi. "
        "Positif palsu banyak berupa kata gacor dalam percakapan sehari-hari, kode referral bank, dan pertanyaan "
        "penarikan saldo.")

    h2("Hasil Deployment")
    par("Dashboard Streamlit terdiri atas ringkasan metrik utama dan dua tab, yaitu EDA dan hasil pemodelan. Tab EDA "
        "menampilkan alur data, porsi komentar judol per platform, serta porsi teks tersamar, mention, dan duplikat "
        "per kelompok ([[ref:g_st_eda]]). Tab hasil pemodelan menampilkan F1 judol validasi silang dan data uji, "
        "*recall* dan *precision*, matriks kebingungan per skenario, serta F1 per platform ([[ref:g_st_hasil]]). "
        "Tautan aplikasi dicantumkan dalam berkas luaran terpisah.")
    gambar("g_st_eda", "Tampilan tab EDA pada dashboard Streamlit", FOLDER / "streamlit_eda.png", 14.0)
    gambar("g_st_hasil", "Tampilan tab hasil pemodelan pada dashboard Streamlit", FOLDER / "streamlit_hasil.png", 13.0)


def bab_4():
    h1("PEMBAHASAN")
    h2("Akurasi Tinggi Menutupi Kegagalan Deteksi")
    par("Hasil S1 menunjukkan bahwa ketidakseimbangan kelas berdampak besar, tetapi dampak itu tidak terlihat jika "
        f"model dinilai dengan akurasi. Akurasi S1 hanya {a(r3(h('s1', 'cv_accuracy_mean')) - r3(h('dummy', 'cv_accuracy_mean')))} "
        f"di atas Dummy, padahal pada data uji model ini meloloskan {cm('s1', 'judol', 'umum')} dari {b(JUDOL_UJI)} "
        f"komentar judol. Dalam konteks moderasi, sistem seperti ini dapat dilaporkan memiliki akurasi "
        f"{pr(h('s1', 'test_accuracy'), 1)} sambil membiarkan sebagian besar promosi judol tetap tampil. Temuan ini "
        "sejalan dengan He dan Garcia (2009) bahwa akurasi tidak memadai untuk menilai model pada data timpang.")
    par(f"PR-AUC S1 yang sudah {a(h('s1', 'cv_pr_auc_mean'))} menunjukkan letak masalahnya. Model sudah mampu memberi "
        f"skor lebih tinggi pada komentar judol, tetapi dengan porsi judol hanya {pp(BERLABEL.loc['persen_judol', 'gabungan'])}, "
        "kesalahan pada komentar umum mendominasi fungsi kerugian sehingga peluang judol jarang melewati ambang 0,5. "
        "Masalahnya ada pada titik keputusan yang condong ke kelas mayoritas, bukan pada ketidakmampuan model "
        "membedakan kedua kelas. Implikasinya, evaluasi sistem deteksi komentar judol perlu melaporkan *recall*, "
        "*precision*, dan PR-AUC kelas judol, bukan akurasi saja (Saito & Rehmsmeier, 2015).")

    h2("Pembobotan Kelas Setara dengan SMOTE dan Lebih Sederhana")
    tp2, fp2 = cm("s2", "judol", "judol"), cm("s2", "umum", "judol")
    par("Kedua penanganan memperbaiki deteksi dengan besaran yang hampir sama karena keduanya bekerja pada hal yang "
        "sama, yaitu memperbesar pengaruh kelas judol dalam pelatihan. Pembobotan kelas melakukannya langsung pada "
        f"fungsi kerugian. Dengan {b(JUDOL_LATIH)} judol dan {b(UMUM_LATIH)} komentar umum di data latih, Persamaan "
        "{eq:bobot} memberi bobot sekitar "
        f"{a(BOBOT_JUDOL, 1)} untuk setiap kesalahan pada komentar judol dan "
        f"{a(BOBOT_UMUM, 2)} untuk komentar umum. SMOTE melakukannya dengan menambah titik judol sintetis. Pada vektor "
        "TF-IDF yang sangat jarang, titik hasil interpolasi berupa campuran bobot kata dari dua komentar judol, "
        "bukan komentar yang benar-benar ada. Titik ini tidak membawa kata baru, sehingga pengaruhnya terutama "
        "memperbesar porsi judol, sama seperti pembobotan. Perbedaan *recall* dan *precision* S3 terhadap S2 tidak "
        "mengubah F1 secara berarti.")
    par("Dalam praktik, pembobotan kelas lebih layak dipakai karena tidak menambah data sintetis, tidak memperbesar "
        "data latih, dan cukup diatur dengan satu parameter. Harga yang dibayar untuk penanganan ini adalah "
        f"*precision*. Pada validasi silang, *recall* naik {a(r3(h('s2', 'cv_recall_judol_mean')) - r3(h('s1', 'cv_recall_judol_mean')))} "
        f"sementara *precision* turun {a(r3(h('s1', 'cv_precision_judol_mean')) - r3(h('s2', 'cv_precision_judol_mean')))}. "
        f"Pada data uji, S2 menangkap {tp2} komentar judol dibanding {cm('s1', 'judol', 'judol')} pada S1, dengan "
        f"{fp2} komentar umum ikut ditandai. Bagi moderator, dari {tp2 + fp2} komentar yang ditandai, {tp2} benar judol. "
        "Pertukaran ini layak untuk moderasi yang menyertakan pemeriksaan manusia, karena komentar yang salah ditandai "
        "masih dapat dipulihkan, sedangkan judol yang lolos tetap terlihat penonton.")

    h2("Pilihan Algoritma Menggeser Titik Operasi")
    par("Penggantian regresi logistik dengan LinearSVC tidak mengubah F1 secara berarti, tetapi mengubah jenis "
        f"kesalahan. LinearSVC lebih berhati-hati menandai komentar. Positif palsunya pada data uji hanya "
        f"{cm('s4', 'umum', 'judol')}, dibanding {cm('s2', 'umum', 'judol')} pada S2, tetapi negatif palsunya naik "
        f"dari {cm('s2', 'judol', 'umum')} menjadi {cm('s4', 'judol', 'umum')}. PR-AUC yang lebih tinggi menunjukkan "
        "bahwa urutan skor LinearSVC sedikit lebih baik, sehingga perbandingan algoritma pada ambang bawaan perlu "
        "dibaca bersama PR-AUC.")
    par("Pilihan algoritma dengan demikian adalah pilihan titik operasi sesuai biaya kesalahan. Jika komentar yang "
        "ditandai langsung disembunyikan tanpa pemeriksaan, positif palsu lebih mahal dan LinearSVC lebih sesuai. "
        "Jika komentar yang ditandai masuk antrean pemeriksaan, *recall* lebih penting dan regresi logistik lebih "
        "sesuai. Regresi logistik tetap dipakai sebagai model utama karena menghasilkan peluang dan bobot kata yang "
        "dapat dibaca.")

    h2("Penyamaran Teks Lebih Menentukan daripada Pilihan Algoritma")
    par(f"Kenaikan F1 dari normalisasi ({a(r3(h('s5', 'cv_f1_judol_mean')) - r3(h('s2', 'cv_f1_judol_mean')))}) lebih "
        f"besar daripada kenaikan dari penggantian algoritma ({a(r3(h('s4', 'cv_f1_judol_mean')) - r3(h('s2', 'cv_f1_judol_mean')))}), "
        "dan hanya kenaikan dari normalisasi yang melebihi simpangan baku. Penyebabnya terlihat dari cara TF-IDF "
        "membaca teks. Kata yang ditulis dengan huruf bergaya, misalnya 𝗴𝗮𝗰𝗼𝗿 dengan huruf tebal Unicode, dan versi "
        "biasanya (gacor) dianggap sebagai token yang berbeda. Satu kata promosi pecah menjadi banyak varian yang masing-masing jarang muncul, "
        "sehingga contoh judol yang sebenarnya serupa tidak saling menguatkan. Normalisasi NFKC menyatukan varian "
        f"tersebut, sehingga *recall* pada judol terdampak naik dari {a(TERDAMPAK.loc['s2', 'recall_terdampak'])} menjadi "
        f"{a(TERDAMPAK.loc['s5', 'recall_terdampak'])} sementara judol lainnya hampir tidak berubah.")
    par("Implikasinya, pada data komentar judol, ketidakseimbangan tidak hanya terjadi antara kelas judol dan umum, "
        "tetapi juga di dalam kelas judol akibat penyamaran. Penanganan ketidakseimbangan di level kelas perlu "
        "dilengkapi prapemrosesan yang menyatukan bentuk teks. Penyamaran yang belum tertangani, seperti huruf kapital "
        "kecil, huruf dalam kotak atau lingkaran, dan huruf Sirilik, menunjukkan bahwa aturan normalisasi perlu "
        "diperbarui mengikuti cara pelaku menyamarkan teks.")

    h2("Perbedaan Platform Sebagian Berasal dari Cara Pengambilan Data")
    tj = DUA_DUA.loc[("tiktok", "judol")]
    par("Porsi judol TikTok yang lebih tinggi tidak dapat langsung dibaca sebagai TikTok lebih banyak memuat promosi "
        "judol. Video TikTok dicari dengan kueri jargon judol, sedangkan video YouTube sebagian besar dari kueri topik "
        "umum, sehingga porsi judol antar-platform dipengaruhi cara pemilihan video. Pemantauan Kemkomdigi memang "
        "menempatkan TikTok sebagai platform dengan sebaran spam judol terbesar (Sirait, 2026), tetapi data penelitian "
        "ini tidak dirancang untuk mengukur prevalensi tersebut.")
    par(f"Skor TikTok yang lebih rendah (F1 S5 {a(PLATFORM.loc[('s5', 'tiktok'), 'f1_judol'])} dibanding "
        f"{a(PLATFORM.loc[('s5', 'youtube'), 'f1_judol'])}) berkaitan dengan bentuk promosinya. Sebanyak "
        f"{pr(tj['porsi_mention'])} judol TikTok memuat mention, sering disertai pujian umum tanpa kata judi, sehingga "
        "isi kalimatnya mirip komentar biasa. Informasi pembedanya ada pada akun yang disebut, bukan pada teks. Selain "
        f"itu, judol TikTok di data uji hanya {b(PLATFORM.loc[('s5', 'tiktok'), 'judol'])} komentar, sehingga selisih "
        "skor antar-platform belum stabil.")

    h2("Kemampuan Generalisasi ke Video Baru")
    t5 = TEMPLAT.loc["s5"]
    f5 = CV_VIDEO.loc[("s5", "f1_judol")]
    par(f"Kebocoran templat yang kecil ({pr(t5['porsi_judol_templat_lama'])} judol uji) dan F1 S5 "
        f"{a(t5['f1_judol_templat_baru'])} pada templat baru menunjukkan bahwa model tidak sekadar menghafal komentar "
        "salinan. Namun, validasi silang per video menunjukkan penurunan F1 yang melebihi simpangan baku ketika model "
        "menilai video yang tidak pernah dilihatnya. Komentar judol terkonsentrasi pada sedikit video, misalnya judol "
        f"TikTok hanya berasal dari {b(tj['video_berisi'])} video, dan banyak yang berulang. Pada pembagian acak per "
        "komentar, pola khas suatu video ikut dipelajari dari data latih, sehingga evaluasi acak cenderung optimistis "
        "untuk data yang berkelompok (Roberts dkk., 2017).")
    par(f"Artinya, F1 data uji sebesar {a(h('s5', 'test_f1_judol'))} berlaku untuk video yang sudah terwakili di data "
        f"latih. Untuk video baru, perkiraan yang lebih realistis adalah sekitar {a(f5['per_video_mean'], 2)} menurut "
        "validasi silang per video. Urutan skenario tidak berubah karena S5 tetap di atas S2, tetapi keunggulan "
        "normalisasi pada video baru belum dapat dinyatakan berarti. Penerapan nyata membutuhkan data latih dari lebih "
        "banyak video serta pembaruan model secara berkala mengikuti kampanye promosi baru.")

    h2("Validitas Label dan Keterbatasan")
    par(f"Kesepakatan antar-anotator yang hampir sempurna (kappa biner {a(KAPPA.loc['biner_judol_umum', 'kappa'])}) "
        "menunjukkan bahwa definisi label judol dan umum cukup jelas untuk diterapkan secara konsisten. Nilai ini "
        "hanya berlaku untuk 150 komentar overlap yang dilabeli manual penuh dan diperkaya komentar berindikator. "
        "Label di luar sampel overlap sebagian dibuat dengan bantuan Gemini lalu diperiksa ulang anotator. Label "
        "usulan LLM dapat memengaruhi keputusan pemeriksa (*anchoring*), dan karena tidak ada penanda per baris, "
        "kualitas bagian manual dan bagian yang dibantu LLM tidak dapat dibandingkan.")
    par("Keterbatasan lain adalah pemilihan video yang terarah sehingga porsi kelas tidak mewakili prevalensi nyata, "
        "komentar TikTok yang hanya terambil sebagian karena halaman web tidak menampilkan seluruh komentar, serta "
        "model yang memakai parameter bawaan dan ambang 0,5 tanpa penyetelan. Perbandingan antarskenario tetap adil "
        "karena semua skenario memakai data, lipatan, dan ambang yang sama.")


def bab_5():
    h1("KESIMPULAN DAN SARAN")
    h2("Kesimpulan")
    f5 = CV_VIDEO.loc[("s5", "f1_judol")]
    par("Berdasarkan hasil dan pembahasan, kesimpulan penelitian ini adalah sebagai berikut.")
    daftar([
        f"Ketidakseimbangan kelas berdampak besar terhadap deteksi komentar judol (RQ1). Tanpa penanganan, F1 judol "
        f"hanya {a(h('s1', 'cv_f1_judol_mean'))} dengan *recall* {a(h('s1', 'cv_recall_judol_mean'))}, meskipun "
        f"akurasinya {a(h('s1', 'cv_accuracy_mean'))} hampir sama dengan Dummy ({a(h('dummy', 'cv_accuracy_mean'), 4)}) "
        f"yang tidak mendeteksi satu pun judol. PR-AUC {a(h('s1', 'cv_pr_auc_mean'))} menunjukkan bahwa masalahnya ada "
        "pada keputusan yang condong ke kelas mayoritas.",
        f"Pembobotan kelas (F1 {ms(h('s2', 'cv_f1_judol_mean'), h('s2', 'cv_f1_judol_std'))}) dan SMOTE "
        f"({ms(h('s3', 'cv_f1_judol_mean'), h('s3', 'cv_f1_judol_std'))}) tidak berbeda berarti (RQ2). Pembobotan kelas "
        "lebih efektif secara praktis karena lebih sederhana dan tanpa data sintetis. Harga yang dibayar adalah "
        f"*precision* yang turun {a(r3(h('s1', 'cv_precision_judol_mean')) - r3(h('s2', 'cv_precision_judol_mean')))} "
        f"untuk kenaikan *recall* {a(r3(h('s2', 'cv_recall_judol_mean')) - r3(h('s1', 'cv_recall_judol_mean')))}.",
        "Dengan pembobotan kelas, penggantian regresi logistik dengan LinearSVC tidak mengubah F1 secara berarti "
        f"({ms(h('s4', 'cv_f1_judol_mean'), h('s4', 'cv_f1_judol_std'))}), tetapi menggeser pertukaran ke *precision* "
        f"({a(h('s4', 'cv_precision_judol_mean'))} dibanding {a(h('s2', 'cv_precision_judol_mean'))}) (RQ3). Pilihan "
        "algoritma lebih tepat dipandang sebagai pilihan titik operasi sesuai biaya kesalahan.",
        f"Normalisasi teks tersamar menaikkan F1 secara berarti menjadi {ms(h('s5', 'cv_f1_judol_mean'), h('s5', 'cv_f1_judol_std'))} "
        f"dan menaikkan *recall* judol terdampak dari {a(TERDAMPAK.loc['s2', 'recall_terdampak'])} menjadi "
        f"{a(TERDAMPAK.loc['s5', 'recall_terdampak'])} (RQ tambahan). Pada data uji, kombinasi pembobotan kelas dan "
        f"normalisasi (S5) mencapai F1 {a(h('s5', 'test_f1_judol'))}.",
        f"Skor data uji berlaku untuk video yang sudah terwakili di data latih. Pada validasi silang per video, F1 S5 "
        f"turun menjadi {ms(f5['per_video_mean'], f5['per_video_std'])}.",
    ])
    par("Rekomendasi untuk deteksi komentar promosi judol berbahasa Indonesia dengan rasio sekitar 1 judol per "
        f"{a(BERLABEL.loc['rasio_umum_per_judol', 'gabungan'], 0)} komentar umum adalah memakai pembobotan kelas "
        "ditambah normalisasi teks tersamar, tanpa SMOTE, serta menilai model dengan F1, *recall*, *precision*, dan "
        "PR-AUC kelas judol. Jika salah menandai komentar wajar lebih mahal daripada meloloskan judol, LinearSVC "
        "dengan pembobotan kelas lebih sesuai.")
    h2("Saran")
    par("Saran untuk penelitian selanjutnya adalah sebagai berikut.")
    daftar([
        "Memperluas normalisasi untuk huruf kapital kecil, huruf dalam kotak atau lingkaran, dan huruf mirip dari "
        "aksara Sirilik, berdasarkan sisa negatif palsu S5.",
        "Mencoba n-gram karakter agar nama situs yang terus berubah tetap dapat dikenali.",
        "Memakai informasi di luar teks, misalnya ciri akun yang disebut, untuk promosi berupa mention tanpa kata judi.",
        "Mengumpulkan data dari lebih banyak video dan membandingkan skenario dengan pembagian per video sejak awal, "
        "agar skor mencerminkan kinerja pada video baru.",
        "Mengumpulkan data YouTube dengan kueri jargon judol agar pengaruh platform dapat dipisahkan dari pengaruh "
        "cara pengambilan data.",
        "Menandai label yang awalnya diusulkan LLM dan menambah sampel overlap pada bagian tersebut, agar kualitas "
        "label bantuan LLM dapat diukur.",
    ])


PUSTAKA = [
    ("Aldi Pratama, M. L., Emirshah Yusuf, M., Ramdhani, M. R., Fathoni, F., & Ibrahim, A. (2026). Deteksi dan "
     "klasifikasi konten promosi judi online pada media sosial YouTube menggunakan pendekatan natural language "
     "processing dan machine learning. *JATI (Jurnal Mahasiswa Teknik Informatika)*, *10*(3), 4915-4921. ",
     "https://doi.org/10.36040/jati.v10i3.18440"),
    ("Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling "
     "technique. *Journal of Artificial Intelligence Research*, *16*, 321-357. ", "https://doi.org/10.1613/jair.953"),
    ("Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, "
     "*20*(1), 37-46. ", "https://doi.org/10.1177/001316446002000104"),
    ("Fan, R.-E., Chang, K.-W., Hsieh, C.-J., Wang, X.-R., & Lin, C.-J. (2008). LIBLINEAR: A library for large linear "
     "classification. *Journal of Machine Learning Research*, *9*, 1871-1874. ",
     "https://www.jmlr.org/papers/v9/fan08a.html"),
    ("Gilardi, F., Alizadeh, M., & Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. "
     "*Proceedings of the National Academy of Sciences*, *120*(30), e2305016120. ",
     "https://doi.org/10.1073/pnas.2305016120"),
    ("Google for Developers. (t.t.). *CommentThreads: list*. YouTube Data API. Diakses 17 Desember 2026, dari ",
     "https://developers.google.com/youtube/v3/docs/commentThreads/list"),
    ("Haryanto, A. T. (2026, 1 Juli). Spam komentar judol makin marak di medsos, pakar desak platform bertindak. "
     "*detikInet*. ", "https://inet.detik.com/law-and-policy/d-8554624/spam-komentar-judol-makin-marak-di-medsos-pakar-desak-platform-bertindak"),
    ("He, H., & Garcia, E. A. (2009). Learning from imbalanced data. *IEEE Transactions on Knowledge and Data "
     "Engineering*, *21*(9), 1263-1284. ", "https://doi.org/10.1109/TKDE.2008.239"),
    ("James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An introduction to statistical learning: With "
     "applications in R* (Edisi ke-2). Springer. ", "https://doi.org/10.1007/978-1-0716-1418-1"),
    ("Joachims, T. (1998). Text categorization with support vector machines: Learning with many relevant features. "
     "Dalam C. Nédellec & C. Rouveirol (Ed.), *Machine Learning: ECML-98* (hlm. 137-142). Springer. ",
     "https://doi.org/10.1007/BFb0026683"),
    ("Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, "
     "and avoidance. *ACM Transactions on Knowledge Discovery from Data*, *6*(4), 1-21. ",
     "https://doi.org/10.1145/2382577.2382579"),
    ("Kementerian Komunikasi dan Digital. (2026, 29 Juni). *Siaran pers Kemkomdigi: Bongkar modus baru judi online, "
     "jaringan internasional serbu kolom komentar media sosial* [Siaran pers]. InfoPublik. ",
     "https://infopublik.id/kategori/siaran-pers/976515/siaran-pers-kemkomdigi-bongkar-modus-baru-judi-online-jaringan-internasional-serbu-kolom-komentar-media-sosial"),
    ("Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics*, "
     "*33*(1), 159-174. ", "https://doi.org/10.2307/2529310"),
    ("Lemaître, G., Nogueira, F., & Aridas, C. K. (2017). Imbalanced-learn: A Python toolbox to tackle the curse of "
     "imbalanced datasets in machine learning. *Journal of Machine Learning Research*, *18*(17), 1-5. ",
     "https://jmlr.org/papers/v18/16-365.html"),
    ("Microsoft. (t.t.). *Playwright for Python*. Diakses 17 Desember 2026, dari ", "https://playwright.dev/python/"),
    ("Nagalay, F. S. S., Ikhsan, F. K., Aryanti, D. R., & Rosman, E. (2025). Penerapan algoritma random forest "
     "dengan pendekatan hybrid feature engineering untuk klasifikasi promosi judi online. *EXPERT: Jurnal Manajemen "
     "Sistem Informasi dan Teknologi*, *15*(2). ", "https://doi.org/10.36448/expert.v15i2.4536"),
    ("Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., "
     "Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. "
     "(2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, *12*, 2825-2830. ",
     "https://www.jmlr.org/papers/v12/pedregosa11a.html"),
    ("Ramadhan, D. N. S. (2026, 3 September). Bareskrim ungkap jaringan judi daring lewat spam komentar media sosial. "
     "*ANTARA News Yogyakarta*. ", "https://jogja.antaranews.com/berita/851793/bareskrim-ungkap-jaringan-judi-daring-lewat-spam-komentar-media-sosial"),
    ("Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., "
     "Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F., & Dormann, C. F. "
     "(2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. "
     "*Ecography*, *40*(8), 913-929. ", "https://doi.org/10.1111/ecog.02881"),
    ("Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when "
     "evaluating binary classifiers on imbalanced datasets. *PLOS ONE*, *10*(3), e0118432. ",
     "https://doi.org/10.1371/journal.pone.0118432"),
    ("Salton, G., & Buckley, C. (1988). Term-weighting approaches in automatic text retrieval. *Information Processing "
     "& Management*, *24*(5), 513-523. ", "https://doi.org/10.1016/0306-4573(88)90021-0"),
    ("Schröer, C., Kruse, F., & Gómez, J. M. (2021). A systematic literature review on applying CRISP-DM process "
     "model. *Procedia Computer Science*, *181*, 526-534. ", "https://doi.org/10.1016/j.procs.2021.01.199"),
    ("scikit-learn developers. (2026). *LogisticRegression* (Versi 1.9) [Dokumentasi perangkat lunak]. ",
     "https://scikit-learn.org/1.9/modules/generated/sklearn.linear_model.LogisticRegression.html"),
    ("Sirait, M. S. (2026, 30 Juni). Komentar spam judi online naik 128 persen, Komdigi: Kini gunakan sistem bot "
     "otomatis. *Okezone News*. ", "https://news.okezone.com/read/2026/06/30/337/3227432/komentar-spam-judi-online-naik-128-persen-komdigi-kini-gunakan-sistem-bot-otomatis"),
    ("Subekti, R. (2026, 3 Juli). Spam judol banjiri komentar medsos, ahli IT soroti bisnis bot yang terorganisasi. "
     "*Katadata*. ", "https://katadata.co.id/digital/teknologi/6a4686b60716d/spam-judol-banjiri-komentar-medsos-ahli-it-soroti-bisnis-bot-yang-terorganisasi"),
    ("Sudoyo, W. (2026, 1 Juli). Menkomdigi minta platform berantas komentar spam judi online. *InfoPublik*. ",
     "https://infopublik.id/index.php/kategori/stop-judi-online/976638/menkomdigi-minta-platform-berantas-komentar-spam-judi-online"),
    ("Whistler, K. (Ed.). (2026). *Unicode Standard Annex #15: Unicode normalization forms* (Revisi 58). Unicode "
     "Consortium. ", "https://unicode.org/reports/tr15/"),
]


def daftar_pustaka():
    h1("DAFTAR PUSTAKA", bernomor=False)
    for teks, url in PUSTAKA:
        p = doc().add_paragraph(style="Daftar Pustaka")
        F.tulis(p, teks, {})
        F.tambah_tautan(p, url, url)


def bangun(rujukan_akhir, persamaan_akhir):
    mulai(rujukan_akhir, persamaan_akhir)
    section_depan = doc().sections[0]
    F.atur_nomor_halaman(section_depan, "lowerRoman", sampul=True)
    sampul()
    halaman_daftar()
    section_isi = F.section_baru(doc())
    F.atur_nomor_halaman(section_isi, "decimal")
    bab_1()
    bab_2()
    bab_3()
    bab_4()
    bab_5()
    daftar_pustaka()
    return S["doc"], dict(S["rujukan"]), dict(S["label_persamaan"])


if __name__ == "__main__":
    # dua kali: putaran pertama mengumpulkan nomor tabel, gambar, dan persamaan untuk rujukan
    _, rujukan, persamaan_label = bangun({}, {})
    dokumen, rujukan_kedua, persamaan_kedua = bangun(rujukan, persamaan_label)
    assert rujukan == rujukan_kedua and persamaan_label == persamaan_kedua
    KELUARAN.parent.mkdir(exist_ok=True)
    dokumen.save(KELUARAN)
    print("Tersimpan:", KELUARAN.relative_to(ROOT).as_posix(), f"({len(rujukan)} tabel dan gambar)")
