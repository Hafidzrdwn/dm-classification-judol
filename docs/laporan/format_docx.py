"""Fungsi format dokumen Word untuk laporan: gaya, penomoran heading, caption, field, tabel, persamaan.

Semua ukuran mengikuti aturan penulisan laporan: Times New Roman 12 pt, spasi 1,5, margin kiri 4 cm,
atas/kanan/bawah 3 cm, heading bernomor otomatis, caption bernomor field SEQ.
"""

import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
FONT_MATH = "Cambria Math"
HITAM = RGBColor(0, 0, 0)
LEBAR_TEKS_CM = 14.0
# posisi teks heading dan indentasi baris pertama paragraf (lurus dengan judul subbab)
INDENT_CM = 1.0
# heading 3: nomor mulai lurus dengan teks heading 2, teksnya di 2,25 cm
INDENT_H3_CM = 2.25
TWIP_PER_CM = 567
ID_NUM_HEADING = 90
ID_ABSTRACT_HEADING = 90
ID_ABSTRACT_ANGKA = 91
ID_ABSTRACT_HURUF = 92


def twip(cm: float) -> str:
    return str(int(round(cm * TWIP_PER_CM)))


def el(tag: str, **atribut) -> OxmlElement:
    elemen = OxmlElement(tag)
    for kunci, nilai in atribut.items():
        elemen.set(qn(kunci.replace("_", ":", 1)), str(nilai))
    return elemen


def set_font(rpr, nama: str = FONT) -> None:
    """Pasang font ke semua skrip dan buang font tema yang menimpa font eksplisit."""
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = el("w:rFonts")
        rpr.insert(0, rfonts)
    for atribut in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rfonts.attrib.pop(qn(atribut), None)
    for atribut in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(atribut), nama)


def _gaya_paragraf(gaya, ukuran=12, tebal=False, miring=False, rata=WD_ALIGN_PARAGRAPH.JUSTIFY,
                   spasi=1.5, sebelum=0, sesudah=0, baris_pertama=None, kiri=None, gantung=None):
    gaya.font.name = FONT
    gaya.font.size = Pt(ukuran)
    gaya.font.bold = tebal
    gaya.font.italic = miring
    gaya.font.color.rgb = HITAM
    set_font(gaya.element.get_or_add_rPr())
    pf = gaya.paragraph_format
    pf.alignment = rata
    pf.line_spacing = spasi
    pf.space_before = Pt(sebelum)
    pf.space_after = Pt(sesudah)
    pf.widow_control = True
    if gantung is not None:
        pf.left_indent = Cm(kiri or 0)
        pf.first_line_indent = Cm(-gantung)
    else:
        pf.left_indent = Cm(kiri) if kiri is not None else Cm(0)
        pf.first_line_indent = Cm(baris_pertama) if baris_pertama is not None else Cm(0)


def _tambah_gaya_xml(doc, style_id: str, nama: str, jenis: str = "paragraph"):
    """Buat gaya bawaan Word (toc 1, caption, dst.) jika belum ada, dengan nama resmi Word."""
    styles = doc.styles.element
    for gaya in styles.findall(qn("w:style")):
        if gaya.get(qn("w:styleId")) == style_id:
            return doc.styles[gaya.find(qn("w:name")).get(qn("w:val"))]
    elemen = parse_xml(
        f'<w:style {nsdecls("w")} w:type="{jenis}" w:styleId="{style_id}">'
        f'<w:name w:val="{nama}"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>'
        f'<w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:qFormat/></w:style>'
    )
    styles.append(elemen)
    return doc.styles[nama]


def _tab_kanan_bertitik(gaya, posisi_cm: float = LEBAR_TEKS_CM) -> None:
    ppr = gaya.element.get_or_add_pPr()
    tabs = el("w:tabs")
    tabs.append(el("w:tab", w_val="right", w_leader="dot", w_pos=twip(posisi_cm)))
    ppr.append(tabs)


def siapkan_dokumen() -> Document:
    doc = Document()
    _atur_default(doc)
    _atur_gaya(doc)
    _atur_numbering(doc)
    _atur_halaman(doc.sections[0])
    return doc


def _atur_default(doc) -> None:
    # default dokumen: Times New Roman, bahasa Indonesia
    rpr_default = doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
    set_font(rpr_default)
    lang = rpr_default.find(qn("w:lang"))
    if lang is None:
        lang = el("w:lang")
        rpr_default.append(lang)
    lang.set(qn("w:val"), "id-ID")
    lang.set(qn("w:eastAsia"), "id-ID")


def _atur_gaya(doc) -> None:
    gaya = doc.styles
    _gaya_paragraf(gaya["Normal"], baris_pertama=INDENT_CM)

    h1 = gaya["Heading 1"]
    _gaya_paragraf(h1, ukuran=14, tebal=True, rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=18)
    h1.paragraph_format.keep_with_next = True
    h1.paragraph_format.page_break_before = True
    for nama, kiri, gantung in [("Heading 2", INDENT_CM, INDENT_CM), ("Heading 3", INDENT_H3_CM, INDENT_H3_CM - INDENT_CM)]:
        h = gaya[nama]
        _gaya_paragraf(h, tebal=True, rata=WD_ALIGN_PARAGRAPH.LEFT, sebelum=12, kiri=kiri, gantung=gantung)
        h.paragraph_format.keep_with_next = True

    caption = _tambah_gaya_xml(doc, "Caption", "caption")
    _gaya_paragraf(caption, rata=WD_ALIGN_PARAGRAPH.CENTER, spasi=1.0, sebelum=6, sesudah=6)

    judul_depan = gaya.add_style("Judul Depan", WD_STYLE_TYPE.PARAGRAPH)
    _gaya_paragraf(judul_depan, ukuran=14, tebal=True, rata=WD_ALIGN_PARAGRAPH.CENTER, sesudah=18)
    judul_depan.paragraph_format.page_break_before = True
    judul_depan.paragraph_format.keep_with_next = True

    sampul = gaya.add_style("Sampul", WD_STYLE_TYPE.PARAGRAPH)
    _gaya_paragraf(sampul, rata=WD_ALIGN_PARAGRAPH.CENTER, spasi=1.15)

    for nomor, kiri in [(1, 0), (2, 0.6), (3, 1.6)]:
        toc = _tambah_gaya_xml(doc, f"TOC{nomor}", f"toc {nomor}")
        _gaya_paragraf(toc, rata=WD_ALIGN_PARAGRAPH.LEFT, spasi=1.15, sesudah=4, kiri=kiri)
        toc.paragraph_format.right_indent = Cm(0.8)
        _tab_kanan_bertitik(toc)
    daftar_gambar = _tambah_gaya_xml(doc, "TableofFigures", "table of figures")
    _gaya_paragraf(daftar_gambar, rata=WD_ALIGN_PARAGRAPH.LEFT, spasi=1.15, sesudah=4, kiri=2.1, gantung=2.1)
    daftar_gambar.paragraph_format.right_indent = Cm(0.8)
    _tab_kanan_bertitik(daftar_gambar)

    isi_tabel = gaya.add_style("Isi Tabel", WD_STYLE_TYPE.PARAGRAPH)
    _gaya_paragraf(isi_tabel, ukuran=11, rata=WD_ALIGN_PARAGRAPH.LEFT, spasi=1.0)

    gambar = gaya.add_style("Gambar", WD_STYLE_TYPE.PARAGRAPH)
    _gaya_paragraf(gambar, rata=WD_ALIGN_PARAGRAPH.CENTER, spasi=1.0, sebelum=6)
    gambar.paragraph_format.keep_with_next = True

    persamaan = gaya.add_style("Persamaan", WD_STYLE_TYPE.PARAGRAPH)
    _gaya_paragraf(persamaan, rata=WD_ALIGN_PARAGRAPH.LEFT, spasi=1.15, sebelum=6, sesudah=6)
    tabs = el("w:tabs")
    tabs.append(el("w:tab", w_val="center", w_pos=twip(LEBAR_TEKS_CM / 2)))
    tabs.append(el("w:tab", w_val="right", w_pos=twip(LEBAR_TEKS_CM)))
    persamaan.element.get_or_add_pPr().append(tabs)

    pustaka = gaya.add_style("Daftar Pustaka", WD_STYLE_TYPE.PARAGRAPH)
    _gaya_paragraf(pustaka, rata=WD_ALIGN_PARAGRAPH.LEFT, spasi=1.0, sesudah=10, kiri=1.0, gantung=1.0)

    tautan = _tambah_gaya_xml(doc, "Hyperlink", "Hyperlink", jenis="character")
    tautan.font.color.rgb = RGBColor(0x05, 0x63, 0xC1)
    tautan.font.underline = True


def _atur_numbering(doc) -> None:
    numbering = doc.part.numbering_part.element
    heading = f"""
    <w:abstractNum {nsdecls("w")} w:abstractNumId="{ID_ABSTRACT_HEADING}">
      <w:multiLevelType w:val="multilevel"/>
      <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="upperRoman"/><w:pStyle w:val="Heading1"/>
        <w:suff w:val="nothing"/><w:lvlText w:val="BAB %1"/><w:lvlJc w:val="center"/>
        <w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr></w:lvl>
      <w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading2"/><w:isLgl/>
        <w:suff w:val="tab"/><w:lvlText w:val="%1.%2"/><w:lvlJc w:val="left"/>
        <w:pPr><w:tabs><w:tab w:val="num" w:pos="{twip(INDENT_CM)}"/></w:tabs>
        <w:ind w:left="{twip(INDENT_CM)}" w:hanging="{twip(INDENT_CM)}"/></w:pPr></w:lvl>
      <w:lvl w:ilvl="2"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading3"/><w:isLgl/>
        <w:suff w:val="tab"/><w:lvlText w:val="%1.%2.%3"/><w:lvlJc w:val="left"/>
        <w:pPr><w:tabs><w:tab w:val="num" w:pos="{twip(INDENT_H3_CM)}"/></w:tabs>
        <w:ind w:left="{twip(INDENT_H3_CM)}" w:hanging="{twip(INDENT_H3_CM - INDENT_CM)}"/></w:pPr></w:lvl>
    </w:abstractNum>"""
    daftar = []
    for id_abstract, format_angka, teks in [(ID_ABSTRACT_ANGKA, "decimal", "%1."), (ID_ABSTRACT_HURUF, "lowerLetter", "%1.")]:
        daftar.append(f"""
        <w:abstractNum {nsdecls("w")} w:abstractNumId="{id_abstract}">
          <w:multiLevelType w:val="singleLevel"/>
          <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="{format_angka}"/><w:suff w:val="tab"/>
            <w:lvlText w:val="{teks}"/><w:lvlJc w:val="left"/>
            <w:pPr><w:tabs><w:tab w:val="num" w:pos="{twip(INDENT_CM + 0.6)}"/></w:tabs>
            <w:ind w:left="{twip(INDENT_CM + 0.6)}" w:hanging="{twip(0.6)}"/></w:pPr></w:lvl>
        </w:abstractNum>""")
    num_pertama = numbering.find(qn("w:num"))
    for xml in [heading, *daftar]:
        abstract = parse_xml(xml)
        if num_pertama is not None:
            num_pertama.addprevious(abstract)
        else:
            numbering.append(abstract)
    numbering.append(parse_xml(
        f'<w:num {nsdecls("w")} w:numId="{ID_NUM_HEADING}"><w:abstractNumId w:val="{ID_ABSTRACT_HEADING}"/></w:num>'
    ))
    # hubungkan gaya heading ke penomoran bertingkat
    for nama, level in [("Heading 1", 0), ("Heading 2", 1), ("Heading 3", 2)]:
        ppr = doc.styles[nama].element.get_or_add_pPr()
        numpr = el("w:numPr")
        numpr.append(el("w:ilvl", w_val=level))
        numpr.append(el("w:numId", w_val=ID_NUM_HEADING))
        ppr.insert(0, numpr)


def num_daftar_baru(doc, huruf: bool = False) -> int:
    """Instance list baru yang mulai dari 1 lagi."""
    numbering = doc.part.numbering_part.element
    ids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
    num_id = max(ids + [100]) + 1
    id_abstract = ID_ABSTRACT_HURUF if huruf else ID_ABSTRACT_ANGKA
    numbering.append(parse_xml(
        f'<w:num {nsdecls("w")} w:numId="{num_id}"><w:abstractNumId w:val="{id_abstract}"/>'
        f'<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'
    ))
    return num_id


def _atur_halaman(section) -> None:
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(4)
    section.top_margin = Cm(3)
    section.right_margin = Cm(3)
    section.bottom_margin = Cm(3)
    section.header_distance = Cm(1.5)
    section.footer_distance = Cm(1.5)


def atur_nomor_halaman(section, format_angka: str, sampul: bool = False) -> None:
    """Nomor halaman di tengah bawah; sampul (halaman pertama section) tanpa nomor."""
    sectpr = section._sectPr
    lama = sectpr.find(qn("w:pgNumType"))
    if lama is not None:
        sectpr.remove(lama)
    pgnum = el("w:pgNumType", w_fmt=format_angka, w_start=1)
    sectpr.find(qn("w:pgMar")).addnext(pgnum)
    section.different_first_page_header_footer = sampul
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    tambah_field(p, "PAGE", "1")
    if sampul:
        section.first_page_footer.is_linked_to_previous = False


def section_baru(doc):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    _atur_halaman(section)
    return section


def tambah_field(p, instruksi: str, hasil: str = "", rpr_xml: str = "") -> None:
    """Field Word lengkap (begin, instr, separate, hasil tersimpan, end)."""
    def run_dengan(isi):
        r = OxmlElement("w:r")
        if rpr_xml:
            r.append(parse_xml(rpr_xml))
        r.append(isi)
        p._p.append(r)

    run_dengan(el("w:fldChar", w_fldCharType="begin"))
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruksi} "
    run_dengan(instr)
    run_dengan(el("w:fldChar", w_fldCharType="separate"))
    teks = OxmlElement("w:t")
    teks.set(qn("xml:space"), "preserve")
    teks.text = hasil
    run_dengan(teks)
    run_dengan(el("w:fldChar", w_fldCharType="end"))


def tambah_tautan(p, url: str, teks: str) -> None:
    r_id = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    tautan = el("w:hyperlink", r_id=r_id)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rpr.append(el("w:rStyle", w_val="Hyperlink"))
    r.append(rpr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = teks
    r.append(t)
    tautan.append(r)
    p._p.append(tautan)


_ID_BOOKMARK = [0]


def tambah_bookmark(p, nama: str, isi) -> None:
    """Bungkus run yang ditulis fungsi `isi` dengan bookmark (untuk rujukan silang REF)."""
    _ID_BOOKMARK[0] += 1
    p._p.append(el("w:bookmarkStart", w_id=_ID_BOOKMARK[0], w_name=nama))
    isi()
    p._p.append(el("w:bookmarkEnd", w_id=_ID_BOOKMARK[0]))


POLA_MARKUP = re.compile(
    r"(\*\*[^*]+\*\*|\*[^*]+\*|~\{[^}]+\}|\[\[ref:[^\]]+\]\]|\[\[url:[^\]|]+\|[^\]]+\]\]|\n)"
)


def tulis(p, teks: str, rujukan: dict, ukuran: float | None = None, tebal: bool = False) -> None:
    """Tulis teks dengan markup ringan: **tebal**, *miring*, ~{subskrip}, [[ref:label]], [[url:alamat|teks]]."""
    for bagian in POLA_MARKUP.split(teks):
        if not bagian:
            continue
        if bagian == "\n":
            p.add_run().add_break(WD_BREAK.LINE)
            continue
        if bagian.startswith("~{"):
            run = p.add_run(bagian[2:-1])
            run.font.subscript = True
            run.bold = tebal or None
            if ukuran:
                run.font.size = Pt(ukuran)
            continue
        if bagian.startswith("[[ref:"):
            label = bagian[6:-2]
            bookmark, tampil = rujukan.get(label, ("_belum", label))
            tambah_field(p, f"REF {bookmark} \\h", tampil)
            continue
        if bagian.startswith("[[url:"):
            url, tampil = bagian[6:-2].split("|", 1)
            tambah_tautan(p, url, tampil)
            continue
        run_tebal = tebal
        run_miring = False
        if bagian.startswith("**") and bagian.endswith("**"):
            bagian, run_tebal = bagian[2:-2], True
        elif bagian.startswith("*") and bagian.endswith("*") and len(bagian) > 1:
            bagian, run_miring = bagian[1:-1], True
        run = p.add_run(bagian)
        run.bold = run_tebal or None
        run.italic = run_miring or None
        if ukuran:
            run.font.size = Pt(ukuran)


def atur_tabel(tabel, lebar_cm: list[float], garis: bool = True) -> None:
    tbl = tabel._tbl
    tblpr = tbl.tblPr
    tabel.alignment = WD_TABLE_ALIGNMENT.CENTER
    total = sum(lebar_cm)
    tblw = tblpr.find(qn("w:tblW"))
    if tblw is None:
        tblw = el("w:tblW")
        tblpr.append(tblw)
    tblw.set(qn("w:w"), twip(total))
    tblw.set(qn("w:type"), "dxa")
    tblpr.append(el("w:tblLayout", w_type="fixed"))
    batas = el("w:tblBorders")
    for sisi in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        if garis:
            batas.append(el(f"w:{sisi}", w_val="single", w_sz=4, w_space=0, w_color="000000"))
        else:
            batas.append(el(f"w:{sisi}", w_val="nil"))
    tblpr.append(batas)
    margin = el("w:tblCellMar")
    for sisi, nilai in [("top", 40), ("left", 85), ("bottom", 40), ("right", 85)]:
        margin.append(el(f"w:{sisi}", w_w=nilai, w_type="dxa"))
    tblpr.append(margin)
    grid = tbl.tblGrid
    for kolom, lebar in zip(grid.findall(qn("w:gridCol")), lebar_cm):
        kolom.set(qn("w:w"), twip(lebar))
    for baris in tabel.rows:
        for sel, lebar in zip(baris.cells, lebar_cm):
            sel.width = Cm(lebar)
            sel.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def tandai_header(baris) -> None:
    trpr = baris._tr.get_or_add_trPr()
    trpr.append(el("w:cantSplit"))
    trpr.append(el("w:tblHeader"))
    for sel in baris.cells:
        tcpr = sel._tc.get_or_add_tcPr()
        tcpr.append(el("w:shd", w_val="clear", w_color="auto", w_fill="E7E6E6"))


def baris_tidak_terpotong(baris) -> None:
    baris._tr.get_or_add_trPr().append(el("w:cantSplit"))


# ---- persamaan (Office Math) ----

def m_teks(teks: str, tegak: bool = False) -> str:
    gaya = '<m:rPr><m:sty m:val="p"/></m:rPr>' if tegak else ""
    return (f'<m:r>{gaya}<w:rPr><w:rFonts w:ascii="{FONT_MATH}" w:hAnsi="{FONT_MATH}"/></w:rPr>'
            f'<m:t xml:space="preserve">{teks}</m:t></m:r>')


def m_pecahan(atas: str, bawah: str) -> str:
    return f"<m:f><m:num>{atas}</m:num><m:den>{bawah}</m:den></m:f>"


def m_sub(dasar: str, bawah: str) -> str:
    return f"<m:sSub><m:e>{dasar}</m:e><m:sub>{bawah}</m:sub></m:sSub>"


def m_kurung(isi: str) -> str:
    return f"<m:d><m:dPr/><m:e>{isi}</m:e></m:d>"


def m_sigma(bawah: str, isi: str) -> str:
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/><m:supHide m:val="1"/></m:naryPr>'
            f"<m:sub>{bawah}</m:sub><m:sup/><m:e>{isi}</m:e></m:nary>")


def m_fungsi(nama: str, isi: str) -> str:
    return f"<m:func><m:fName>{m_teks(nama, tegak=True)}</m:fName><m:e>{isi}</m:e></m:func>"


def m_pangkat(dasar: str, atas: str) -> str:
    return f"<m:sSup><m:e>{dasar}</m:e><m:sup>{atas}</m:sup></m:sSup>"


def tambah_persamaan(doc, isi_math: str, nomor: str) -> None:
    """Rumus di tengah (mode tampilan) dan nomor rata kanan, dalam tabel tanpa garis."""
    tabel = doc.add_table(rows=1, cols=3)
    atur_tabel(tabel, [1.6, 10.8, 1.6], garis=False)
    kiri, tengah, kanan = tabel.rows[0].cells
    for sel in (kiri, tengah, kanan):
        sel.paragraphs[0].style = "Persamaan"
    tengah.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    tengah.paragraphs[0]._p.append(parse_xml(
        f'<m:oMathPara {nsdecls("m", "w")}><m:oMath>{isi_math}</m:oMath></m:oMathPara>'))
    kanan.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    kanan.paragraphs[0].add_run(f"({nomor})")


def tambah_baris_baru(run) -> None:
    run.add_break(WD_BREAK.LINE)
