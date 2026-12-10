"""Create two editable Word articles with native citations and appendix tables."""
import json
import os
import re
from textwrap import shorten
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import CONTENT_TYPE as CT, RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import XmlPart
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from prepare_data import BUILD, DATA, ROOT

FILES = {"id": "Perdagangan_Internasional_Indonesia_ID.docx", "en": "Indonesia_International_Trade_EN.docx"}
OUTPUT_DIR = Path(os.environ.get("TRADE_OUTPUT_DIR", ROOT / "deliverables"))
FONT = "Times New Roman"
BIG_CHAPTERS = {
    "27": ["Bahan bakar mineral", "Mineral fuels"],
    "15": ["Lemak dan minyak hewani atau nabati", "Animal or vegetable fats and oils"],
    "72": ["Besi dan baja", "Iron and steel"],
    "85": ["Mesin dan perlengkapan listrik", "Electrical machinery and equipment"],
    "87": ["Kendaraan dan suku cadang", "Vehicles and parts"],
    "71": ["Logam dan batu mulia, perhiasan", "Precious metals and stones, jewellery"],
    "75": ["Nikel dan barang daripadanya", "Nickel and articles thereof"],
    "38": ["Aneka produk kimia", "Miscellaneous chemical products"],
    "84": ["Mesin dan peralatan mekanik", "Mechanical machinery and appliances"],
    "64": ["Alas kaki", "Footwear"],
    "39": ["Plastik dan barang daripadanya", "Plastics and articles thereof"],
    "29": ["Bahan kimia organik", "Organic chemicals"],
    "90": ["Instrumen optik dan pengukuran", "Optical and measuring instruments"],
}
COUNTRY = {
    "China": ["Tiongkok", "China"], "United States": ["Amerika Serikat", "United States"],
    "Japan": ["Jepang", "Japan"], "Singapore": ["Singapura", "Singapore"],
    "Philippines": ["Filipina", "Philippines"], "Korea, Republic Of": ["Korea Selatan", "South Korea"],
    "Viet Nam": ["Vietnam", "Viet Nam"], "Netherlands": ["Belanda", "Netherlands"],
}
PROVINCE = {
    "Jawa Barat": "West Java", "Jawa Timur": "East Java", "Kepulauan Riau": "Riau Islands",
    "Sulawesi Tengah": "Central Sulawesi", "Kalimantan Timur": "East Kalimantan",
    "Maluku Utara": "North Maluku", "Jawa Tengah": "Central Java", "Kalimantan Selatan": "South Kalimantan",
    "Sumatera Utara": "North Sumatra",
}


def number(value, lang, digits=2):
    if value is None or value == "":
        return "—"
    s = f"{float(value):,.{digits}f}"
    if lang == "id":
        s = s.translate(str.maketrans(",.", ".,"))
    return s.replace("-", "−")


def make_node(name, **values):
    node = OxmlElement("w:" + name)
    for key, value in values.items():
        node.set(qn("w:" + key), str(value))
    return node


def hyperlink(paragraph_or_xml, part, label, url):
    rid = part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = make_node("hyperlink")
    link.set(qn("r:id"), rid)
    run = make_node("r")
    props = make_node("rPr")
    props.append(make_node("color", val="225E84"))
    props.append(make_node("u", val="single"))
    run.append(props)
    t = make_node("t")
    t.text = label
    run.append(t)
    link.append(run)
    paragraph_or_xml.append(link)


def xml_text(parent, label):
    run = make_node("r")
    value = make_node("t")
    value.set(qn("xml:space"), "preserve")
    value.text = label
    run.append(value)
    parent.append(run)


class Footnotes:
    def __init__(self, doc, sources, compact=False):
        self.sources = sources
        self.compact = compact
        self.used = set()
        self.count = 0
        self.xml = make_node("footnotes")
        self.part = XmlPart(PackURI("/word/footnotes.xml"), CT.WML_FOOTNOTES, self.xml, doc.part.package)
        doc.part.relate_to(self.part, RT.FOOTNOTES)
        for index, kind in [(-1, "separator"), (0, "continuationSeparator")]:
            note = make_node("footnote", id=index, type=kind)
            p = make_node("p")
            r = make_node("r")
            r.append(make_node(kind))
            p.append(r)
            note.append(p)
            self.xml.append(note)

    def add(self, para, keys):
        if not keys:
            return
        self.count += 1
        r = para.add_run()
        r.font.superscript = True
        r._element.append(make_node("footnoteReference", id=self.count))
        note = make_node("footnote", id=self.count)
        p = make_node("p")
        ppr = make_node("pPr")
        ppr.append(make_node("pStyle", val="FootnoteText"))
        p.append(ppr)
        r = make_node("r")
        rpr = make_node("rPr")
        rpr.append(make_node("vertAlign", val="superscript"))
        r.append(rpr)
        r.append(make_node("footnoteRef"))
        p.append(r)
        for index, key in enumerate(dict.fromkeys(keys)):
            author, release, title, locator, url = self.sources[key]
            if self.compact:
                xml_text(p, " " if index == 0 else " · ")
                label = shorten(title, width=49, placeholder="…")
                hyperlink(p, self.part, (label if label != "…" else title) + f" ({release[:4]})", url)
                self.used.add(key)
                continue
            if key in self.used:
                author = ("BPS" if author == "Badan Pusat Statistik" else author)
                title = {
                    "BPS_OCT": "Ekspor dan Impor Oktober 2026", "BPS_DEC": "Ekspor dan Impor Desember 2025",
                    "GDP": "PDB Indonesia Menurut Pengeluaran", "GDP_Q3": "PDB Triwulan III-2026",
                    "GDP_BRS": "PDB 2025", "BI_BOP": "NPI Triwulan III-2026",
                    "BI_SERV": "NPI Triwulan III-2026", "LABOR": "Sakernas Agustus 2026",
                    "BPS_PRICES": "Indeks Harga Ekspor dan Impor", "BPS_ESTATE": "Statistik Perkebunan 2025",
                    "BPS_MANUF": "Statistik Industri Manufaktur 2024",
                }.get(key, title)
                if key.startswith("BPS_M"):
                    title = "Statistik Impor 2025"
                elif key.startswith("BPS_X"):
                    title = "Statistik Ekspor 2025"
            xml_text(p, (" " if index == 0 else " / ") + f"{author}, ")
            hyperlink(p, self.part, title, url)
            xml_text(p, f", {release[:4]}, {locator}.")
            self.used.add(key)
        note.append(p)
        self.xml.append(note)


def setup(doc, lang):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.left_margin = section.right_margin = Inches(1)
    section.top_margin = section.bottom_margin = Inches(1)
    section.footer_distance = Inches(0.45)
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(26, 31, 35)
    fmt = normal.paragraph_format
    fmt.line_spacing = 1.10
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(6)
    fmt.widow_control = True
    normal._element.get_or_add_rPr().append(make_node("lang", val="id-ID" if lang == "id" else "en-GB"))
    title = doc.styles["Title"]
    title.font.name = FONT
    title.font.size = Pt(19)
    title.font.bold = True
    title.font.color.rgb = RGBColor(20, 28, 36)
    title.paragraph_format.keep_with_next = True
    for border in title.element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    for n, size in [(1, 15), (2, 13), (3, 12)]:
        style = doc.styles[f"Heading {n}"]
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(20, 28, 36)
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True
    for name, size in [("Evidence caption", 10), ("Evidence cell", 9.5), ("Footnote Text", 8.5),
                       ("Reference entry", 10.5), ("Period line", 11)]:
        style = doc.styles[name] if name in doc.styles else doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = normal
        style.font.name = FONT
        style.font.size = Pt(size)
        style.paragraph_format.line_spacing = 1.04
        style.paragraph_format.space_after = Pt(4)
    doc.styles["Evidence caption"].font.bold = True
    doc.styles["Evidence caption"].paragraph_format.keep_with_next = True
    doc.styles["Evidence cell"].paragraph_format.space_after = Pt(0)
    doc.styles["Period line"].font.italic = True
    doc.styles["Period line"].paragraph_format.keep_with_next = True
    for name in ["Title", "Normal", "Heading 1", "Heading 2", "Heading 3"]:
        rpr = doc.styles[name]._element.get_or_add_rPr()
        for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts = rpr.rFonts
            if fonts is not None:
                fonts.attrib.pop(qn("w:" + attr), None)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = make_node("fldSimple", instr="PAGE")
    footer._p.append(field)
    doc.core_properties.subject = "International trade and the Indonesian economy, 2020–2026"
    doc.core_properties.author = ""


def add_table(doc, notes, title, ids, headers, cells, widths, left_columns=(0,)):
    caption = doc.add_paragraph(title, "Evidence caption")
    notes.add(caption, ids)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.style = "Table Grid"
    for c, width in zip(table.columns, widths):
        c.width = Inches(width)
    table.rows[0]._tr.get_or_add_trPr().append(make_node("tblHeader"))
    for row_i, values in enumerate([headers, *cells]):
        row = table.rows[0] if row_i == 0 else table.add_row()
        row._tr.get_or_add_trPr().append(make_node("cantSplit"))
        for col_i, (cell, value, width) in enumerate(zip(row.cells, values, widths)):
            cell.width = Inches(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.style = doc.styles["Evidence cell"]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_i in left_columns else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.keep_with_next = row_i == 0 or (len(cells) <= 10 and row_i < len(cells))
            value = str(value)
            r = p.add_run(value)
            if row_i == 0:
                r.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
                cell._tc.get_or_add_tcPr().append(make_node("shd", fill="344B5F"))
            elif row_i % 2:
                cell._tc.get_or_add_tcPr().append(make_node("shd", fill="F2F6F7"))
    return table


def add_figure(doc, notes, path, caption, ids):
    p = doc.add_paragraph(caption, "Evidence caption")
    notes.add(p, ids)
    image = doc.add_paragraph()
    image.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image.add_run().add_picture(str(path), width=Inches(6.36))


def labels(lang):
    return (
        ("Tahun", "Periode", "Ekspor", "Impor", "Total", "Migas", "Nonmigas", "US$ miliar"),
        ("Year", "Period", "Exports", "Imports", "Total", "Oil and gas", "Non-oil and gas", "US$ billion"),
    )[lang == "en"]


def row_bn(row, fields, lang):
    return [number(row[k] / 1000, lang) for k in fields]


def inline_table(name, doc, notes, facts, lang):
    _, period, exports, imports, total, oil, non_oil, unit = labels(lang)
    if name == "ytd":
        heading = ("Tabel 1. Perdagangan barang Januari–Oktober, " if lang == "id" else
                   "Table 1. January–October merchandise trade, ") + unit
        fields = ["exports", "imports", "balance", "balance_oil", "balance_non_oil"]
        rows = [[r["year"], *row_bn(r, fields, lang)] for r in facts["ytd"]]
        add_table(doc, notes, heading, ["BPS_OCT"], [period, exports, imports, total, oil, non_oil],
                  rows, [0.85, 1.08, 1.08, 1.08, 1.13, 1.28])
    elif name == "external":
        heading = ("Tabel 2. Komponen transaksi berjalan, " if lang == "id" else
                   "Table 2. Current account components, ") + unit
        headers = ([period, "Barang", "Jasa", "Primer", "Sekunder", "Saldo"] if lang == "id" else
                   [period, "Goods", "Services", "Primary", "Secondary", "Balance"])
        fields = ["goods_balance_usd_m", "services_balance_usd_m", "primary_income_usd_m",
                  "secondary_income_usd_m", "current_account_usd_m"]
        rows = [[r["period"], *row_bn(r, fields, lang)] for r in facts["bop"]]
        add_table(doc, notes, heading, ["BI_SEKI_BOP", "BI_BOP"], headers, rows, [1.03, 1.09, 1.09, 1.09, 1.09, 1.11])
    elif name == "regions":
        top = [r for r in facts["comparisons"] if r["scope"] == "province"][:8]
        heading = ("Tabel 3. Provinsi asal barang ekspor utama, " if lang == "id" else
                   "Table 3. Leading export provinces of origin, ") + unit
        headers = (["Provinsi", "2024", "2025", "Pangsa 2025 (%)"] if lang == "id" else
                   ["Province", "2024", "2025", "2025 share (%)"])
        rows = [[r["label"] if lang == "id" else PROVINCE.get(r["label"], r["label"]),
                 number(r["value_2024_usd"] / 1e9, lang), number(r["value_usd"] / 1e9, lang),
                 number(r["share_of_flow_pct"], lang)] for r in top]
        add_table(doc, notes, heading, ["BPS_X33"], headers, rows, [2.90, 1.02, 1.02, 1.56])


def appendices(doc, notes, facts, lang):
    year, period, exports, imports, total, oil, non_oil, unit = labels(lang)
    idn = lang == "id"
    doc.add_heading("Lampiran data" if idn else "Data appendices", 1)
    add_table(doc, notes, ("A. Seri perdagangan tahunan, " if idn else "A. Annual merchandise series, ") + unit,
              ["BPS_M6"], [year, exports, imports, total, oil, non_oil],
              [[r["year"], *row_bn(r, ["exports", "imports", "balance", "balance_oil", "balance_non_oil"], lang)]
               for r in facts["annual"]], [0.85, 1.08, 1.08, 1.08, 1.13, 1.28])
    add_table(doc, notes, ("B. Seri bulanan, " if idn else "B. Monthly merchandise series, ") + unit,
              ["BPS_DEC", "BPS_OCT"], [period, exports, imports, total, oil, non_oil],
              [[r["period"], *row_bn(r, ["exports", "imports", "balance", "balance_oil", "balance_non_oil"], lang)]
               for r in facts["monthly"]], [1.02, 1.06, 1.06, 1.06, 1.10, 1.20])
    grouping = [
        ("hs2", "X", "C. Produk ekspor terbesar", "C. Largest export chapters", "BPS_X35"),
        ("hs2", "M", "D. Produk impor terbesar", "D. Largest import chapters", "BPS_MA3"),
        ("partner", "X", "E. Tujuan ekspor terbesar", "E. Largest export destinations", "BPS_X31"),
        ("partner", "M", "F. Asal impor terbesar", "F. Largest import origins", "BPS_MA2"),
    ]
    for scope, flow, id_title, en_title, key in grouping:
        rows = []
        for r in [item for item in facts["comparisons"] if (item["scope"], item["flow"]) == (scope, flow)][:10]:
            if scope == "hs2":
                label = r["code"] + "  " + BIG_CHAPTERS.get(r["code"], [r["label"], r["label"]])[not idn]
            else:
                label = COUNTRY.get(r["label"], [r["label"], r["label"]])[not idn]
            rows.append([r["rank"], label, number(r["value_2024_usd"] / 1e9, lang),
                         number(r["share_2024_pct"], lang, 1), r["rank_2024"],
                         number(r["value_usd"] / 1e9, lang), number(r["share_of_flow_pct"], lang, 1)])
        hdr = (["# 25", "Produk atau mitra", "Nilai 24", "% 24", "# 24", "Nilai 25", "% 25"] if idn else
               ["# 25", "Product or partner", "Value 24", "% 24", "# 24", "Value 25", "% 25"])
        add_table(doc, notes, (id_title if idn else en_title) + f", {unit}", [key], hdr, rows,
                  [0.40, 2.44, 0.86, 0.62, 0.47, 0.86, 0.85], left_columns=(1,))
    heading = ("G. Keterbukaan, pertumbuhan, dan sumbangan ekspor neto" if idn else
               "G. Openness, growth, and the net export contribution")
    hdr = ([year, "Ekspor/PDB (%)", "Impor/PDB (%)", "Keterbukaan (%)", "PDB riil (%)", "Neto (poin)"] if idn else
           [year, "Exports/GDP (%)", "Imports/GDP (%)", "Openness (%)", "Real GDP (%)", "Net trade (pp)"])
    fields = ("exports_gdp_pct", "imports_gdp_pct", "openness_pct", "gdp_growth_pct", "net_export_growth_pp")
    add_table(doc, notes, heading, ["GDP_HIST", "GDP", "GDP_2020"], hdr,
              [[r["year"], *[number(r[k], lang) for k in fields]] for r in facts["gdp"]],
              [0.70, 1.16, 1.16, 1.16, 1.16, 1.16])
    heading = ("H. Neraca jasa terpilih, " if idn else "H. Selected services balances, ") + unit
    hdr = ([period, "Perjalanan", "Transportasi", "TIK", "Jasa bisnis lain"] if idn else
           [period, "Travel", "Transport", "ICT", "Other business"])
    fields = ["travel_balance_usd_m", "transport_balance_usd_m", "ict_balance_usd_m", "business_services_balance_usd_m"]
    add_table(doc, notes, heading, ["BI_SEKI_SERV", "BI_SERV"], hdr,
              [[r["period"], *row_bn(r, fields, lang)] for r in facts["services"]],
              [1.0, 1.36, 1.37, 1.2, 1.57])
    heading = ("I. Uji silang nilai BPS dan UN Comtrade pada 2025, " if idn else
               "I. BPS and UN Comtrade value cross-check for 2025, ") + unit
    keys = {
        ("world", "X", ""): ("Ekspor total (FOB)", "Total exports (FOB)"),
        ("world", "M", ""): ("Impor total (CIF)", "Total imports (CIF)"),
        ("hs2", "X", "71"): ("Ekspor logam dan batu mulia, HS 71", "Precious metals and stones exports, HS 71"),
        ("partner", "X", "TH"): ("Ekspor ke Thailand", "Exports to Thailand"),
        ("hs2", "X", "64"): ("Ekspor alas kaki, HS 64", "Footwear exports, HS 64"),
        ("hs4", "X", "1511"): ("Ekspor minyak sawit, HS 1511", "Palm oil exports, HS 1511"),
    }
    crosscheck = {(r["scope"], r["flow"], r["bps_code"]): r for r in facts["crosscheck"]}
    rows = []
    for key, name in keys.items():
        values = crosscheck[key]
        rows.append([name[not idn], *[number(float(values[field]) / 1e9, lang, 3) for field in
                    ("bps_value_usd", "comtrade_value_usd", "comtrade_minus_bps_usd")]])
    hdr = (["Arus", "BPS", "UN Comtrade", "Comtrade − BPS"] if idn else
           ["Flow", "BPS", "UN Comtrade", "Comtrade − BPS"])
    add_table(doc, notes, heading, ["CT_HS", "CT_PARTNER", "CT_PALM", "BPS_M6", "BPS_X35", "BPS_X31", "BPS_X36"],
              hdr, rows, [3.01, 1.0, 1.13, 1.36])


def references(doc, notes, sources, lang):
    doc.add_heading("Daftar pustaka" if lang == "id" else "References", 1)
    published = set()
    for key in sorted(notes.used, key=lambda key: (sources[key][0], sources[key][2], sources[key][1])):
        author, release, title, locator, url = sources[key]
        identity = (author, title, url.split("#", 1)[0])
        if identity in published:
            continue
        published.add(identity)
        locations = [entry[3] for other, entry in sources.items()
                     if other in notes.used and (entry[0], entry[2], entry[4].split("#", 1)[0]) == identity]
        p = doc.add_paragraph(style="Reference entry")
        p.add_run(f"{author}. {release}. ").bold = True
        hyperlink(p._p, doc.part, title, url)
        p.add_run(". " + " / ".join(dict.fromkeys(locations)) + ".")


def build(facts, sources, lang):
    doc = Document()
    setup(doc, lang)
    notes = Footnotes(doc, sources)
    title = ("Perdagangan Internasional Indonesia dan Dampaknya terhadap Perekonomian Nasional" if lang == "id"
             else "Indonesia’s International Trade and Its Impact on the National Economy")
    doc.core_properties.title = title
    doc.add_paragraph(title, "Title")
    period = ("2020–2026. Edisi revisi, batas data 8 Desember 2026." if lang == "id" else
              "2020–2026. Revised edition, data cutoff 8 December 2026.")
    doc.add_paragraph(period, "Period line")
    article = (Path(__file__).parent / "content" / f"article_{lang}.md").read_text(encoding="utf-8")
    figure_names = {
        "annual": (["Gambar 1. Perdagangan barang tahunan 2020–2025", "Figure 1. Annual merchandise trade, 2020–2025"], ["BPS_M6"]),
        "monthly": (["Gambar 2. Perdagangan barang Januari 2025–Oktober 2026", "Figure 2. Merchandise trade, January 2025–October 2026"], ["BPS_DEC", "BPS_OCT"]),
        "uses": (["Gambar 3. Penggunaan barang impor, persen nilai CIF", "Figure 3. Import use as a percentage of CIF value"], ["BPS_M3", "BPS_OCT"]),
        "gdp": (["Gambar 4. Perdagangan barang dan jasa relatif terhadap PDB", "Figure 4. Trade in goods and services relative to GDP"], ["GDP_HIST", "GDP"]),
    }
    body_words = 0
    for block in article.strip().split("\n\n"):
        item = block.strip()
        if item.startswith("@fig "):
            name = item.split()[1]
            captions, keys = figure_names[name]
            add_figure(doc, notes, BUILD / "charts" / f"{name}_{lang}.png", captions[lang == "en"], keys)
        elif item.startswith("@table "):
            inline_table(item.split()[1], doc, notes, facts, lang)
        elif item.startswith("### "):
            doc.add_heading(item[4:], 2)
        elif item.startswith("## "):
            doc.add_heading(item[3:], 1)
        else:
            content, marker = item.rsplit(" [[", 1)
            keys = marker.removesuffix("]]").split(",")
            p = doc.add_paragraph(content)
            body_words += len(re.findall(r"\b\w+(?:[-’]\w+)*", content))
            notes.add(p, keys)
    if not 4000 <= body_words <= 6000:
        raise ValueError(f"{lang}: body word count {body_words} is outside 4,000–6,000")
    appendices(doc, notes, facts, lang)
    references(doc, notes, sources, lang)
    out = OUTPUT_DIR / FILES[lang]
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    print(f"{out.name}: {body_words} body words, {notes.count} footnotes")


def main():
    facts = json.loads((BUILD / "facts.json").read_text(encoding="utf-8"))
    sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
    for lang in FILES:
        build(facts, sources, lang)


if __name__ == "__main__":
    main()
