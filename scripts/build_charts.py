"""Reproduce the four article charts in both languages from the same facts."""
import json
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator

from prepare_data import BUILD

TEAL = "#137363"
NAVY = "#253E5A"
RUST = "#AD4D35"
GOLD = "#B4772E"
GRAY = "#526171"


def format_num(number, lang, digits=1):
    result = f"{number:,.{digits}f}"
    if lang == "id":
        result = result.translate(str.maketrans(",.", ".,"))
    return result.replace("-", "−")


def axes():
    return plt.subplots(figsize=(8.1, 3.25), layout="constrained")


def decorate(ax, lang, unit, zero=False):
    ax.set_ylabel(unit, loc="top", color=GRAY)
    ax.grid(axis="y", alpha=0.36, color="#B5C3CA")
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#B5C3CA")
    ax.tick_params(length=0, pad=6, colors=GRAY)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: format_num(v, lang, 0)))
    ax.yaxis.set_major_locator(MaxNLocator(6))
    if zero:
        ax.axhline(0, color="#90A4AE", linewidth=0.8)


def finish(fig, name, lang):
    path = BUILD / "charts" / f"{name}_{lang}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=210, facecolor="white")
    plt.close(fig)


def lines(facts, lang, name, rows, labels):
    fig, ax = axes()
    unit = "US$ miliar" if lang == "id" else "US$ billion"
    decorate(ax, lang, unit)
    for key, label, color in zip(("exports", "imports"), labels, (TEAL, NAVY)):
        ax.plot(rows, [r[key] / 1000 for r in facts[name]], color=color, label=label,
                linewidth=2.6, marker="o", markersize=4.4)
    ax.legend(loc="upper left", frameon=False, ncols=2)
    if name == "monthly":
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%y"))
        ax.set_xticks([date(2025, m, 1) for m in [1, 4, 7, 10]] +
                      [date(2026, m, 1) for m in [1, 4, 7, 10]])
    ax.margins(x=0.025)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.12)
    finish(fig, name, lang)


def chart_uses(facts, lang):
    use = {r["period"]: r for r in facts["import_use"]}
    rows = [use[key] for key in ["2024", "2025", "2025-01/10", "2026-01/10"]]
    fig, ax = axes()
    decorate(ax, lang, "%")
    years = ["2024", "2025", "Jan–Okt 2025", "Jan–Okt 2026"] if lang == "id" else [
        "2024", "2025", "Jan–Oct 2025", "Jan–Oct 2026"]
    labels = ["Bahan baku/penolong", "Barang modal", "Barang konsumsi"] if lang == "id" else [
        "Raw and supporting materials", "Capital goods", "Consumer goods"]
    bases = [0.0] * len(rows)
    for key, label, color in zip(("intermediate", "capital", "consumption"), labels, (TEAL, NAVY, GOLD)):
        values = [r[key + "_share_pct"] for r in rows]
        ax.bar(years, values, bottom=bases, width=0.64, color=color, label=label)
        for index, (base, value) in enumerate(zip(bases, values)):
            ax.text(index, base + value / 2, format_num(value, lang, 1) + "%", color="white",
                    ha="center", va="center", fontsize=9, fontweight="bold")
        bases = [a + b for a, b in zip(bases, values)]
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.05), frameon=False, ncols=3, fontsize=8.7)
    finish(fig, "uses", lang)


def chart_gdp(facts, lang):
    fig, ax = axes()
    decorate(ax, lang, "% PDB" if lang == "id" else "% of GDP")
    labels = ["Ekspor + impor", "Ekspor", "Impor"] if lang == "id" else ["Exports + imports", "Exports", "Imports"]
    for key, color, label in zip(("openness_pct", "exports_gdp_pct", "imports_gdp_pct"),
                                 (TEAL, NAVY, RUST), labels):
        ax.plot([row["year"] for row in facts["gdp"]], [row[key] for row in facts["gdp"]],
                color=color, marker="o", linewidth=2.4, label=label, markersize=4.5)
    ax.legend(loc="upper left", frameon=False, ncols=3)
    ax.set_ylim(0, 58)
    ax.set_xticks(range(2020, 2026))
    finish(fig, "gdp", lang)


def main():
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
                         "font.size": 10.3, "axes.labelsize": 10.3, "axes.unicode_minus": True})
    facts = json.loads((BUILD / "facts.json").read_text(encoding="utf-8"))
    for lang in ("id", "en"):
        labels = ["Ekspor FOB", "Impor CIF"] if lang == "id" else ["Exports FOB", "Imports CIF"]
        lines(facts, lang, "annual", [r["year"] for r in facts["annual"]], labels)
        lines(facts, lang, "monthly", [date.fromisoformat(r["period"] + "-01") for r in facts["monthly"]], labels)
        chart_uses(facts, lang)
        chart_gdp(facts, lang)


if __name__ == "__main__":
    main()
