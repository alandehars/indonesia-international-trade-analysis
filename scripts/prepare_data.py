"""Validate the pinned inputs and reproduce the tables used by both languages."""
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / ".research" / "build"
DATA = ROOT / "data"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def input_rows(name):
    return read_csv(DATA / "inputs" / f"{name}.csv")


def change(current, previous):
    return (current / previous - 1) * 100


def rounded(value, digits=6):
    return round(value, digits) if value is not None else None


def customs(name):
    rows = input_rows(name)
    for row in rows:
        for k in row.keys() - {"year", "period", "months", "source_id"}:
            row[k] = float(row[k])
        for suffix in ("", "_oil", "_non_oil"):
            residual = row["exports" + suffix] - row["imports" + suffix] - row["balance" + suffix]
            assert abs(residual) < 0.21, (name, row, residual)
        for flow in ("exports", "imports", "balance"):
            assert abs(row[flow] - row[flow + "_oil"] - row[flow + "_non_oil"]) < 0.21
    return rows


def gdp_series(wdi):
    rows = input_rows("bps_gdp_levels")
    output = []
    for year in range(2020, 2026):
        wd = wdi[str(year)]
        if year == 2020:
            x, m = float(wd["NE.EXP.GNFS.ZS"]), float(wd["NE.IMP.GNFS.ZS"])
            gdp_real = float(wd["NY.GDP.MKTP.KN"]) / 1e12
            x_real = float(wd["NE.EXP.GNFS.KN"]) / 1e12
            m_real = float(wd["NE.IMP.GNFS.KN"]) / 1e12
            source = "WDI"
            status = "published"
        else:
            data = rows[year - 2021]
            assert int(data["year"]) == year
            gdp = float(data["gdp_current_idr_tn"])
            x = float(data["exports_current_idr_tn"]) / gdp * 100
            m = float(data["imports_current_idr_tn"]) / gdp * 100
            gdp_real, x_real, m_real = (float(data[k]) for k in
                                       ("gdp_real_idr_tn", "exports_real_idr_tn", "imports_real_idr_tn"))
            source = data["source_id"]
            status = data["status"]
            assert abs(x + m - float(wd["NE.TRD.GNFS.ZS"])) < 0.01
        previous = output[-1] if output else None
        x_pp = ((x_real - previous["exports_real_idr_tn"]) / previous["gdp_real_idr_tn"] * 100
                if previous else None)
        m_pp = (-(m_real - previous["imports_real_idr_tn"]) / previous["gdp_real_idr_tn"] * 100
                if previous else None)
        if year == 2021:
            # WDI links the 2020 real levels on a slightly different vintage.
            # A single-vintage BPS comparison begins at the 2022 growth observation.
            x_pp = m_pp = None
        output.append({"year": year, "exports_gdp_pct": rounded(x), "imports_gdp_pct": rounded(m),
                       "openness_pct": rounded(x + m), "gdp_growth_pct": rounded(float(wd["NY.GDP.MKTP.KD.ZG"])),
                       "gdp_real_idr_tn": gdp_real, "exports_real_idr_tn": x_real,
                       "imports_real_idr_tn": m_real, "export_growth_pp": rounded(x_pp),
                       "import_growth_pp_signed": rounded(m_pp),
                       "net_export_growth_pp": rounded(x_pp + m_pp if x_pp is not None else None),
                       "source_id": source, "status": status})
    return output


def rankings(annual_by_year):
    groups = defaultdict(list)
    for row in input_rows("bps_rank_inputs"):
        row["value_usd"] = int(row["value_usd"])
        row["weight_kg"] = int(row["weight_kg"])
        groups[row["scope"], row["flow"], row["year"]].append(row)
    combined = []
    coverage = []
    for (scope, flow, year), group in sorted(groups.items()):
        denominator = annual_by_year[year]["exports" if flow == "X" else "imports"] * 1e6
        total_captured = sum(r["value_usd"] for r in group)
        unique_codes = {r["code"] for r in group}
        assert len(unique_codes) == len(group), (scope, flow, year, "duplicate codes")
        if scope in {"hs2", "partner", "province"}:
            assert total_captured <= denominator + 100000
            if scope in {"hs2", "partner"}:
                assert denominator - total_captured < sorted((r["value_usd"] for r in group), reverse=True)[9]
        coverage.append({"scope": scope, "flow": flow, "year": year,
                         "coverage_pct": rounded(total_captured / denominator * 100),
                         "unallocated_or_unparsed_usd": round(denominator - total_captured),
                         "records": len(group)})
        for rank, row in enumerate(sorted(group, key=lambda r: (-r["value_usd"], r["code"])), 1):
            value, weight = row["value_usd"], row["weight_kg"]
            combined.append({**row, "rank": rank, "share_of_flow_pct": rounded(value / denominator * 100),
                             "unit_value_usd_per_kg": rounded(value / weight if weight else None)})
    return combined, coverage


def rank_comparison(rows):
    prior = {(r["scope"], r["flow"], r["code"]): r for r in rows if r["year"] == "2024"}
    output = []
    for row in rows:
        if row["year"] != "2025":
            continue
        key = (row["scope"], row["flow"], row["code"])
        previous = prior.get(key)
        output.append({**row, "rank_2024": previous["rank"] if previous else None,
                       "value_2024_usd": previous["value_usd"] if previous else None,
                       "share_2024_pct": previous["share_of_flow_pct"] if previous else None,
                       "growth_pct": rounded(change(row["value_usd"], previous["value_usd"])) if previous and previous["value_usd"] else None})
    return output


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    annual = customs("bps_annual_customs")
    ytd = customs("bps_ytd_customs")
    months = customs("bps_monthly_customs")
    assert [r["year"] for r in annual] == [str(i) for i in range(2020, 2026)]
    assert [r["year"] for r in ytd] == ["2025", "2026"]
    assert len({r["period"] for r in months}) == 22
    recent = [r for r in months if r["period"].startswith("2026-")]
    for key in ("exports", "imports", "balance"):
        assert abs(sum(r[key] for r in recent) - ytd[-1][key]) < 0.6
    for index, row in enumerate(annual):
        previous = annual[index - 1] if index else None
        row["exports_yoy_pct"] = rounded(change(row["exports"], previous["exports"])) if previous else None
        row["imports_yoy_pct"] = rounded(change(row["imports"], previous["imports"])) if previous else None
    wdi = {r["year"]: r for r in input_rows("wdi_annual")}
    annual_by_year = {r["year"]: r for r in annual}
    gdp = gdp_series(wdi)
    ranks, coverage = rankings(annual_by_year)
    comparisons = rank_comparison(ranks)
    use = input_rows("bps_import_use")
    for row in use:
        for k in ("consumption", "intermediate", "capital", "imports"):
            row[k] = float(row[k])
        assert abs(row["consumption"] + row["intermediate"] + row["capital"] - row["imports"]) < 0.3
        for k in ("consumption", "intermediate", "capital"):
            row[k + "_share_pct"] = rounded(row[k] / row["imports"] * 100)
    external = input_rows("bi_external")
    services = input_rows("bi_services")
    for table in (external, services):
        for row in table:
            for k in row.keys() - {"period", "status", "source_id"}:
                row[k] = float(row[k])
    for row in external:
        bridge = sum(row[k] for k in ("goods_balance_usd_m", "services_balance_usd_m",
                                    "primary_income_usd_m", "secondary_income_usd_m"))
        assert abs(bridge - row["current_account_usd_m"]) <= 2
    observations = input_rows("selected_observations")
    for record in observations:
        record["value"] = float(record["value"])
    facts = {"annual": annual, "monthly": months, "ytd": ytd, "gdp": gdp, "ranks": ranks,
             "comparisons": comparisons, "rank_coverage": coverage, "import_use": use, "bop": external,
             "services": services, "observations": observations, "wdi": wdi}
    for filename, rows in [
        ("annual_customs.csv", annual), ("monthly_customs.csv", months), ("ytd_customs.csv", ytd),
        ("gdp_summary.csv", gdp), ("rankings.csv", ranks), ("rank_comparison.csv", comparisons),
        ("rank_coverage.csv", coverage), ("import_use.csv", use),
        ("external_accounts.csv", external), ("services_breakdown.csv", services),
    ]:
        write_csv(DATA / filename, rows)
    (BUILD / "facts.json").write_text(json.dumps(facts, ensure_ascii=False), encoding="utf-8")
    print(f"{len(annual)} annual, {len(months)} monthly and {len(ranks)} ranking observations")


if __name__ == "__main__":
    main()
