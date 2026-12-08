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
    assert [r["year"] for r in rows] == [str(y) for y in range(2020, 2026)]
    output = []
    for data in rows:
        year = data["year"]
        wd = wdi[year]
        gdp = float(data["gdp_current_idr_tn"])
        x = float(data["exports_current_idr_tn"]) / gdp * 100
        m = float(data["imports_current_idr_tn"]) / gdp * 100
        gdp_real, x_real, m_real = (float(data[k]) for k in
                                   ("gdp_real_idr_tn", "exports_real_idr_tn", "imports_real_idr_tn"))
        assert abs(x + m - float(wd["NE.TRD.GNFS.ZS"])) < 0.01
        previous = output[-1] if output else None
        growth = change(gdp_real, previous["gdp_real_idr_tn"]) if previous else -2.07
        assert abs(growth - float(wd["NY.GDP.MKTP.KD.ZG"])) < 0.01
        x_pp = ((x_real - previous["exports_real_idr_tn"]) / previous["gdp_real_idr_tn"] * 100
                if previous else None)
        m_pp = (-(m_real - previous["imports_real_idr_tn"]) / previous["gdp_real_idr_tn"] * 100
                if previous else None)
        output.append({"year": int(year), "exports_gdp_pct": rounded(x), "imports_gdp_pct": rounded(m),
                       "openness_pct": rounded(x + m), "gdp_growth_pct": rounded(growth),
                       "gdp_real_idr_tn": gdp_real, "exports_real_idr_tn": x_real,
                       "imports_real_idr_tn": m_real, "export_growth_pp": rounded(x_pp),
                       "import_growth_pp_signed": rounded(m_pp),
                       "net_export_growth_pp": rounded(x_pp + m_pp if x_pp is not None else None),
                       "source_id": data["source_id"], "status": data["status"]})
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


def comtrade_crosscheck(annual, rankings):
    bps = {(r["scope"], r["flow"], r["code"]): r for r in rankings if r["year"] == "2025"}
    annual_values = {"X": annual["exports"], "M": annual["imports"]}
    output = []
    for row in input_rows("comtrade_2025"):
        scope, flow, key = row["scope"], row["flow"], row["bps_code"]
        value = float(row["comtrade_value_usd"])
        bps_rank = None
        if scope == "world":
            bps_value = round(annual_values[flow] * 1e6)
        elif scope == "hs4":
            bps_value = sum(bps["hs6", flow, code]["value_usd"] for code in ("151110", "151190"))
        else:
            record = bps[scope, flow, key]
            bps_value = record["value_usd"]
            bps_rank = record["rank"]
        ct_rank = int(row["comtrade_rank"]) if row["comtrade_rank"] else None
        output.append({**row, "bps_value_usd": bps_value, "bps_rank": bps_rank,
                       "rank_agrees": ct_rank == bps_rank if ct_rank is not None else None,
                       "comtrade_minus_bps_usd": rounded(value - bps_value, 3),
                       "difference_pct_of_bps": rounded((value / bps_value - 1) * 100)})
    return output


def national_accounts_contributions(observations, gdp):
    values = {(r["id"], r["period"]): r["value"] for r in observations}
    output = []
    for period in ("2025", "2025Q3", "2026Q3"):
        export = values["exports_growth_contribution", period]
        imports = -values["imports_growth_contribution_before_subtraction", period]
        output.append({"period": period, "exports_pp": export, "imports_pp_signed": imports,
                       "net_exports_pp": rounded(export + imports, 2)})
    assert round(gdp[-1]["export_growth_pp"], 2) == output[0]["exports_pp"]
    assert round(gdp[-1]["import_growth_pp_signed"], 2) == output[0]["imports_pp_signed"]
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
    crosscheck = comtrade_crosscheck(annual_by_year["2025"], ranks)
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
        for flow in ("goods", "services"):
            assert abs(row[f"{flow}_exports_usd_m"] - row[f"{flow}_imports_usd_m"]
                       - row[f"{flow}_balance_usd_m"]) <= 1, (row["period"], flow)
    assert [r["period"] for r in external] == [r["period"] for r in services]
    for row in services:
        for key in ("travel", "transport", "ict"):
            assert abs(row[f"{key}_credits_usd_m"] - row[f"{key}_debits_usd_m"]
                       - row[f"{key}_balance_usd_m"]) <= 1, (row["period"], key)
    observations = input_rows("selected_observations")
    for record in observations:
        record["value"] = float(record["value"])
    contributions = national_accounts_contributions(observations, gdp)
    facts = {"annual": annual, "monthly": months, "ytd": ytd, "gdp": gdp, "ranks": ranks,
             "comparisons": comparisons, "rank_coverage": coverage, "import_use": use, "bop": external,
             "services": services, "observations": observations, "wdi": wdi,
             "crosscheck": crosscheck, "official_contributions": contributions}
    for filename, rows in [
        ("annual_customs.csv", annual), ("monthly_customs.csv", months), ("ytd_customs.csv", ytd),
        ("gdp_summary.csv", gdp), ("rankings.csv", ranks), ("rank_comparison.csv", comparisons),
        ("rank_coverage.csv", coverage), ("import_use.csv", use),
        ("external_accounts.csv", external), ("services_breakdown.csv", services),
        ("comtrade_crosscheck.csv", crosscheck), ("official_contributions.csv", contributions),
    ]:
        write_csv(DATA / filename, rows)
    (BUILD / "facts.json").write_text(json.dumps(facts, ensure_ascii=False), encoding="utf-8")
    print(f"{len(annual)} annual, {len(months)} monthly and {len(ranks)} ranking observations")


if __name__ == "__main__":
    main()
