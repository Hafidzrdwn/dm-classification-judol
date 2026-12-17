"""Render kode Mermaid di folder ini menjadi PNG lewat Chromium (Playwright)."""

import sys
from pathlib import Path

import pandas as pd
from playwright.sync_api import sync_playwright

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parent.parent
MERMAID_JS = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"
HALAMAN = """<!DOCTYPE html><html><head><meta charset="utf-8">
<script src="{js}"></script></head><body style="margin:0;background:#fff">
<pre class="mermaid">{kode}</pre>
<script>mermaid.initialize({{startOnLoad:true, theme:"base", fontFamily:"Times New Roman",
themeVariables:{{fontSize:"16px", primaryColor:"#f2f4f7", primaryBorderColor:"#5a6b80",
primaryTextColor:"#191919", lineColor:"#5a6b80"}}, flowchart:{{curve:"basis", padding:12}}}});</script>
</body></html>"""


def cek_angka_alur_data() -> None:
    # angka di diagram alur data harus sama dengan log cleaning
    log = pd.read_csv(ROOT / "results" / "tables" / "log_cleaning.csv")
    dibuang = log.groupby("langkah", sort=False)["dibuang"].sum()
    kode = (FOLDER / "diagram_alur_data.mmd").read_text(encoding="utf-8")
    for langkah in ["buang_kosong", "buang_duplikat", "buang_label_buang"]:
        teks = f"dibuang {dibuang[langkah]:,}".replace(",", ".")
        assert teks in kode, f"angka {langkah} tidak cocok: {teks}"


def render(halaman, file_mmd: Path) -> None:
    kode = file_mmd.read_text(encoding="utf-8")
    halaman.set_content(HALAMAN.format(js=MERMAID_JS, kode=kode))
    halaman.wait_for_selector("pre.mermaid svg")
    halaman.locator("pre.mermaid svg").screenshot(path=str(file_mmd.with_suffix(".png")))
    print("Tersimpan:", file_mmd.with_suffix(".png").name)


if __name__ == "__main__":
    cek_angka_alur_data()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        halaman = browser.new_page(device_scale_factor=3, viewport={"width": 1400, "height": 900})
        for file_mmd in sorted(FOLDER.glob("*.mmd")):
            render(halaman, file_mmd)
        browser.close()
    sys.exit(0)
