"""Build the two V3 Word reports from the same calculated tables."""

import os
import sys
from pathlib import Path

from docx import Document
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import ticker


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build_articles import Footnotes, add_figure, add_table, number, references, setup  # noqa: E402
from analyze import BUILD, DATA, ROOT, json_from  # noqa: E402


def figures(facts, lang):
    en = lang == "en"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#8A9CA4", "text.color": "#172B37",
                         "axes.labelcolor": "#172B37", "xtick.color": "#172B37", "ytick.color": "#172B37"})
    palette = ("#157364", "#344D71", "#A54434")

    def finish(fig, ax, key):
        ax.grid(axis="y", alpha=.24)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: number(x, lang, 0)))
        fig.tight_layout(pad=.8)
        path = BUILD / f"{key}_{lang}.png"
        fig.savefig(path, dpi=190, facecolor="white")
        plt.close(fig)
        return path

    baseline = facts["baseline"]
    fig, ax = plt.subplots(figsize=(7.0, 2.75))
    for key, names, color in zip(("exports", "imports"), (("Ekspor FOB", "Exports FOB"), ("Impor CIF", "Imports CIF")), palette):
        ax.plot([r["year"] for r in baseline["annual"]], [r[key] / 1000 for r in baseline["annual"]],
                label=names[en], marker="o", linewidth=2.3, color=color)
    ax.set_ylim(110, 310)
    ax.set_ylabel("US$ billion" if en else "US$ miliar")
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.13), frameon=False, ncols=2)
    files = {"annual": finish(fig, ax, "annual")}

    fig, ax = plt.subplots(figsize=(7.0, 2.8))
    total = [r for r in facts["tiva"] if r["industry"] == "_T" and r["edition"] == 2026]
    old = next(r for r in facts["tiva"] if r["industry"] == "_T" and r["edition"] == 2025)
    x = [r["year"] for r in total]
    ax.plot(x, [r["fva_share_exports_pct"] for r in total], "o-", color=palette[0],
            label="2026 edition" if en else "Edisi 2026", linewidth=2.4)
    ax.scatter([2022], [old["fva_share_exports_pct"]], marker="D", color=palette[2],
               label="2025 edition, 2022" if en else "Edisi 2025, tahun 2022", zorder=3)
    ax.set_xticks(x)
    ax.set_ylim(9.3, 13.5)
    ax.set_ylabel("% of gross exports" if en else "% dari ekspor bruto")
    ax.legend(loc="upper right", frameon=False)
    files["tiva"] = finish(fig, ax, "tiva")

    fig, ax = plt.subplots(figsize=(7.0, 2.9))
    chosen = {("36", "090111"), ("36", "180400"), ("528", "180400"), ("682", "090111"), ("710", "090111")}
    rows = [r for r in facts["market_decisions"] if (r["market"], r["hs6"]) in chosen]
    rows.sort(key=lambda r: r["market_weight_cagr_2022_25_pct"])
    labels = [r["country_" + lang] + "\n" + r["hs6"] for r in rows]
    pos = list(range(len(rows)))
    for offset, key, label, color in (
        (-.18, "market_cagr_2022_25_pct", "Current USD" if en else "US$ nominal", palette[0]),
        (.18, "market_weight_cagr_2022_25_pct", "Net weight" if en else "Bobot neto", palette[1]),
    ):
        ax.bar([p + offset for p in pos], [r[key] for r in rows], width=.35, label=label, color=color)
    ax.axhline(0, color="#8A9CA4", linewidth=.9)
    ax.set_xticks(pos, labels, fontsize=8)
    ax.set_ylabel("% per year" if en else "% per tahun")
    ax.legend(loc="upper right", frameon=False)
    files["weight"] = finish(fig, ax, "weight")
    return files


def build(lang, facts, sources, out):
    en = lang == "en"
    doc = Document()
    setup(doc, lang)
    notes = Footnotes(doc, sources, compact=True)
    title = ("Indonesia’s International Trade and Export Strategy" if en else
             "Perdagangan Internasional Indonesia dan Strategi Ekspor")
    doc.core_properties.title = title
    doc.core_properties.subject = "V3 | 2020–2026"
    doc.add_paragraph(title, "Title")
    doc.add_paragraph("2020–2026 • V3 • Data cutoff 10 December 2026 WIB (UTC+7)" if en else
                      "2020–2026 • V3 • Batas data 10 Desember 2026 WIB", "Period line")
    n = lambda value, digits=2: number(value, lang, digits)
    b = facts["baseline"]
    source_text = (HERE / f"article_{lang}.md").read_text(encoding="utf-8")
    plotted = figures(facts, lang)
    cases = facts["market_decisions"]
    translations = {"USA": "Amerika Serikat", "United States": "Amerika Serikat", "China": "Tiongkok",
                    "Netherlands": "Belanda", "Japan": "Jepang", "Canada": "Kanada", "Finland": "Finlandia",
                    "Italy": "Italia", "Spain": "Spanyol", "Colombia": "Kolombia", "Ethiopia": "Etiopia",
                    "New Caledonia": "Kaledonia Baru", "Saudi Arabia": "Arab Saudi", "Ukraine": "Ukraina",
                    "Singapore": "Singapura", "Rep. of Korea": "Korea Selatan", "Russian Federation": "Federasi Rusia",
                    "Other Asia, nes": "Asia lain, t.l.d.", "Côte d'Ivoire": "Pantai Gading"}
    en_countries = {"USA": "United States", "Rep. of Korea": "South Korea", "Other Asia, nes": "Other Asia, nes"}
    country = lambda name: (en_countries if en else translations).get(name, name)
    table_no, figure_no = 0, 0

    def table(title_pair, keys, labels, rows, widths, left=(0,)):
        nonlocal table_no
        table_no += 1
        title_ = f"{'Table' if en else 'Tabel'} {table_no}. {title_pair[en]}"
        add_table(doc, notes, title_, keys, labels[en], rows, widths, left)

    def annual():
        table(("Perdagangan barang BPS menurut tahun dan periode padanan, US$ miliar",
               "BPS merchandise trade by full year and matched period, US$ billion"),
              ["BPS_M6", "BPS_OCT"],
              [("Periode", "Ekspor FOB", "Impor CIF", "Saldo", "Migas", "Nonmigas"),
               ("Period", "Exports FOB", "Imports CIF", "Balance", "Oil and gas", "Other goods")],
              [[r.get("year") if "months" not in r else f"Jan–{'Oct' if en else 'Okt'} {r['year']}",
                *(n(r[k] / 1000) for k in ("exports", "imports", "balance", "balance_oil", "balance_non_oil"))]
               for r in [*b["annual"], *b["ytd"]]], [1.39, 1.08, 1.08, 1.0, .95, 1.0])

    def gdp():
        rows = [(str(r["year"]), r["gdp_growth_pct"], r["export_growth_pp"], r["import_growth_pp_signed"],
                 r["net_export_growth_pp"]) for r in b["gdp"]]
        for r, g in zip(b["official_contributions"][1:], (5.04, 5.47)):
            rows.append((r["period"], g, r["exports_pp"], r["imports_pp_signed"], r["net_exports_pp"]))
        table(("Pertumbuhan PDB riil dan kontribusi ekspor neto, 2020–2026",
               "Real GDP growth and net export contributions, 2020–2026"),
              ["GDP_2020", "GDP_HIST", "GDP", "GDP_BRS", "GDP_Q3_2025", "GDP_Q3"],
              [("Periode", "PDB (%)", "Ekspor (pp)", "Impor (pp)", "Ekspor neto (pp)"),
               ("Period", "GDP (%)", "Exports (pp)", "Imports (pp)", "Net exports (pp)")],
              [[period, *(n(v) for v in nums)] for period, *nums in rows], [1.20, 1.13, 1.20, 1.20, 1.77])

    def bop():
        keys = ("goods_balance_usd_m", "services_balance_usd_m", "primary_income_usd_m",
                "secondary_income_usd_m", "current_account_usd_m")
        table(("Neraca pembayaran menurut komponen, US$ miliar",
               "Balance of payments by component, US$ billion"), ["BI_SEKI_BOP", "BI_BOP"],
              [("Periode", "Barang", "Jasa", "Pendapatan primer", "Pendapatan sekunder", "Transaksi berjalan"),
               ("Period", "Goods", "Services", "Primary income", "Secondary income", "Current account")],
              [[r["period"], *(n(r[k] / 1000) for k in keys)] for r in b["bop"]],
              [1.03, .90, .90, 1.17, 1.21, 1.29])

    def tiva():
        rows = [r for r in facts["tiva"] if r["year"] == 2024]
        rows.sort(key=lambda r: (r["industry"] != "_T", r["industry"]))
        table(("Kandungan ekspor dan ketergantungan sektor Indonesia, 2024",
               "Export content and exposure across Indonesian industries, 2024"), ["TIVA26", "TIVA_NOTE"],
              [("Industri (ISIC Rev. 4)", "DVA dalam ekspor (%)", "FVA dalam ekspor (%)", "DVA dari permintaan luar (%)"),
               ("Industry (ISIC Rev. 4)", "DVA in exports (%)", "FVA in exports (%)", "DVA from foreign demand (%)")],
              [[r["industry_" + lang] + (" " + r["industry"] if r["industry"] != "_T" else ""),
                *(n(r[k], 1) for k in ("dva_share_exports_pct", "fva_share_exports_pct",
                                       "foreign_demand_share_domestic_va_pct"))] for r in rows],
              [2.67, 1.16, 1.16, 1.51])

    def market(kind):
        label = next(r["decision_" + lang] for r in cases if r["decision"] == kind)
        table((label + ", indikator 2025 dalam juta US$ kecuali pertumbuhan",
               label + ", 2025 indicators in US$ million except growth"), ["CT_V3"],
              [("Tujuan dan HS", "Dunia", "CAGR (%)", "Dari RI", "Pangsa (%)", "FOB RI", "Basis"),
               ("Market and HS", "World", "CAGR (%)", "From ID", "Share (%)", "ID FOB", "Basis")],
              [[r["country_" + lang] + " " + r["hs6"],
                n(r["market_imports_2025_usd"] / 1e6, 1), n(r["market_cagr_2022_25_pct"], 1),
                n(r["indonesia_in_market_2025_usd"] / 1e6, 2), n(r["indonesia_share_market_pct"]),
                n(r["indonesia_reported_export_2025_fob_usd"] / 1e6, 2)
                if r["indonesia_reported_export_2025_fob_usd"] is not None else "—", r["import_valuation"]]
               for r in cases if r["decision"] == kind], [1.49, .85, .86, .86, .82, .93, .69])

    def market_notes(kind):
        for r in (r for r in cases if r["decision"] == kind):
            heading = f"{r['country_' + lang]} · {r['product_' + lang]} ({r['hs6']})"
            doc.add_heading(heading, 3)
            comp = ", ".join(f"{country(r['supplier_' + str(i)])} ({n(r['supplier_' + str(i) + '_usd'] / 1e6, 1)})"
                             for i in (1, 2))
            delta = r["reporter_minus_mirror_usd"]
            intro = ("The leading alternative origins, in US$ million, were " if en else
                     "Dua pemasok lain terbesar, juta US$, adalah ") + comp + ". "
            if delta is None:
                intro += ("The retrieved Indonesian FOB return is missing. " if en else
                          "Catatan FOB Indonesia tidak tersedia pada hasil penarikan. ")
            else:
                sign = "+" if delta >= 0 else "−"
                gap = sign + n(abs(delta) / 1e6, 2)
                intro += (f"The reporter’s imports minus Indonesian FOB amount to {gap} million US dollars. " if en else
                          f"Selisih impor pelapor dikurangi FOB Indonesia sebesar {gap} juta dolar AS. ")
            industry = r["sector_proxy"]
            intro += (f"The domestic value-added proxy is {n(r['domestic_proxy_score'], 1)}% ({industry})." if en else
                      f"Proksi nilai tambah domestik adalah {n(r['domestic_proxy_score'], 1)}% ({industry}).")
            summary = doc.add_paragraph(intro)
            summary.paragraph_format.keep_with_next = True
            notes.add(doc.add_paragraph(r["access_" + lang] + " " + r["action_" + lang]),
                      ["CT_V3", "TIVA26", *r["sources"]])

    def sensitivity():
        table(("Peringkat per keputusan menurut tiga bobot (1 = teratas)",
               "Rank within each decision under three weight sets (1 = highest)"), ["CT_V3", "TIVA26"],
              [("Tujuan dan HS", "Keputusan", "Skor dasar", "Dasar", "Domestik", "Risiko"),
               ("Market and HS", "Decision", "Base score", "Base", "Domestic", "Risk")],
              [[r["country_" + lang] + " " + r["hs6"], r["decision_" + lang], n(r["score_base"], 1),
                *[r["rank_" + x] or "—" for x in ("base", "domestic", "risk")]] for r in cases],
              [1.45, 1.77, .89, .64, .94, .81], (0, 1))

    def inputs():
        table(("Konsentrasi impor strategis Indonesia, 2025",
               "Indonesia’s strategic import concentration, 2025"), ["CT_V3"],
              [("Input HS6", "Dunia (US$ miliar)", "Tiga pemasok terbesar dan pangsa (%)", "Top 3 (%)", "HHI"),
               ("HS6 input", "World (US$ bn)", "Three largest origins and their shares (%)", "Top 3 (%)", "HHI")],
              [[r["input_" + lang] + " " + r["hs6"], n(r["world_usd"] / 1e9),
                ", ".join(f"{country(r['supplier_' + str(i)])} {n(r['share_' + str(i) + '_pct'], 1)}" for i in (1, 2, 3)),
                n(r["top3_share_pct"], 1), n(r["hhi_allocated"], 0)] for r in facts["import_concentration"]],
              [1.51, .91, 2.31, .88, .89], (0, 2))

    def basket():
        primary = {r["hs6"]: r for r in facts["market_screen"] if r["market"] == "36"}
        table(("Basis pasokan ekspor Indonesia dan tahap penilaian",
               "Indonesia’s export supply base and depth of screening"), ["CT_V3"],
              [("Komoditas", "HS6", "Ekspor RI (juta US$ FOB)", "Pasangan ditelaah"),
               ("Product", "HS6", "ID exports (US$ mn FOB)", "Detailed cases")],
              [[r["product_" + lang], code, n(r["indonesia_world_export_2025_fob_usd"] / 1e6, 1),
                sum(c["hs6"] == code for c in cases)] for code, r in primary.items()],
              [3.05, .78, 1.50, 1.17])

    captions = {
        "annual": (("Perdagangan barang, 2020–2025", "Merchandise trade, 2020–2025"), ["BPS_M6"]),
        "tiva": (("Kandungan asing ekspor dan revisi untuk 2022", "Foreign content of exports and the revision for 2022"),
                 ["TIVA25", "TIVA26"]),
        "weight": (("Nilai nominal dan bobot neto pada pasar terpilih, 2022–2025",
                    "Nominal value and net weight in selected markets, 2022–2025"), ["CT_V3"]),
    }
    tables = {"annual": annual, "gdp": gdp, "bop": bop, "tiva": tiva, "basket": basket,
              "sensitivity": sensitivity, "inputs": inputs}
    for block in source_text.strip().split("\n\n"):
        item = block.strip()
        if item.startswith("@fig "):
            key = item.split()[1]
            caption, ids = captions[key]
            figure_no += 1
            add_figure(doc, notes, plotted[key], f"{'Figure' if en else 'Gambar'} {figure_no}. {caption[en]}", ids)
        elif item.startswith("@table "):
            tables[item.split()[1]]()
        elif item.startswith("@market "):
            kind = item.split()[1]
            market(kind)
            market_notes(kind)
        elif item.startswith("### "):
            doc.add_heading(item[4:], 2)
        elif item.startswith("## "):
            doc.add_heading(item[3:], 1)
        else:
            content, marker = item.rsplit(" [[", 1)
            notes.add(doc.add_paragraph(content), marker.removesuffix("]]").split(","))
    doc.add_paragraph("Online sources checked through 10 December 2026 WIB." if en else
                      "Sumber daring diperiksa sampai 10 Desember 2026 WIB.", "Period line")
    references(doc, notes, sources, lang)
    stem = "Indonesia_International_Trade_EN" if en else "Perdagangan_Internasional_Indonesia_ID"
    doc.save(out / (stem + "_V3.docx"))
    print(lang, table_no, "tables,", figure_no, "figures,", len(notes.used), "source locators")


def main():
    out = Path(os.environ.get("TRADE_OUTPUT_DIR", ROOT / "deliverables"))
    out.mkdir(parents=True, exist_ok=True)
    facts = json_from(BUILD / "facts.json")
    sources = {**json_from(ROOT / "data" / "sources.json"), **json_from(DATA / "sources.json")}
    for lang in ("id", "en"):
        build(lang, facts, sources, out)


if __name__ == "__main__":
    main()
