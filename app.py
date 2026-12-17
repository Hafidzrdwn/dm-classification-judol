from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
TABLES = ROOT / "results" / "tables"
FIGURES = ROOT / "results" / "figures"

PLATFORM = ["youtube", "tiktok"]
NAMA_PLATFORM = {"youtube": "YouTube", "tiktok": "TikTok", "gabungan": "Gabungan"}
SKENARIO = ["dummy", "s1", "s2", "s3", "s4", "s5"]
NAMA_SKENARIO = {
    "dummy": "Dummy (selalu menebak umum)",
    "s1": "S1 tanpa penanganan",
    "s2": "S2 pembobotan kelas",
    "s3": "S3 SMOTE",
    "s4": "S4 LinearSVC",
    "s5": "S5 normalisasi teks tersamar",
}
ID_SKENARIO = {nama: kode for kode, nama in NAMA_SKENARIO.items()}
NAMA_LANGKAH = {
    "gabung": "Data mentah digabung",
    "buang_kosong": "Teks kosong dibuang",
    "buang_duplikat": "Duplikat dibuang",
    "gabung_label": "Label digabung",
    "buang_label_buang": "Label buang dikeluarkan",
}
NAMA_POLA = {
    "semua": "Jumlah kesalahan",
    "tiktok": "Berasal dari TikTok",
    "tersamar": "Teks tersamar (huruf bergaya/mirip)",
    "ada_mention": "Memuat mention",
    "ada_angka": "Memuat angka",
    "pendek": "Pendek (maksimal 3 kata)",
}

st.set_page_config(page_title="Deteksi Komentar Judol", layout="wide")


@st.cache_data
def baca_csv(nama: str, **opsi) -> pd.DataFrame | None:
    path = TABLES / nama
    return pd.read_csv(path, **opsi) if path.exists() else None


def tabel(nama: str, **opsi) -> pd.DataFrame | None:
    data = baca_csv(nama, **opsi)
    if data is None:
        st.warning(f"{nama}: TIDAK DITEMUKAN")
    return data


def gambar(nama: str, keterangan: str) -> None:
    path = FIGURES / nama
    if path.exists():
        st.image(str(path), caption=keterangan, width="stretch")
    else:
        st.warning(f"{nama}: TIDAK DITEMUKAN")


def angka(nilai: float, desimal: int = 3) -> str:
    return f"{nilai:,.{desimal}f}".replace(",", "#").replace(".", ",").replace("#", ".")


def bulat(nilai: float) -> str:
    return f"{int(round(nilai)):,}".replace(",", ".")


def persen(nilai: float, desimal: int = 1) -> str:
    return f"{angka(nilai * 100, desimal)}%"


def halaman_ringkasan() -> None:
    st.title("Klasifikasi Komentar Judi Online pada YouTube dan TikTok")
    st.caption("Studi ketidakseimbangan kelas pada komentar berbahasa Indonesia. Final Project Data Mining, kelas C, kelompok 01.")

    st.markdown(
        "Kolom komentar YouTube dan TikTok banyak disusupi promosi judi online (judol). "
        "Komentar judol hanya sebagian kecil dari seluruh komentar, sehingga model yang dilatih apa adanya cenderung menebak semua komentar sebagai komentar biasa. "
        "Penelitian ini tidak mengejar skor tertinggi, melainkan mempelajari ketidakseimbangan kelas itu sendiri: seberapa besar dampaknya, dan penanganan apa yang paling efektif."
    )

    mentah = tabel("ringkasan_data_mentah.csv")
    platform = tabel("eda_berlabel_platform.csv", index_col="metrik")
    split = tabel("distribusi_split.csv")
    if mentah is None or platform is None or split is None:
        return
    kolom = st.columns(4)
    kolom[0].metric("Komentar hasil scraping", bulat(mentah["baris_komentar"].sum()))
    kolom[1].metric("Komentar berlabel (judol/umum)", bulat(platform.loc["komentar_berlabel", "gabungan"]))
    kolom[2].metric("Porsi judol", f"{angka(platform.loc['persen_judol', 'gabungan'], 1)}%")
    kolom[3].metric("Rasio umum : judol", f"{angka(platform.loc['rasio_umum_per_judol', 'gabungan'], 1)} : 1")
    st.caption(
        f"Data diambil pada {mentah['scraping_mulai'].min()} dari {bulat(mentah['video_berkomentar'].sum())} video "
        "lewat YouTube Data API v3 dan TikTok (mode tamu). Kedua platform digabung menjadi satu dataset."
    )

    st.subheader("Rumusan masalah")
    st.markdown(
        "1. **RQ1.** Seberapa besar dampak ketidakseimbangan kelas terhadap deteksi komentar judol kalau tidak ditangani?\n"
        "2. **RQ2.** Mana yang lebih efektif: pembobotan kelas (level algoritma) atau SMOTE (level data), dan berapa trade-off recall dan precision-nya?\n"
        "3. **RQ3.** Dengan penanganan terbaik, apakah pilihan algoritma memberi perbedaan berarti?\n"
        "4. **RQ tambahan.** Apakah normalisasi teks tersamar menaikkan recall judol?"
    )

    st.subheader("Alur data")
    log = tabel("log_cleaning.csv")
    if log is not None:
        alur = log.pivot(index="langkah", columns="platform", values="baris_sesudah").reindex(index=list(NAMA_LANGKAH), columns=PLATFORM)
        alur["total"] = alur.sum(axis=1)
        alur.index = [NAMA_LANGKAH[langkah] for langkah in alur.index]
        alur.columns = [NAMA_PLATFORM.get(kolom, "Total") for kolom in alur.columns]
        st.dataframe(alur.map(bulat), width="stretch")
        st.caption("Jumlah komentar setelah setiap langkah. Duplikat dibuang sebelum data dibagi, supaya komentar yang sama tidak muncul di data latih dan data uji sekaligus.")

    latih = split[split["split"] == "train"]["total"].sum()
    uji = split[split["split"] == "test"]["total"].sum()
    st.markdown(
        f"Dataset berlabel dibagi 80:20 dengan stratifikasi label dan platform: **{bulat(latih)}** komentar latih dan **{bulat(uji)}** komentar uji. "
        "Semua skenario dinilai dengan validasi silang 5 fold di data latih, dan data uji dibuka sekali di akhir untuk semua skenario."
    )

    st.subheader("Pelabelan")
    st.markdown(
        "Label dibuat oleh tiga anotator dari tim. Setiap anotator melabeli manual sebagian antreannya, lalu melanjutkan sisanya dengan bantuan LLM (Gemini) "
        "yang belajar dari label manual anotator itu dan panduan pelabelan. Semua label usulan LLM diperiksa ulang oleh anotator yang sama. "
        "Label `buang` (bukan bahasa Indonesia atau tidak bermakna) dikeluarkan, dan semua komentar `ragu` dibahas tim sampai diputuskan."
    )


def halaman_eda() -> None:
    st.title("Exploratory Data Analysis")
    tab_mentah, tab_label, tab_validitas = st.tabs(["Data mentah", "Data berlabel", "Validitas label"])

    with tab_mentah:
        st.markdown("Data hasil scraping dilihat per platform sebelum dibersihkan dan dilabeli.")
        eda = tabel("eda_mentah.csv", index_col="metrik")
        if eda is not None:
            baris = {
                "baris": "Komentar",
                "video": "Video",
                "teks_kosong": "Teks kosong",
                "duplikat_ternormalisasi": "Duplikat (setelah huruf kecil dan spasi dirapikan)",
                "panjang_median": "Panjang median (karakter)",
                "porsi_huruf_bergaya": "Porsi teks berhuruf bergaya",
                "porsi_non_indonesia": "Perkiraan porsi teks non-Indonesia",
                "porsi_indikator_unik (bukan label)": "Porsi berindikator judol (indikator, bukan label)",
            }
            ringkas = eda.loc[list(baris)].copy()
            ringkas.index = list(baris.values())
            ringkas.columns = [NAMA_PLATFORM[k] for k in ringkas.columns]
            tampil = ringkas.astype(object)
            for nama in tampil.index:
                tampil.loc[nama] = [persen(v) if nama.startswith(("Porsi", "Perkiraan")) else bulat(v) for v in ringkas.loc[nama]]
            st.dataframe(tampil, width="stretch")
        kiri, kanan = st.columns(2)
        with kiri:
            gambar("01_panjang_teks.png", "Komentar TikTok cenderung lebih pendek daripada komentar YouTube.")
        with kanan:
            gambar("01_konsentrasi_video.png", "Komentar terkumpul di sebagian kecil video, terutama di TikTok.")
        gambar("01_indikator_kategori.png", "Porsi komentar berindikator judol per kategori video (indikator, bukan label).")

    with tab_label:
        gambar("01_distribusi_2x2.png", "Porsi komentar judol per platform setelah pelabelan.")
        kelompok = tabel("eda_2x2.csv")
        if kelompok is not None:
            tampil = pd.DataFrame({
                "Kelompok": [f"{label} {NAMA_PLATFORM[p]}" for p, label in zip(kelompok["platform"], kelompok["label"])],
                "Komentar": kelompok["komentar"].map(bulat),
                "Duplikat dibuang": kelompok["duplikat_dibuang"].map(bulat),
                "Panjang median": kelompok["panjang_median"].map(bulat),
                "Teks tersamar": kelompok["porsi_tersamar"].map(persen),
                "Memuat mention": kelompok["porsi_mention"].map(persen),
                "Dari 10 video teratas": kelompok["porsi_top10_video"].map(persen),
            })
            st.dataframe(tampil, hide_index=True, width="stretch")
            judol = kelompok[kelompok["label"] == "judol"].set_index("platform")
            umum = kelompok[kelompok["label"] == "umum"].set_index("platform")
            st.markdown(
                f"- Komentar judol sangat sering berulang: kelompok judol YouTube kehilangan {bulat(judol.loc['youtube', 'duplikat_dibuang'])} duplikat, padahal yang tersisa {bulat(judol.loc['youtube', 'komentar'])} komentar.\n"
                f"- Sekitar separuh komentar judol memakai teks tersamar ({persen(judol.loc['youtube', 'porsi_tersamar'])} di YouTube, {persen(judol.loc['tiktok', 'porsi_tersamar'])} di TikTok), sedangkan pada komentar umum hampir tidak ada ({persen(umum.loc['youtube', 'porsi_tersamar'], 2)} dan {persen(umum.loc['tiktok', 'porsi_tersamar'], 2)}).\n"
                f"- Judol TikTok banyak memakai mention ({persen(judol.loc['tiktok', 'porsi_mention'])}), sering berupa pujian umum yang ditempelkan pada akun lain."
            )
        platform = tabel("eda_berlabel_platform.csv", index_col="metrik")
        if platform is not None:
            st.markdown(
                f"Porsi judol di TikTok ({angka(platform.loc['persen_judol', 'tiktok'], 1)}%) lebih tinggi daripada di YouTube ({angka(platform.loc['persen_judol', 'youtube'], 1)}%). "
                "Perbedaan ini sebagian besar dipengaruhi cara pengambilan video TikTok yang lebih banyak lewat kata kunci judol, jadi bukan perbandingan prevalensi judol antar-platform. "
                f"Label `buang` juga jauh lebih banyak di TikTok ({angka(platform.loc['persen_dibuang_label_buang', 'tiktok'], 1)}% dibanding {angka(platform.loc['persen_dibuang_label_buang', 'youtube'], 1)}% di YouTube)."
            )

    with tab_validitas:
        kappa = tabel("kappa.csv")
        if kappa is not None:
            st.markdown("Sebanyak 150 komentar dilabeli manual oleh dua anotator secara terpisah, lalu kesepakatannya diukur dengan Cohen's Kappa. Sampel ini sengaja diperkaya komentar berindikator judol.")
            kolom = st.columns(len(kappa))
            for wadah, (_, baris) in zip(kolom, kappa.iterrows()):
                judul = "Kappa empat kategori" if baris["jenis"] == "semua_kategori" else "Kappa judol vs umum"
                wadah.metric(judul, angka(baris["kappa"]), f"{angka(baris['persen_setuju'], 1)}% setuju, {baris['tafsir']}", delta_color="off")
        silang = tabel("kappa_silang.csv", index_col="label_fajar")
        if silang is not None:
            silang.index.name, silang.columns.name = "Anotator 1", "Anotator 2"
            st.dataframe(silang, width="stretch")
        platform = tabel("eda_berlabel_platform.csv", index_col="metrik")
        if platform is not None:
            st.markdown(
                "Sebagai pembanding, indikator kata kunci sederhana dicocokkan dengan label tim (indikator, bukan label). "
                f"Di YouTube, {persen(platform.loc['presisi_indikator (bukan label)', 'youtube'])} komentar berindikator memang judol, tetapi di TikTok hanya {persen(platform.loc['presisi_indikator (bukan label)', 'tiktok'])}. "
                "Kata seperti \"deposit\", \"jackpot\", dan \"gacor\" juga dipakai dalam arti sehari-hari, sehingga label tidak bisa dibuat dari kata kunci."
            )


def halaman_hasil() -> None:
    st.title("Hasil pemodelan")
    hasil = tabel("hasil_skenario.csv")
    if hasil is None:
        return
    hasil = hasil.set_index("id").reindex(SKENARIO)
    st.markdown(
        "Semua skenario memakai representasi TF-IDF kata (1-2 gram) dan validasi silang 5 fold yang sama. Setiap skenario hanya berbeda satu faktor dari pembandingnya. "
        "Metrik utamanya F1 kelas judol, karena accuracy menyesatkan pada data timpang."
    )
    st.dataframe(
        pd.DataFrame({
            "Skenario": [NAMA_SKENARIO[i] for i in hasil.index],
            "Perlakuan": hasil["deskripsi"].to_numpy(),
            "Pembanding": hasil["pembanding"].to_numpy(),
            "Faktor yang diubah": hasil["faktor"].to_numpy(),
        }),
        hide_index=True,
        width="stretch",
    )

    st.subheader("Perbandingan skor")
    metrik = {"f1_judol": "F1 judol", "recall_judol": "Recall judol", "precision_judol": "Precision judol", "pr_auc": "PR-AUC", "accuracy": "Accuracy"}
    perbandingan = pd.DataFrame({"Skenario": [NAMA_SKENARIO[i] for i in hasil.index]})
    for kode, nama in metrik.items():
        perbandingan[f"{nama} CV"] = [f"{angka(m)} ± {angka(s)}" for m, s in zip(hasil[f"cv_{kode}_mean"], hasil[f"cv_{kode}_std"])]
        perbandingan[f"{nama} uji"] = hasil[f"test_{kode}"].map(angka).to_numpy()
    st.dataframe(perbandingan, hide_index=True, width="stretch")
    gambar("04_f1_skenario.png", "F1 judol per skenario (batang: CV rata-rata ± std, berlian: data uji) dan trade-off recall-precision.")

    st.subheader("Confusion matrix pada data uji")
    pilihan = ID_SKENARIO[st.selectbox("Pilih skenario", [NAMA_SKENARIO[i] for i in SKENARIO[1:]], index=4)]
    cm = tabel(f"cm_{pilihan}.csv", index_col=0)
    if cm is not None:
        tp, fn = cm.loc["aktual_judol", "prediksi_judol"], cm.loc["aktual_judol", "prediksi_umum"]
        fp, tn = cm.loc["aktual_umum", "prediksi_judol"], cm.loc["aktual_umum", "prediksi_umum"]
        kolom = st.columns(4)
        kolom[0].metric("Judol tertangkap", f"{bulat(tp)} dari {bulat(tp + fn)}")
        kolom[1].metric("Judol lolos (FN)", bulat(fn))
        kolom[2].metric("Umum salah ditandai (FP)", bulat(fp))
        kolom[3].metric("F1 judol uji", angka(hasil.loc[pilihan, "test_f1_judol"]))
        tampil = cm.rename(index={"aktual_judol": "Aktual judol", "aktual_umum": "Aktual umum"}, columns={"prediksi_judol": "Prediksi judol", "prediksi_umum": "Prediksi umum"})
        st.dataframe(tampil.map(bulat), width="stretch")
    with st.expander("Semua confusion matrix"):
        gambar("04_confusion_matrix.png", "Confusion matrix data uji. Warna menunjukkan porsi terhadap baris aktual.")


def halaman_temuan() -> None:
    st.title("Temuan dan rekomendasi")
    hasil = tabel("hasil_skenario.csv")
    terdampak = tabel("recall_terdampak_normalisasi.csv")
    if hasil is None or terdampak is None:
        return
    hasil = hasil.set_index("id")
    terdampak = terdampak.set_index("id")
    cv = lambda i, m: hasil.loc[i, f"cv_{m}_mean"]
    std = lambda i, m: hasil.loc[i, f"cv_{m}_std"]

    st.subheader("Jawaban rumusan masalah")
    st.markdown(
        f"**RQ1. Dampak ketidakseimbangan besar.** Tanpa penanganan, F1 judol hanya {angka(cv('s1', 'f1_judol'))} karena model hanya menangkap {persen(cv('s1', 'recall_judol'))} komentar judol, "
        f"padahal accuracy-nya {angka(cv('s1', 'accuracy'))}, hampir sama dengan Dummy ({angka(cv('dummy', 'accuracy'))}). PR-AUC-nya sudah {angka(cv('s1', 'pr_auc'))}, "
        "jadi model sebenarnya bisa membedakan judol. Masalahnya ada di keputusan yang condong ke kelas mayoritas.\n\n"
        f"**RQ2. Pembobotan kelas setara dengan SMOTE.** F1 judol S2 {angka(cv('s2', 'f1_judol'))} ± {angka(std('s2', 'f1_judol'))} dan S3 {angka(cv('s3', 'f1_judol'))} ± {angka(std('s3', 'f1_judol'))}. "
        f"Selisihnya di bawah std, sehingga pembobotan kelas dipilih karena lebih sederhana. Harganya: precision turun dari {angka(cv('s1', 'precision_judol'))} ke {angka(cv('s2', 'precision_judol'))} "
        f"untuk recall yang naik dari {angka(cv('s1', 'recall_judol'))} ke {angka(cv('s2', 'recall_judol'))}.\n\n"
        f"**RQ3. Algoritma tidak mengubah F1 secara berarti.** LinearSVC (S4) mencapai F1 {angka(cv('s4', 'f1_judol'))} ± {angka(std('s4', 'f1_judol'))}, selisihnya terhadap S2 masih di bawah std. "
        f"Namun precision-nya lebih tinggi ({angka(cv('s4', 'precision_judol'))}), sehingga cocok kalau salah menandai komentar wajar dianggap lebih mahal.\n\n"
        f"**RQ tambahan. Normalisasi teks tersamar membantu.** F1 judol naik menjadi {angka(cv('s5', 'f1_judol'))} ± {angka(std('s5', 'f1_judol'))}. "
        f"Pada komentar judol yang teksnya berubah oleh normalisasi, recall naik dari {angka(terdampak.loc['s2', 'recall_terdampak'])} ke {angka(terdampak.loc['s5', 'recall_terdampak'])}."
    )

    st.subheader("Skor per platform (data uji)")
    platform = tabel("metrik_per_platform.csv")
    if platform is not None:
        pivot = platform[platform["id"] != "dummy"].pivot(index="id", columns="platform", values=["f1_judol", "recall_judol", "precision_judol"])
        tampil = pd.DataFrame(index=[NAMA_SKENARIO[i] for i in pivot.index])
        for metrik, nama in [("f1_judol", "F1"), ("recall_judol", "Recall"), ("precision_judol", "Precision")]:
            for p in PLATFORM:
                tampil[f"{nama} {NAMA_PLATFORM[p]}"] = pivot[(metrik, p)].map(angka).to_numpy()
        st.dataframe(tampil, width="stretch")
        judol_tiktok = platform[(platform["id"] == "s5") & (platform["platform"] == "tiktok")]["judol"].iloc[0]
        st.caption(f"Data uji hanya berisi {bulat(judol_tiktok)} komentar judol TikTok, jadi satu komentar mengubah recall TikTok sekitar {angka(100 / judol_tiktok, 0)} poin persen. Yang konsisten: TikTok selalu lebih sulit.")

    st.subheader("Kebocoran templat")
    templat = tabel("kebocoran_templat.csv")
    if templat is not None:
        templat = templat.set_index("id")
        kolom = st.columns(3)
        kolom[0].metric("Judol uji bertemplat sama dengan data latih", f"{bulat(templat.loc['s5', 'judol_templat_lama'])} dari {bulat(templat.loc['s5', 'judol_test'])}")
        kolom[1].metric("F1 S5 pada templat baru", angka(templat.loc["s5", "f1_judol_templat_baru"]))
        kolom[2].metric("F1 S5 pada templat lama", angka(templat.loc["s5", "f1_judol_templat_lama"]))
        st.caption("Templat dibentuk dengan menyeragamkan huruf, membuang mention dan tanda baca, serta mengganti angka dengan 0. Skor pada templat baru tidak jauh dari skor keseluruhan, jadi model tidak sekadar menghafal kalimat spam.")

    st.subheader("Pola kesalahan")
    kiri, kanan = st.columns(2)
    pilihan = ID_SKENARIO[kiri.selectbox("Skenario", [NAMA_SKENARIO[i] for i in SKENARIO[1:]], index=4, key="pola_skenario")]
    sumber = kanan.radio("Sumber prediksi", ["Validasi silang (data latih)", "Data uji"], horizontal=True)
    nama_file = f"error_analysis_{pilihan}.csv" if sumber.startswith("Validasi") else f"error_analysis_test_{pilihan}.csv"
    pola = tabel(nama_file)
    if pola is not None:
        tampil = pd.DataFrame({
            "Jenis kesalahan": pola["kelompok"].map({"FN": "Judol lolos (FN)", "FP": "Umum salah ditandai (FP)"}),
            "Pola": pola["pola"].map(NAMA_POLA),
            "Jumlah": pola["n"].map(bulat),
            "Porsi di kesalahan": [persen(v) if p != "semua" else "-" for v, p in zip(pola["porsi_di_kesalahan"], pola["pola"])],
            "Porsi di pembanding": [persen(v) if p != "semua" else "-" for v, p in zip(pola["porsi_di_pembanding"], pola["pola"])],
        })
        st.dataframe(tampil, hide_index=True, width="stretch")
        st.caption("Pembanding FN adalah seluruh komentar judol, dan pembanding FP adalah seluruh komentar umum. Pola yang porsinya jauh lebih besar di kesalahan menjadi sumber kesalahan model.")
    st.markdown(
        "Judol yang lolos umumnya memakai penyamaran yang belum tertangani (huruf kapital kecil, huruf dalam kotak), nama situs yang ditulis biasa, kode referral, "
        "atau hanya berupa mention dengan pujian umum. Komentar umum yang salah ditandai banyak berupa pujian pendek, kode referral bank, dan kata \"gacor\" dalam arti sehari-hari."
    )

    st.subheader("Rekomendasi")
    st.markdown(
        "1. Tangani ketidakseimbangan kelas. Pembobotan kelas sudah cukup dan lebih sederhana daripada SMOTE.\n"
        "2. Tambahkan normalisasi teks tersamar, karena memberi kenaikan F1 judol terbesar.\n"
        "3. Pilih LinearSVC kalau salah menandai komentar wajar lebih merugikan daripada meloloskan judol.\n"
        "4. Promosi yang tidak menulis apa pun tentang judi, misalnya mention dengan pujian umum, butuh informasi di luar teks."
    )
    st.subheader("Keterbatasan")
    st.markdown(
        "- Label dibuat manual lalu dilanjutkan dengan bantuan LLM yang diperiksa ulang anotator; tidak ada penanda baris mana yang awalnya diusulkan LLM, dan kappa hanya mengukur sampel yang dilabeli manual penuh.\n"
        "- Komentar judol TikTok di data uji sedikit, sehingga skor per platform kurang stabil.\n"
        "- Data dibagi acak per komentar, jadi komentar dari video yang sama bisa ada di data latih dan data uji.\n"
        "- Model tidak di-tuning, dan normalisasi belum menangani huruf kapital kecil maupun huruf Sirilik."
    )


HALAMAN = {
    "Ringkasan": halaman_ringkasan,
    "EDA": halaman_eda,
    "Hasil pemodelan": halaman_hasil,
    "Temuan dan rekomendasi": halaman_temuan,
}
pilihan_halaman = st.sidebar.radio("Halaman", list(HALAMAN))
st.sidebar.caption("Semua angka dibaca dari folder results/ hasil notebook penelitian.")
HALAMAN[pilihan_halaman]()
