"""Create input snapshots from the source PDF text and WDI API response files."""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "inputs"
DASHES = {"–", "—", "─", "-"}
ID_NUMBER = r"-?\d[\d. ]*,\d+"
INT_CELL = re.compile(r"[\d.]+|[–—─-]")
MONTHS = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
GOODS_FIELDS = ["exports", "exports_oil", "exports_non_oil", "imports", "imports_oil", "imports_non_oil",
                "balance", "balance_oil", "balance_non_oil"]


def write_csv(filename, rows):
    if not rows:
        raise ValueError(f"No rows for {filename}")
    DEST.mkdir(parents=True, exist_ok=True)
    with (DEST / filename).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def read_pages(raw, key, first, last):
    text = (raw / f"{key}.txt").read_text(encoding="utf-8")
    pages = re.split(r"@@ PAGE (\d+) OF \d+ @@", text)
    return "\n".join(pages[i + 1] for i in range(1, len(pages), 2)
                     if first <= int(pages[i]) <= last)


def id_values(line):
    return [float(value.replace(" ", "").replace(".", "").replace(",", "."))
            for value in re.findall(ID_NUMBER, line)]


def integer_cell(cell):
    return 0 if cell in DASHES else int(cell.replace(".", ""))


def extract_rank_input(raw, key, pages, scope, flow, coded, source):
    output = []
    for line in read_pages(raw, key, *pages).splitlines():
        parts = re.split(r"\s{2,}", line.strip())
        if scope == "hs6" and line.lstrip().startswith(("151110", "151190")):
            match = re.fullmatch(
                r"\s*(151110|151190)\s+(.*?)(\d{1,3}(?:\.\d{3})+)"
                r"\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*", line
            )
            if match:
                parts = list(match.groups())
        if len(parts) != (6 if coded else 5):
            continue
        prefix, values = parts[:-4], parts[-4:]
        if not all(INT_CELL.fullmatch(cell) for cell in values):
            continue
        label = prefix[-1]
        if label.lower().startswith(("total", "other countr", "others", "jumlah", "grand")):
            continue
        if not re.search(r"[A-Za-z]", label):
            continue
        code = prefix[0] if coded else label
        if scope == "partner" and coded and not re.fullmatch(r"[A-Z]{2}", code):
            continue
        if scope in ("hs2", "province") and not re.fullmatch(r"\d{2}", code):
            continue
        if scope == "hs6" and code not in {"151110", "151190"}:
            continue
        kg24, us24, kg25, us25 = map(integer_cell, values)
        for year, weight, value in [(2024, kg24, us24), (2025, kg25, us25)]:
            output.append({"scope": scope, "flow": flow, "code": code, "label": label,
                           "year": year, "weight_kg": weight, "value_usd": value, "source_id": source})
    return output


def extract_annual(raw):
    rows = []
    for line in read_pages(raw, "bps_ann_m", 47, 47).splitlines():
        match = re.match(r"\s*(20(?:1[6-9]|2[0-5]))\s+", line)
        if match:
            values = id_values(line[match.end():])
            if len(values) == 9:
                rows.append({"year": int(match.group(1)), **dict(zip(GOODS_FIELDS, values)),
                             "source_id": "BPS_M6"})
    assert len(rows) == 10
    return [row for row in rows if row["year"] >= 2020]


def extract_month_view(raw, name, year, pages, source, skip_initial_december=False):
    months = []
    summary = {}
    for line in read_pages(raw, name, *pages).splitlines():
        match = re.match(r"\s*(" + "|".join(MONTHS) + r")\s+", line)
        if match:
            values = id_values(line[match.end():])
            if len(values) != 9:
                continue
            month_index = MONTHS.index(match.group(1)) + 1
            if skip_initial_december and not months and month_index == 12:
                skip_initial_december = False
                continue
            fields = [values[i] for i in [2, 0, 1, 5, 3, 4, 8, 6, 7]]
            months.append({"period": f"{year}-{month_index:02d}",
                           **dict(zip(GOODS_FIELDS, fields)), "source_id": source})
        elif re.match(r"\s*Jan[-–](?:Okt|Des)", line):
            label, *tail = line.strip().split(None, 1)
            values = id_values(tail[0]) if tail else []
            if len(values) == 9:
                fields = [values[i] for i in [2, 0, 1, 5, 3, 4, 8, 6, 7]]
                summary[label] = dict(zip(GOODS_FIELDS, fields))
    return months, summary


def extract_wdi(raw):
    wide = {i: {"year": i} for i in range(2020, 2026)}
    for file in sorted(raw.glob("wdi_*.json")):
        code = file.stem.removeprefix("wdi_")
        data = json.loads(file.read_bytes())[1]
        for item in data:
            year = int(item["date"])
            if year in wide:
                wide[year][code] = item["value"]
    assert "NE.TRD.GNFS.ZS" in wide[2025]
    return list(wide.values())


def extract_uses(raw):
    rows = []
    for line in read_pages(raw, "bps_ann_m", 38, 38).splitlines():
        match = re.match(r"\s*(20(?:1[6-9]|2[0-5]))\s{2,}", line)
        if match:
            cells = re.split(r"\s{2,}", line[match.end():].strip())
            if len(cells) == 8:
                amounts = [float(c.replace(" ", "").replace(".", "").replace(",", ".")) for c in cells[:4]]
                rows.append(dict(zip(["period", "consumption", "intermediate", "capital", "imports", "source_id"],
                                     [match.group(1), *amounts, "BPS_M3"])))
    assert len(rows) == 10
    for i, (c, m, k, t) in enumerate([
        (18019.9, 139518.0, 40280.9, 197818.8),
        (20720.8, 169846.8, 46241.5, 236809.1),
    ]):
        rows.append(dict(zip(["period", "consumption", "intermediate", "capital", "imports", "source_id"],
                             [f"{2025 + i}-01/10", c, m, k, t, "BPS_OCT"])))
    return [row for row in rows if int(row["period"][:4]) >= 2020]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=ROOT / ".research" / "raw")
    args = parser.parse_args()
    raw = args.raw
    write_csv("bps_annual_customs.csv", extract_annual(raw))
    rank_queries = [
        ("bps_ann_x", (63, 68), "partner", "X", True, "BPS_X31"),
        ("bps_ann_m", (54, 58), "partner", "M", False, "BPS_MA2"),
        ("bps_ann_x", (84, 85), "hs2", "X", True, "BPS_X35"),
        ("bps_ann_m", (59, 60), "hs2", "M", True, "BPS_MA3"),
        ("bps_ann_x", (76, 76), "province", "X", True, "BPS_X33"),
        ("bps_ann_x", (86, 105), "hs6", "X", True, "BPS_X36"),
    ]
    ranks = []
    for args in rank_queries:
        lines = extract_rank_input(raw, *args)
        print(args[2:4], len(lines) // 2)
        if args[2] in ("hs2", "partner") and len(lines) < 170:
            raise ValueError(f"Incomplete BPS table {args}")
        ranks.extend(lines)
    write_csv("bps_rank_inputs.csv", ranks)
    dec, _ = extract_month_view(raw, "bps_dec25", 2025, (14, 14), "BPS_DEC", True)
    oct_all, oct_summary = extract_month_view(raw, "bps_oct26", 2026, (14, 14), "BPS_OCT")
    oct_25 = [{**r, "period": r["period"].replace("2026", "2025")} for r in oct_all[:3]]
    latest = oct_all[3:]
    assert len(dec) == 12 and len(oct_25) == 3 and len(latest) == 10
    write_csv("bps_monthly_customs.csv", dec[:9] + oct_25 + latest)
    ytd = [(2025, k, v) if "r" in k else (2026, k, v)
           for k, v in oct_summary.items() if "Okt" in k]
    assert len(ytd) == 2
    write_csv("bps_ytd_customs.csv", [{"year": y, "months": 10, **data, "source_id": "BPS_OCT"}
                                      for y, _, data in ytd])
    write_csv("bps_import_use.csv", extract_uses(raw))
    write_csv("wdi_annual.csv", extract_wdi(raw))


if __name__ == "__main__":
    main()
