"""Galatasaray Üniversitesi FBE Dönem Projesi Yazım Kılavuzu'na uygun Word raporu üretir.

    python3 rapor/build_report.py          →  rapor/Donem_Projesi_Raporu.docx

Kılavuzdan uygulanan kurallar:
- A4; kenar boşlukları sol 3,5 · üst 3,5 · sağ 2,5 · alt 2,5 cm; Times New Roman 12 punto
- metin 1,5 satır aralığı, paragraflar kenardan başlar, paragraflar arası bir satır; noktadan sonra iki boşluk
- şekil/tablo açıklamaları 1 aralık; şekil açıklaması altta, tablo açıklaması üstte; numara "bölüm.sıra" (eklerde harf)
- tüm ilk sayfalarda başlık üstten 5 cm aşağıda, başlıktan sonra 3 aralık boşluk
- dış kapak numarasız; iç kapak sayılır ama numara yazılmaz; ön kısım Romen rakamı (ii'den başlar), alt orta, alttan 1,5 cm
- metin kısmı Arap rakamı, üst orta, üstten 1,5 cm; bölüm, kaynakça ve eklerin ilk sayfalarında numara yok
- denklemler bölüm içinde (4.1) biçiminde numaralı, sağa dayalı
- kaynaklar metinde ilk geçiş sırasına göre [n] biçiminde numaralı; atıf yapılmayan kaynak listelenmez
- kapak: kılavuz Ek A ölçüleri (3, 9–13, 15, 16, 19, 20, 21, 28 cm), tüm bilgiler ortalı

İçindekiler, şekiller ve tablolar listeleri Word alanıdır; Word'de açınca güncellenir.
"""
from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import content_body as CB  # noqa: E402
import content_front as CF  # noqa: E402
from content_refs import REFS  # noqa: E402

OUT_DOCX = HERE / "Donem_Projesi_Raporu.docx"
FONT = "Times New Roman"
TEXT_W = 15.0                      # 21 − 3,5 − 2,5 cm
FIRST_TITLE_BEFORE = Pt(42.5)      # 5 cm − 3,5 cm üst boşluk
FIRST_TITLE_AFTER = Pt(36)         # 3 aralık
XSL_PATH = Path("/Applications/Microsoft Word.app/Contents/Resources/mathml2omml.xsl")


# ============================================================================ yardımcılar
def tr_upper(s: str) -> str:
    return s.replace("i", "İ").replace("ı", "I").upper()


def two_spaces(s: str) -> str:
    """Kılavuz: noktadan sonra iki karakter boşluk (cümle sonları)."""
    return re.sub(r"(?<=[a-zçğıöşü0-9)%\]])([.!?]) (?=[A-ZÇĞİÖŞÜ])", r"\1  ", s)


def set_run_font(run, size=None, bold=None, italic=None, name=FONT):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


def style_font(style, size, bold=False, italic=False, name=FONT):
    style.font.name = name
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for a in list(rfonts.attrib):
        if "Theme" in a or "theme" in a:
            del rfonts.attrib[a]
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), name)


def para_fmt(style_or_par, before=0, after=0, line=1.0, align=None, keep_next=False, indent_left=None,
             first_line=None, keep_together=False):
    pf = style_or_par.paragraph_format
    pf.space_before = Pt(before) if not hasattr(before, "pt") else before
    pf.space_after = Pt(after) if not hasattr(after, "pt") else after
    pf.line_spacing = line
    if align is not None:
        pf.alignment = align
    pf.keep_with_next = keep_next
    pf.keep_together = keep_together
    pf.widow_control = True
    if indent_left is not None:
        pf.left_indent = Cm(indent_left)
    if first_line is not None:
        pf.first_line_indent = Cm(first_line)


def set_outline(style, level):
    ppr = style.element.get_or_add_pPr()
    el = ppr.find(qn("w:outlineLvl"))
    if el is None:
        el = OxmlElement("w:outlineLvl")
        ppr.append(el)
    el.set(qn("w:val"), str(level))


def add_tab_stops(par, stops):
    for pos_cm, align, leader in stops:
        ts = par.paragraph_format.tab_stops.add_tab_stop(Cm(pos_cm), align)
        if leader:
            ts._element.set(qn("w:leader"), leader)


def add_simple_field(par, instr, placeholder="1", size=12):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instr)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), FONT)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(size * 2))
    rpr.extend([rf, sz])
    t = OxmlElement("w:t")
    t.text = placeholder
    r.extend([rpr, t])
    fld.append(r)
    par._p.append(fld)


def add_complex_field(par, instr, placeholder):
    def run_with(child):
        r = OxmlElement("w:r")
        r.append(child)
        return r
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    b.set(qn("w:dirty"), "true")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = placeholder
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    for child in (b, it, sep, t, e):
        par._p.append(run_with(child))


def set_cell_borders(cell, **edges):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    order = ["top", "left", "bottom", "right"]
    for edge in [e for e in order if e in edges]:   # şema sırası
        val = edges[edge]
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            borders.append(el)
        if val is None:
            el.set(qn("w:val"), "nil")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(val))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "000000")


def set_cell_margins(table, top=40, bottom=40, left=70, right=70):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{k}")
        el.set(qn("w:w"), str(v))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    look = tblPr.find(qn("w:tblLook"))
    if look is not None:
        look.addprevious(mar)        # şema sırası: … tblLayout, tblCellMar, tblLook
    else:
        tblPr.append(mar)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)
    cs = OxmlElement("w:cantSplit")
    trPr.append(cs)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


# ---------------------------------------------------------------------------- matematik (LaTeX → OMML)
_XSLT = None


def omml(latex: str):
    global _XSLT
    try:
        import latex2mathml.converter
        from lxml import etree
        if _XSLT is None:
            _XSLT = etree.XSLT(etree.parse(str(XSL_PATH)))
        mml = latex2mathml.converter.convert(latex)
        res = _XSLT(etree.fromstring(mml.encode("utf-8")))
        return parse_xml(etree.tostring(res.getroot()))
    except Exception as exc:  # Word yoksa düz metne düş
        print(f"  [uyarı] denklem OMML'e çevrilemedi ({exc}); düz metin kullanılıyor: {latex[:40]}")
        return None


# ---------------------------------------------------------------------------- görseller
IMG_DIR = HERE / "_gorseller"


def web_safe_image(src: Path, width_cm: float, dpi: int = 300) -> Path:
    """Word'ün rahat çizmesi için: RGB (alfa kanalı yok), basılı genişlikte en fazla 300 dpi, DPI bilgisi yazılı PNG."""
    from PIL import Image
    IMG_DIR.mkdir(exist_ok=True)
    out = IMG_DIR / src.name
    im = Image.open(src)
    if im.mode != "RGB":
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.getchannel("A") if "A" in im.getbands() else None)
        im = bg
    target_w = int(round(width_cm / 2.54 * dpi))
    if im.width > target_w:
        im = im.resize((target_w, int(round(im.height * target_w / im.width))), Image.LANCZOS)
    im.save(out, format="PNG", dpi=(dpi, dpi), optimize=True)
    return out


# ============================================================================ belge ve stiller
class Report:
    def __init__(self):
        self.doc = Document()
        self.cites: dict[str, int] = {}
        self.labels: dict[str, str] = {}
        self._setup_styles()
        self.section = self.doc.sections[0]
        self._page_setup(self.section)
        zoom = self.doc.settings.element.find(qn("w:zoom"))
        if zoom is not None and zoom.get(qn("w:percent")) is None:
            zoom.set(qn("w:percent"), "100")
        view = OxmlElement("w:view")            # Sayfa Düzeni (Print Layout) görünümünde açılsın
        view.set(qn("w:val"), "print")
        if zoom is not None:
            zoom.addprevious(view)

    # ------------------------------------------------------------------ stiller
    def _setup_styles(self):
        st = self.doc.styles
        # belge dili Türkçe
        rpr_default = self.doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
        lang = rpr_default.find(qn("w:lang"))
        if lang is None:
            lang = OxmlElement("w:lang")
            rpr_default.append(lang)
        lang.set(qn("w:val"), "tr-TR")
        lang.set(qn("w:eastAsia"), "tr-TR")

        normal = st["Normal"]
        style_font(normal, 12)
        para_fmt(normal, before=0, after=12, line=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

        for name, size, before, after in (("Heading 1", 14, FIRST_TITLE_BEFORE, FIRST_TITLE_AFTER),
                                          ("Heading 2", 12, Pt(18), Pt(12)), ("Heading 3", 12, Pt(12), Pt(6))):
            s = st[name]
            style_font(s, size, bold=True)
            para_fmt(s, before=before, after=after, line=1.5, align=WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)

        def new(name, base="Normal", kind=WD_STYLE_TYPE.PARAGRAPH):
            s = st.add_style(name, kind)
            s.base_style = st[base]
            s.quick_style = True
            return s

        s = new("OnBaslik")                # ön kısım başlıkları (İçindekiler'de görünür)
        style_font(s, 14, bold=True)
        para_fmt(s, before=FIRST_TITLE_BEFORE, after=FIRST_TITLE_AFTER, line=1.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
        set_outline(s, 0)
        s = new("OnBaslikListesiz")         # İçindekiler başlığı (kendisi listede yer almaz)
        style_font(s, 14, bold=True)
        para_fmt(s, before=FIRST_TITLE_BEFORE, after=FIRST_TITLE_AFTER, line=1.5,
                 align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
        s = new("SekilBasligi")
        style_font(s, 11)
        para_fmt(s, before=6, after=24, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_together=True)
        s = new("TabloBasligi")
        style_font(s, 11)
        para_fmt(s, before=24, after=6, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True,
                 keep_together=True)
        s = new("TabloMetni")
        style_font(s, 10)
        para_fmt(s, before=0, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
        s = new("TabloNotu")
        style_font(s, 9.5)
        para_fmt(s, before=3, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
        s = new("Kaynak")
        style_font(s, 12)
        para_fmt(s, before=0, after=8, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT, indent_left=1.0, first_line=-1.0)
        s = new("Kod")
        style_font(s, 9, name="Courier New")
        para_fmt(s, before=0, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
        s = new("Denklem")
        style_font(s, 12)
        para_fmt(s, before=12, after=12, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
        s = new("Madde")
        style_font(s, 12)
        para_fmt(s, before=0, after=6, line=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent_left=0.9, first_line=-0.5)
        s = new("Kapak")
        style_font(s, 12)
        para_fmt(s, before=0, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        s = new("ListeMetni")              # kısaltmalar
        style_font(s, 12)
        para_fmt(s, before=0, after=4, line=1.15, align=WD_ALIGN_PARAGRAPH.LEFT)

        for lvl in (1, 2, 3):              # İçindekiler satırları
            name = f"toc {lvl}"
            try:
                s = st[name]
            except KeyError:
                s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
                s.base_style = st["Normal"]
            # Word yerleşik "TOC n" kimliğini bekler; python-docx'in "toc1" özel stilini yok sayıp
            # kendi 1,5 aralıklı stilini kullanıyordu (içindekiler 3 sayfaya yayılıyordu).
            s._element.set(qn("w:styleId"), f"TOC{lvl}")
            s._element.attrib.pop(qn("w:customStyle"), None)
            style_font(s, 12, bold=False)
            para_fmt(s, before=0, after=4, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT,
                     indent_left=0.6 * (lvl - 1))
            s.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
            s.paragraph_format.tab_stops[0]._element.set(qn("w:leader"), "dot")

        hdr = st["Header"] if "Header" in [x.name for x in st] else None
        if hdr is not None:
            style_font(hdr, 12)

    # ------------------------------------------------------------------ bölümler ve sayfa numarası
    @staticmethod
    def _page_setup(sec, cover=False):
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin, sec.right_margin = Cm(3.5), Cm(2.5)
        sec.top_margin, sec.bottom_margin = Cm(3.5), Cm(2.5)
        sec.header_distance, sec.footer_distance = Cm(1.5), Cm(1.5)

    @staticmethod
    def _pgnum(sec, fmt="decimal", start=None):
        sectPr = sec._sectPr
        pg = sectPr.find(qn("w:pgNumType"))
        if pg is None:
            pg = OxmlElement("w:pgNumType")
            cols = sectPr.find(qn("w:cols"))
            if cols is not None:
                cols.addprevious(pg)
            else:
                sectPr.append(pg)
        pg.set(qn("w:fmt"), fmt)
        if start is None:
            if qn("w:start") in pg.attrib:
                del pg.attrib[qn("w:start")]
        else:
            pg.set(qn("w:start"), str(start))

    @staticmethod
    def _clear(hf):
        hf.is_linked_to_previous = False
        for p in hf.paragraphs:
            for r in list(p.runs):
                r._element.getparent().remove(r._element)
        return hf.paragraphs[0]

    def new_section(self, kind: str):
        """kind: 'inner_cover' | 'front_first' | 'front' | 'body_first' | 'body'."""
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        # bölüm sonu işaretini taşıyan boş paragraf yer kaplamasın (boş sayfa oluşmasın)
        brk = self.doc.paragraphs[-1]
        brk.paragraph_format.space_before = Pt(0)
        brk.paragraph_format.space_after = Pt(0)
        brk.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        brk.paragraph_format.line_spacing = Pt(1)
        mrpr = brk._p.get_or_add_pPr().get_or_add_rPr() if hasattr(brk._p.get_or_add_pPr(), "get_or_add_rPr") else None
        if mrpr is None:
            ppr = brk._p.get_or_add_pPr()
            mrpr = ppr.find(qn("w:rPr"))
            if mrpr is None:
                mrpr = OxmlElement("w:rPr")
                sect = ppr.find(qn("w:sectPr"))
                (sect.addprevious(mrpr) if sect is not None else ppr.append(mrpr))
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), "2")
        mrpr.append(sz)
        self._page_setup(sec)
        if kind == "inner_cover":
            self._pgnum(sec, "lowerRoman", 1)
            sec.different_first_page_header_footer = False
        elif kind == "front_first":
            self._pgnum(sec, "lowerRoman", None)
            sec.different_first_page_header_footer = False
            p = self._clear(sec.footer)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_simple_field(p, "PAGE", "ii")
        elif kind == "front":
            self._pgnum(sec, "lowerRoman", None)
            sec.different_first_page_header_footer = False
        elif kind == "body_first":
            self._pgnum(sec, "decimal", 1)
            sec.different_first_page_header_footer = True
            p = self._clear(sec.header)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_simple_field(p, "PAGE", "1")
            self._clear(sec.footer)
            self._clear(sec.first_page_header)
            self._clear(sec.first_page_footer)
        elif kind == "body":
            self._pgnum(sec, "decimal", None)
            sec.different_first_page_header_footer = True
        self.section = sec
        return sec

    # ------------------------------------------------------------------ satır içi biçim
    def resolve(self, text: str) -> str:
        """[@a; @b] → [1, 2];  {fig:x} → Şekil 4.1;  {tab:x} → Tablo 4.1;  {eq:x} → (4.1)."""
        def cite(m):
            keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
            nums = []
            for k in keys:
                if k not in REFS:
                    raise KeyError(f"Kaynak bulunamadı: {k}")
                if k not in self.cites:
                    self.cites[k] = len(self.cites) + 1
                nums.append(self.cites[k])
            nums = sorted(set(nums))
            parts, i = [], 0
            while i < len(nums):
                j = i
                while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                    j += 1
                parts.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else
                             (f"{nums[i]}, {nums[j]}" if j == i + 1 else str(nums[i])))
                i = j + 1
            return "[" + ", ".join(parts) + "]"

        text = re.sub(r"\[(@[^\]]+)\]", cite, text)

        def ref(m):
            key = f"{m.group(1)}:{m.group(2)}"
            if key not in self.labels:
                raise KeyError(f"Etiket bulunamadı: {key}")
            return self.labels[key]
        return re.sub(r"\{(fig|tab|eq|sec):([\w\-]+)\}", ref, text)

    def add_inline(self, par, text, size=None, bold=None, italic=None, lang=None, resolve=True,
                   spacing=True):
        if resolve:
            text = self.resolve(text)
        tokens = re.split(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|\$[^$]+?\$|==.+?==)", text)
        for tok in tokens:
            if not tok:
                continue
            b, it, hl = bold, italic, False
            if tok.startswith("**") and tok.endswith("**"):
                tok, b = tok[2:-2], True
            elif tok.startswith("==") and tok.endswith("=="):
                tok, hl = tok[2:-2], True
            elif tok.startswith("$") and tok.endswith("$") and len(tok) > 2:
                el = omml(tok[1:-1])
                if el is not None:
                    par._p.append(el)
                    continue
                tok, it = tok[1:-1], True
            elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
                tok, it = tok[1:-1], True
            if spacing:
                tok = two_spaces(tok)
            run = par.add_run(tok)
            set_run_font(run, size=size, bold=b or None, italic=it or None)
            if hl:
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            if lang:
                rpr = run._element.get_or_add_rPr()
                le = OxmlElement("w:lang")
                le.set(qn("w:val"), lang)
                rpr.append(le)
        return par

    # ------------------------------------------------------------------ blok türleri
    def p(self, text, style=None, align=None, lang=None, **kw):
        par = self.doc.add_paragraph(style=style)
        if align is not None:
            par.alignment = align
        self.add_inline(par, text, lang=lang, **kw)
        return par

    def heading(self, text, level):
        par = self.doc.add_paragraph(style=f"Heading {level}")
        self.add_inline(par, text, spacing=False)
        return par

    def front_title(self, text, in_toc=True):
        par = self.doc.add_paragraph(style="OnBaslik" if in_toc else "OnBaslikListesiz")
        self.add_inline(par, text, spacing=False)
        return par

    def bullets(self, items, numbered=False, lang=None):
        for i, it in enumerate(items, 1):
            par = self.doc.add_paragraph(style="Madde")
            mark = f"{i}." if numbered else "•"
            par.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
            self.add_inline(par, f"{mark}\t{it}", lang=lang)
        # listeden sonra paragraf aralığı
        par.paragraph_format.space_after = Pt(12)

    def equation(self, latex, label):
        widths = [1.6, TEXT_W - 3.2, 1.6]
        t = self.doc.add_table(rows=1, cols=3)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        set_cell_margins(t, top=0, bottom=0, left=0, right=0)
        cells = t.rows[0].cells
        for cell, w in zip(cells, widths):
            cell.width = Cm(w)
            tcPr = cell._tc.get_or_add_tcPr()
            va = OxmlElement("w:vAlign")
            va.set(qn("w:val"), "center")
            tcPr.append(va)
        for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w * 567)))
        no_split(t.rows[0])
        par = cells[1].paragraphs[0]
        par.style = self.doc.styles["Denklem"]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        el = omml(latex)
        if el is not None:
            mp = OxmlElement("m:oMathPara")
            mp.append(el)
            par._p.append(mp)
        else:
            rr = par.add_run(latex)
            set_run_font(rr, italic=True)
        num = cells[2].paragraphs[0]
        num.style = self.doc.styles["Denklem"]
        num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = num.add_run(self.labels[f"eq:{label}"])
        set_run_font(r)

    def figure(self, path, label, caption, width=TEXT_W):
        path = web_safe_image(ROOT / path, min(width, TEXT_W))
        par = self.doc.add_paragraph()
        para_fmt(par, before=24, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
        par.add_run().add_picture(str(path), width=Cm(min(width, TEXT_W)))
        cap = self.doc.add_paragraph(style="SekilBasligi")
        num = self.labels[f"fig:{label}"]
        r = cap.add_run(num + " : ")
        set_run_font(r, size=11, bold=True)
        self.add_inline(cap, caption, size=11, spacing=False)

    def table(self, label, caption, header, rows, widths, align, note=None, size=10, header_size=None):
        cap = self.doc.add_paragraph(style="TabloBasligi")
        r = cap.add_run(self.labels[f"tab:{label}"] + " : ")
        set_run_font(r, size=11, bold=True)
        self.add_inline(cap, caption, size=11, spacing=False)

        scale = min(1.0, TEXT_W / sum(widths))
        widths = [w * scale for w in widths]
        t = self.doc.add_table(rows=len(rows) + 1, cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        set_cell_margins(t)
        jmap = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}
        for ri, vals in enumerate([header] + rows):
            row = t.rows[ri]
            if ri == 0:
                repeat_header(row)
            else:
                no_split(row)
            for ci, val in enumerate(vals):
                cell = row.cells[ci]
                cell.width = Cm(widths[ci])
                par = cell.paragraphs[0]
                par.style = self.doc.styles["TabloMetni"]
                par.alignment = jmap[align[ci]] if ri > 0 else (
                    WD_ALIGN_PARAGRAPH.LEFT if align[ci] == "l" else WD_ALIGN_PARAGRAPH.CENTER)
                self.add_inline(par, str(val), size=(header_size or size) if ri == 0 else size,
                                bold=(ri == 0), spacing=False)
                edges = {"left": None, "right": None}
                if ri == 0:
                    edges.update(top=12, bottom=6)
                if ri == len(rows):
                    edges.update(bottom=12)
                set_cell_borders(cell, **edges)
        if len(rows) <= 20:                 # kısa tablolar sayfa sonunda bölünmesin
            for row in t.rows[:-1]:
                for cell in row.cells:
                    for cp in cell.paragraphs:
                        cp.paragraph_format.keep_with_next = True
        # sütun genişlikleri (tblGrid)
        grid = t._tbl.tblGrid
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w * 567)))
        if note:
            n = self.doc.add_paragraph(style="TabloNotu")
            self.add_inline(n, note, size=9.5, spacing=False)
        sp = self.doc.add_paragraph()
        para_fmt(sp, before=0, after=12, line=1.0)
        sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        sp.paragraph_format.line_spacing = Pt(12)

    def code(self, text):
        par = self.doc.add_paragraph(style="Kod")
        lines = text.split("\n")
        for i, ln in enumerate(lines):
            r = par.add_run(ln)
            set_run_font(r, size=9, name="Courier New")
            if i < len(lines) - 1:
                r.add_break(WD_BREAK.LINE)
        par.paragraph_format.space_after = Pt(12)

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ============================================================================ numaralandırma (1. geçiş)
def number_blocks(rep: Report, chapters, appendices):
    """Şekil/tablo/denklem numaralarını ve alt başlık numaralarını belirler; atıf sırasını hesaplar."""
    def scan_text(txt):
        # yalnızca atıf sırasını belirlemek için çözümle (etiketler henüz tam değilse geç)
        for m in re.finditer(r"\[(@[^\]]+)\]", txt):
            for k in m.group(1).split(";"):
                k = k.strip().lstrip("@")
                if k not in REFS:
                    raise KeyError(f"Kaynak bulunamadı: {k}")
                if k not in rep.cites:
                    rep.cites[k] = len(rep.cites) + 1

    for ch in list(chapters) + list(appendices):
        prefix = ch["num"]
        nf = nt = ne = 0
        h2 = h3 = 0
        for b in ch["blocks"]:
            kind = b[0]
            if kind == "h2":
                h2 += 1
                h3 = 0
                if len(b) > 2 and b[2]:
                    rep.labels[f"sec:{b[2]}"] = f"{prefix}.{h2}"
            elif kind == "h3":
                h3 += 1
                if len(b) > 2 and b[2]:
                    rep.labels[f"sec:{b[2]}"] = f"{prefix}.{h2}.{h3}"
            elif kind == "fig":
                nf += 1
                rep.labels[f"fig:{b[2]}"] = f"Şekil {prefix}.{nf}"
            elif kind == "tab":
                nt += 1
                rep.labels[f"tab:{b[1]}"] = f"Tablo {prefix}.{nt}"
            elif kind == "eq":
                ne += 1
                rep.labels[f"eq:{b[2]}"] = f"({prefix}.{ne})"
    # atıf sırası: belge sırasıyla tüm metinler
    for ch in list(chapters) + list(appendices):
        for b in ch["blocks"]:
            kind = b[0]
            if kind in ("p", "h2", "h3", "note"):
                scan_text(b[1])
            elif kind == "bul" or kind == "num":
                for it in b[1]:
                    scan_text(it)
            elif kind == "fig":
                scan_text(b[3])
            elif kind == "tab":
                scan_text(b[2])
                if len(b) > 4 and isinstance(b[4], dict) and b[4].get("note"):
                    scan_text(b[4]["note"])


# ============================================================================ bölümleri yaz (2. geçiş)
def write_blocks(rep: Report, ch):
    prefix = ch["num"]
    h2 = h3 = 0
    for b in ch["blocks"]:
        kind = b[0]
        if kind == "p":
            rep.p(b[1], **(b[2] if len(b) > 2 else {}))
        elif kind == "h2":
            h2 += 1
            h3 = 0
            rep.heading(f"{prefix}.{h2} {tr_upper(b[1])}", 2)
        elif kind == "h3":
            h3 += 1
            rep.heading(f"{prefix}.{h2}.{h3} {b[1]}", 3)
        elif kind == "bul":
            rep.bullets(b[1])
        elif kind == "num":
            rep.bullets(b[1], numbered=True)
        elif kind == "eq":
            rep.equation(b[1], b[2])
        elif kind == "fig":
            rep.figure(b[1], b[2], b[3], *(b[4:5]))
        elif kind == "tab":
            label, caption, spec = b[1], b[2], b[3]
            opts = b[4] if len(b) > 4 else {}
            header, rows, widths, align = spec() if callable(spec) else spec
            rep.table(label, caption, header, rows, widths, align, note=opts.get("note"),
                      size=opts.get("size", 10), header_size=opts.get("header_size"))
        elif kind == "code":
            rep.code(b[1])
        elif kind == "note":
            rep.p(b[1], style="TabloNotu")
        elif kind == "pagebreak":
            rep.page_break()
        else:
            raise ValueError(kind)


def cover(rep: Report, info):
    """Kılavuz Ek A: konumlar sayfanın üst kenarından ölçülür (çerçeveli paragraflar)."""
    def framed(text, y_cm, size=12, bold=False, highlight=False, group=None):
        par = rep.doc.add_paragraph(style="Kapak")
        ppr = par._p.get_or_add_pPr()
        fp = OxmlElement("w:framePr")
        fp.set(qn("w:w"), str(int(TEXT_W * 567)))
        fp.set(qn("w:hSpace"), "0")
        fp.set(qn("w:wrap"), "notBeside")
        fp.set(qn("w:vAnchor"), "page")
        fp.set(qn("w:hAnchor"), "margin")
        fp.set(qn("w:xAlign"), "center")
        fp.set(qn("w:y"), str(int(y_cm * 567)))
        ps = ppr.find(qn("w:pStyle"))
        if ps is not None:
            ps.addnext(fp)           # şema sırası: pStyle → … → framePr
        else:
            ppr.insert(0, fp)
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rep.add_inline(par, text, size=size, bold=bold, resolve=False, spacing=False)
        return par

    framed("T.C. GALATASARAY ÜNİVERSİTESİ", 3.0, 14, True)
    framed("FEN BİLİMLERİ ENSTİTÜSÜ", 3.65, 14, True)
    # başlık: 9–13 cm arası, en fazla dört satır (aynı çerçevede iki paragraf)
    framed(info["title_tr"], 9.0, info.get("title_size", 13), True)
    framed(info["title_en"], 9.0, info.get("title_size", 13), True)
    framed("DÖNEM PROJESİ", 15.0, 12, True)
    framed(info["author"], 16.0, 12, True)
    framed(f"Anabilim Dalı : {info['anabilim']}", 19.0)
    framed(f"Programı : {info['program']}", 20.0)
    framed(f"Danışmanı : {info['advisor']}", 21.0)
    framed(info["date"], 28.0, 12, True)


def build():
    rep = Report()
    number_blocks(rep, CB.CHAPTERS, CB.APPENDICES)

    # 1) dış kapak  2) iç kapak
    cover(rep, CF.COVER)
    rep.new_section("inner_cover")
    cover(rep, CF.COVER)

    # 3) önsöz (ii)
    rep.new_section("front_first")
    rep.front_title("ÖNSÖZ")
    for t in CF.ONSOZ["paragraphs"]:
        rep.p(t, resolve=False)
    sig = rep.doc.add_paragraph()
    para_fmt(sig, before=36, after=0, line=1.15, align=WD_ALIGN_PARAGRAPH.RIGHT)
    rep.add_inline(sig, CF.ONSOZ["date"], resolve=False)
    sig2 = rep.doc.add_paragraph()
    para_fmt(sig2, before=0, after=0, line=1.15, align=WD_ALIGN_PARAGRAPH.RIGHT)
    rep.add_inline(sig2, CF.ONSOZ["name"], resolve=False)

    # 4) içindekiler
    rep.new_section("front")
    rep.front_title("İÇİNDEKİLER", in_toc=False)
    par = rep.doc.add_paragraph()
    para_fmt(par, line=1.15)
    add_complex_field(par, 'TOC \\o "1-3" \\h \\z \\u',
                      "İçindekiler: Word'de bu alana sağ tıklayıp “Alanı Güncelleştir”i seçin (veya F9).")

    # 5) kısaltmalar
    rep.new_section("front")
    rep.front_title("KISALTMALAR")
    for ab, desc in CF.KISALTMALAR:
        par = rep.doc.add_paragraph(style="ListeMetni")
        par.paragraph_format.left_indent = Cm(3.0)
        par.paragraph_format.first_line_indent = Cm(-3.0)
        add_tab_stops(par, [(3.0, WD_TAB_ALIGNMENT.LEFT, None)])
        r = par.add_run(ab)
        set_run_font(r, bold=True)
        rep.add_inline(par, "\t" + desc, resolve=False, spacing=False)

    # 6) şekiller listesi  7) tablolar listesi
    rep.new_section("front")
    rep.front_title("ŞEKİLLER LİSTESİ")
    par = rep.doc.add_paragraph()
    para_fmt(par, line=1.15)
    add_complex_field(par, 'TOC \\h \\z \\t "SekilBasligi,1"', "Şekiller listesi: alanı güncelleyin (F9).")
    rep.new_section("front")
    rep.front_title("TABLOLAR LİSTESİ")
    par = rep.doc.add_paragraph()
    para_fmt(par, line=1.15)
    add_complex_field(par, 'TOC \\h \\z \\t "TabloBasligi,1"', "Tablolar listesi: alanı güncelleyin (F9).")

    # 8) özet  9) abstract
    rep.new_section("front")
    rep.front_title("ÖZET")
    for t in CF.OZET["paragraphs"]:
        rep.p(t, resolve=False)
    rep.p(f"**Anahtar Kelimeler:** {CF.OZET['keywords']}", resolve=False, align=WD_ALIGN_PARAGRAPH.LEFT)
    rep.new_section("front")
    rep.front_title("ABSTRACT")
    for blk in CF.ABSTRACT["blocks"]:
        if blk[0] == "h":
            par = rep.doc.add_paragraph()
            para_fmt(par, before=6, after=6, line=1.5, keep_next=True, align=WD_ALIGN_PARAGRAPH.LEFT)
            rep.add_inline(par, blk[1], bold=True, resolve=False, lang="en-US", spacing=False)
        else:
            rep.p(blk[1], resolve=False, lang="en-US")
    rep.p(f"**Keywords:** {CF.ABSTRACT['keywords']}", resolve=False, lang="en-US", align=WD_ALIGN_PARAGRAPH.LEFT)

    # 10–12) metin bölümleri
    for i, ch in enumerate(CB.CHAPTERS):
        rep.new_section("body_first" if i == 0 else "body")
        rep.heading(f"{ch['num']}. {tr_upper(ch['title'])}", 1)
        write_blocks(rep, ch)

    # 13) kaynakça
    rep.new_section("body")
    rep.heading("KAYNAKÇA", 1)
    for key, n in sorted(rep.cites.items(), key=lambda t: t[1]):
        par = rep.doc.add_paragraph(style="Kaynak")
        par.paragraph_format.tab_stops.add_tab_stop(Cm(1.0))
        rep.add_inline(par, f"[{n}]\t{REFS[key]}", resolve=False, spacing=False)

    # 14) ekler
    for ap in CB.APPENDICES:
        rep.new_section("body")
        rep.heading(f"EK {ap['num']}: {tr_upper(ap['title'])}", 1)
        write_blocks(rep, ap)

    # Word açılışta alanları güncellesin (İçindekiler, listeler)
    if "--no-update-fields" not in sys.argv:   # Word ile otomatik güncellemede soru penceresi çıkmasın
        settings = rep.doc.settings.element
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        anchor = settings.find(qn("w:compat"))      # şema sırası: … updateFields, …, compat
        (anchor.addprevious(uf) if anchor is not None else settings.append(uf))

    # Word 2013+ uyumluluk kipi ("Uyumluluk Modu" uyarısı çıkmasın)
    settings = rep.doc.settings.element
    compat = settings.find(qn("w:compat"))
    if compat is None:
        compat = OxmlElement("w:compat")
        settings.append(compat)
    for cs in compat.findall(qn("w:compatSetting")):
        if cs.get(qn("w:name")) == "compatibilityMode":
            compat.remove(cs)
    cs = OxmlElement("w:compatSetting")
    cs.set(qn("w:name"), "compatibilityMode")
    cs.set(qn("w:uri"), "http://schemas.microsoft.com/office/word")
    cs.set(qn("w:val"), "15")
    compat.append(cs)

    rep.doc.core_properties.title = re.sub(r"[()]", "", CF.COVER["title_tr"])
    rep.doc.core_properties.author = re.sub(r"=", "", CF.COVER["author"])
    rep.doc.core_properties.language = "tr-TR"
    rep.doc.save(OUT_DOCX)
    unused = sorted(set(REFS) - set(rep.cites))
    print(f"{OUT_DOCX.name} yazıldı · {len(rep.cites)} kaynak · "
          f"{sum(1 for k in rep.labels if k.startswith('fig:'))} şekil · "
          f"{sum(1 for k in rep.labels if k.startswith('tab:'))} tablo · "
          f"{sum(1 for k in rep.labels if k.startswith('eq:'))} denklem")
    if unused:
        print("Atıf yapılmayan (listeye alınmayan) kaynaklar:", ", ".join(unused))


def build_abstract_tr():
    """Abstract'ın Türkçe karşılığı: yalnızca kontrol için ayrı dosya (rapora girmez)."""
    from content_abstract_tr import ABSTRACT_TR
    rep = Report()
    rep.front_title("ABSTRACT – TÜRKÇE KARŞILIĞI", in_toc=False)
    rep.p("==Bu dosya yalnızca kontrol içindir. Kılavuz gereği raporda Abstract İngilizce kalır; Türkçe kısa özet "
          "raporun ÖZET sayfasındadır.==", resolve=False)
    for blk in ABSTRACT_TR["blocks"]:
        if blk[0] == "h":
            par = rep.doc.add_paragraph()
            para_fmt(par, before=6, after=6, line=1.5, keep_next=True, align=WD_ALIGN_PARAGRAPH.LEFT)
            rep.add_inline(par, blk[1], bold=True, resolve=False, spacing=False)
        else:
            rep.p(blk[1], resolve=False)
    rep.p(f"**Anahtar Kelimeler:** {ABSTRACT_TR['keywords']}", resolve=False, align=WD_ALIGN_PARAGRAPH.LEFT)
    out = HERE / "Abstract_Turkce_Karsiligi.docx"
    rep.doc.save(out)
    print(f"{out.name} yazıldı")


if __name__ == "__main__":
    build()
    build_abstract_tr()
