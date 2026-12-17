from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
TABLES = ROOT / "results" / "tables"

PLATFORM = ["youtube", "tiktok"]
NAMA_PLATFORM = {"youtube": "YouTube", "tiktok": "TikTok", "gabungan": "Gabungan"}
WARNA_PLATFORM = {"YouTube": "#257de0", "TikTok": "#f47230", "Gabungan": "#8a8a8a"}
SKENARIO = ["dummy", "s1", "s2", "s3", "s4", "s5"]
NAMA_SKENARIO = {
    "dummy": "Dummy",
    "s1": "S1 tanpa penanganan",
    "s2": "S2 pembobotan kelas",
    "s3": "S3 SMOTE",
    "s4": "S4 LinearSVC",
    "s5": "S5 normalisasi teks",
}
ID_SKENARIO = {nama: kode for kode, nama in NAMA_SKENARIO.items()}
NAMA_LANGKAH = {
    "gabung": "Hasil scraping",
    "buang_kosong": "Tanpa teks kosong",
    "buang_duplikat": "Tanpa duplikat",
    "buang_label_buang": "Berlabel judol/umum",
}
WARNA_UTAMA = "#4a5568"
WARNA_KEDUA = "#a0aec0"

st.set_page_config(page_title="Dashboard Deteksi Komentar Judol", layout="wide")


@st.cache_data
def baca_csv(nama: str, **opsi) -> pd.DataFrame | None:
    path = TABLES / nama
    return pd.read_csv(path, **opsi) if path.exists() else None


def tabel(nama: str, **opsi) -> pd.DataFrame | None:
    data = baca_csv(nama, **opsi)
    if data is None:
        st.warning(f"{nama}: TIDAK DITEMUKAN")
    return data


def angka(nilai: float, desimal: int = 3) -> str:
    return f"{nilai:,.{desimal}f}".replace(",", "#").replace(".", ",").replace("#", ".")


def bulat(nilai: float) -> str:
    return f"{int(round(nilai)):,}".replace(",", ".")


SUMBU_Y = alt.Axis(labelLimit=240, ticks=False, domain=False)


def batang(data: pd.DataFrame, x: str, y: str, label: str, warna: str | None = None, urutan: list | None = None, tinggi: int = 170) -> alt.LayerChart:
    sumbu_y = alt.Y(y, sort=urutan or None, title=None, axis=SUMBU_Y)
    isi = alt.Color(warna, scale=alt.Scale(domain=list(WARNA_PLATFORM), range=list(WARNA_PLATFORM.values())), legend=None) if warna else alt.value(WARNA_UTAMA)
    dasar = alt.Chart(data).encode(x=alt.X(x, axis=None, scale=alt.Scale(domain=[0, data[x.split(":")[0]].max() * 1.35])), y=sumbu_y, tooltip=[alt.Tooltip(y, title="kelompok"), alt.Tooltip(label, title="nilai")])
    return (dasar.mark_bar(cornerRadiusEnd=4, height=22).encode(color=isi) + dasar.mark_text(align="left", dx=5, color="#191919").encode(text=label)).properties(height=tinggi)


def tampilkan(chart, keterangan: str) -> None:
    st.altair_chart(chart.configure_view(stroke=None).configure_axis(labelFontSize=12, titleFontSize=12), width="stretch")
    st.caption(keterangan)


def ringkasan_atas() -> None:
    platform = tabel("eda_berlabel_platform.csv", index_col="metrik")
    kappa = tabel("kappa.csv", index_col="jenis")
    hasil = tabel("hasil_skenario.csv", index_col="id")
    if platform is None or kappa is None or hasil is None:
        return
    terbaik = hasil.drop(index="dummy")["cv_f1_judol_mean"].idxmax()
    kolom = st.columns(5)
    kolom[0].metric("Komentar berlabel", bulat(platform.loc["komentar_berlabel", "gabungan"]))
    kolom[1].metric("Porsi judol", f"{angka(platform.loc['persen_judol', 'gabungan'], 1)}%")
    kolom[2].metric("Rasio umum : judol", f"{angka(platform.loc['rasio_umum_per_judol', 'gabungan'], 1)} : 1")
    kolom[3].metric("Kappa antar-anotator", angka(kappa.loc["biner_judol_umum", "kappa"]))
    kolom[4].metric(f"F1 judol uji, {NAMA_SKENARIO[terbaik]}", angka(hasil.loc[terbaik, "test_f1_judol"]))


def tab_eda() -> None:
    kiri, kanan = st.columns(2)
    log = tabel("log_cleaning.csv")
    if log is not None:
        alur = log[log["langkah"].isin(NAMA_LANGKAH)].groupby("langkah", sort=False)["baris_sesudah"].sum().reset_index()
        alur["tahap"] = alur["langkah"].map(NAMA_LANGKAH)
        alur["label"] = alur["baris_sesudah"].map(bulat)
        with kiri:
            st.subheader("Alur data")
            tampilkan(batang(alur, "baris_sesudah:Q", "tahap:N", "label:N", urutan=list(NAMA_LANGKAH.values())), "Jumlah komentar setelah setiap tahap pembersihan dan pelabelan.")

    platform = tabel("eda_berlabel_platform.csv", index_col="metrik")
    if platform is not None:
        porsi = pd.DataFrame({
            "platform": [NAMA_PLATFORM[p] for p in PLATFORM + ["gabungan"]],
            "persen": [platform.loc["persen_judol", p] for p in PLATFORM + ["gabungan"]],
            "label": [f"{angka(platform.loc['persen_judol', p], 1)}%  ({bulat(platform.loc['judol', p])} dari {bulat(platform.loc['komentar_berlabel', p])})" for p in PLATFORM + ["gabungan"]],
        })
        with kanan:
            st.subheader("Porsi komentar judol")
            tampilkan(batang(porsi, "persen:Q", "platform:N", "label:N", warna="platform:N", urutan=list(porsi["platform"])), "Kelas judol adalah kelas minoritas di kedua platform.")

    kelompok = tabel("eda_2x2.csv")
    if kelompok is None:
        return
    kelompok = kelompok.assign(
        kelompok=[f"{label.capitalize()} {NAMA_PLATFORM[p]}" for p, label in zip(kelompok["platform"], kelompok["label"])],
        platform_nama=kelompok["platform"].map(NAMA_PLATFORM),
    )
    urutan = list(kelompok["kelompok"])
    kolom = st.columns(3)
    rincian = [
        ("porsi_tersamar", "Teks tersamar", "% komentar", "Huruf bergaya atau huruf mirip, misalnya 𝗠𝗔𝗫𝗪𝗜𝗡."),
        ("porsi_mention", "Memuat mention", "% komentar", "Komentar yang menyebut akun lain (@akun)."),
        ("duplikat_dibuang", "Duplikat dibuang", "Komentar", "Komentar kembar yang dibuang sebelum data dibagi."),
    ]
    for wadah, (kolom_data, judul, judul_x, keterangan) in zip(kolom, rincian):
        nilai = kelompok[kolom_data] * (100 if kolom_data.startswith("porsi") else 1)
        data = kelompok.assign(nilai=nilai, label=[f"{angka(v, 1)}%" if kolom_data.startswith("porsi") else bulat(v) for v in nilai])
        with wadah:
            st.subheader(judul)
            tampilkan(batang(data, "nilai:Q", "kelompok:N", "label:N", warna="platform_nama:N", urutan=urutan), keterangan)


def tab_hasil() -> None:
    hasil = tabel("hasil_skenario.csv", index_col="id")
    if hasil is None:
        return
    hasil = hasil.reindex(SKENARIO)
    nama = [NAMA_SKENARIO[i] for i in hasil.index]

    kiri, kanan = st.columns(2)
    f1 = pd.DataFrame({
        "skenario": nama,
        "cv": hasil["cv_f1_judol_mean"].to_numpy(),
        "bawah": (hasil["cv_f1_judol_mean"] - hasil["cv_f1_judol_std"]).to_numpy(),
        "atas": (hasil["cv_f1_judol_mean"] + hasil["cv_f1_judol_std"]).to_numpy(),
        "uji": hasil["test_f1_judol"].to_numpy(),
    })
    f1["label"] = [f"CV {angka(c)}  ·  uji {angka(u)}" for c, u in zip(f1["cv"], f1["uji"])]
    f1["posisi_label"] = f1[["atas", "uji"]].max(axis=1)
    dasar = alt.Chart(f1).encode(y=alt.Y("skenario:N", sort=nama, title=None, axis=SUMBU_Y))
    grafik_f1 = (
        dasar.mark_bar(cornerRadiusEnd=4, height=22, color=WARNA_KEDUA).encode(x=alt.X("cv:Q", axis=None, scale=alt.Scale(domain=[0, 1.25])), tooltip=["skenario", alt.Tooltip("cv:Q", title="F1 CV", format=".3f"), alt.Tooltip("uji:Q", title="F1 uji", format=".3f")])
        + dasar.mark_rule(color="#191919").encode(x="bawah:Q", x2="atas:Q")
        + dasar.mark_point(shape="diamond", size=90, filled=True, color="#191919").encode(x="uji:Q")
        + dasar.mark_text(align="left", dx=8, color="#191919").encode(x="posisi_label:Q", text="label:N")
    ).properties(height=260)
    with kiri:
        st.subheader("F1 kelas judol")
        tampilkan(grafik_f1, "Batang: rata-rata cross-validation (garis = ± std). Berlian: data uji.")

    rp = pd.DataFrame({
        "skenario": nama * 2,
        "metrik": ["Recall"] * len(nama) + ["Precision"] * len(nama),
        "nilai": list(hasil["test_recall_judol"]) + list(hasil["test_precision_judol"]),
    })
    rp["label"] = rp["nilai"].map(angka)
    dasar = alt.Chart(rp).encode(
        y=alt.Y("skenario:N", sort=nama, title=None, axis=SUMBU_Y),
        yOffset=alt.YOffset("metrik:N", sort=["Recall", "Precision"]),
        tooltip=["skenario", "metrik", alt.Tooltip("nilai:Q", format=".3f")],
    )
    warna = alt.Color("metrik:N", sort=["Recall", "Precision"], scale=alt.Scale(domain=["Recall", "Precision"], range=[WARNA_UTAMA, WARNA_KEDUA]), legend=alt.Legend(title=None, orient="top"))
    grafik_rp = (
        dasar.mark_bar(cornerRadiusEnd=4).encode(x=alt.X("nilai:Q", axis=None, scale=alt.Scale(domain=[0, 1.12])), color=warna)
        + dasar.mark_text(align="left", dx=4, fontSize=10, color="#191919").encode(x="nilai:Q", text="label:N")
    ).properties(height=260)
    with kanan:
        st.subheader("Recall dan precision judol")
        tampilkan(grafik_rp, "Data uji. Recall: judol yang tertangkap. Precision: tebakan judol yang benar.")

    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("Confusion matrix data uji")
        pilihan = ID_SKENARIO[st.selectbox("Skenario", nama[1:], index=len(nama) - 2)]
        cm = tabel(f"cm_{pilihan}.csv", index_col=0)
        if cm is not None:
            sel = cm.rename(index={"aktual_judol": "Judol", "aktual_umum": "Umum"}, columns={"prediksi_judol": "Judol", "prediksi_umum": "Umum"}).stack().rename("jumlah").reset_index()
            sel.columns = ["aktual", "prediksi", "jumlah"]
            sel["porsi"] = sel["jumlah"] / sel.groupby("aktual")["jumlah"].transform("sum")
            sel["label"] = [f"{bulat(j)}  ({angka(p * 100, 1)}%)" for j, p in zip(sel["jumlah"], sel["porsi"])]
            dasar = alt.Chart(sel).encode(x=alt.X("prediksi:N", title="Prediksi", axis=alt.Axis(labelAngle=0)), y=alt.Y("aktual:N", title="Aktual"))
            grafik_cm = (
                dasar.mark_rect().encode(color=alt.Color("porsi:Q", scale=alt.Scale(scheme="blues", domain=[0, 1]), legend=None), tooltip=["aktual", "prediksi", "jumlah"])
                + dasar.mark_text(fontSize=14).encode(text="label:N", color=alt.condition(alt.datum.porsi > 0.6, alt.value("white"), alt.value("#191919")))
            ).properties(height=250)
            tampilkan(grafik_cm, "Persen dihitung terhadap baris aktual.")

    platform = tabel("metrik_per_platform.csv")
    if platform is not None:
        data = platform[platform["id"] != "dummy"].assign(
            skenario=lambda d: d["id"].map(NAMA_SKENARIO),
            platform_nama=lambda d: d["platform"].map(NAMA_PLATFORM),
            label=lambda d: d["f1_judol"].map(angka),
        )
        dasar = alt.Chart(data).encode(
            y=alt.Y("skenario:N", sort=nama[1:], title=None, axis=SUMBU_Y),
            yOffset=alt.YOffset("platform_nama:N", sort=["YouTube", "TikTok"]),
            tooltip=["skenario", alt.Tooltip("platform_nama:N", title="platform"), alt.Tooltip("f1_judol:Q", format=".3f"), "judol"],
        )
        warna = alt.Color("platform_nama:N", sort=["YouTube", "TikTok"], scale=alt.Scale(domain=["YouTube", "TikTok"], range=[WARNA_PLATFORM["YouTube"], WARNA_PLATFORM["TikTok"]]), legend=alt.Legend(title=None, orient="top"))
        grafik_platform = (
            dasar.mark_bar(cornerRadiusEnd=4).encode(x=alt.X("f1_judol:Q", axis=None, scale=alt.Scale(domain=[0, 1.1])), color=warna)
            + dasar.mark_text(align="left", dx=4, fontSize=10, color="#191919").encode(x="f1_judol:Q", text="label:N")
        ).properties(height=250)
        judol_tiktok = platform.loc[(platform["id"] == "s5") & (platform["platform"] == "tiktok"), "judol"].iloc[0]
        with kanan:
            st.subheader("F1 judol per platform")
            tampilkan(grafik_platform, f"Data uji. Hanya ada {bulat(judol_tiktok)} komentar judol TikTok, sehingga skor TikTok kurang stabil.")

    with st.expander("Tabel lengkap hasil skenario"):
        metrik = {"f1_judol": "F1", "recall_judol": "Recall", "precision_judol": "Precision", "pr_auc": "PR-AUC", "accuracy": "Accuracy"}
        lengkap = pd.DataFrame({"Skenario": nama, "Perlakuan": hasil["deskripsi"].to_numpy()})
        for kode, label in metrik.items():
            lengkap[f"{label} CV"] = [f"{angka(m)} ± {angka(s)}" for m, s in zip(hasil[f"cv_{kode}_mean"], hasil[f"cv_{kode}_std"])]
            lengkap[f"{label} uji"] = hasil[f"test_{kode}"].map(angka).to_numpy()
        st.dataframe(lengkap, hide_index=True, width="stretch")


st.title("Deteksi Komentar Judi Online di YouTube dan TikTok")
st.caption("Klasifikasi judol vs umum dengan ketidakseimbangan kelas · Final Project Data Mining kelas C kelompok 01")
ringkasan_atas()
tab_1, tab_2 = st.tabs(["EDA", "Hasil pemodelan"])
with tab_1:
    tab_eda()
with tab_2:
    tab_hasil()
