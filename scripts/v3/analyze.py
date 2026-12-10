"""Reproduce the V3 market screening, decisions, and macroeconomic checks."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from fetch_public import MARKETS, PRODUCTS, RAW, ROOT, STRATEGIC_INPUTS


DATA = ROOT / "data" / "v3"
BUILD = ROOT / ".research" / "v3" / "build"
COUNTRIES = {
    "36": ("Australia", "Australia"), "124": ("Kanada", "Canada"),
    "276": ("Jerman", "Germany"), "392": ("Jepang", "Japan"),
    "826": ("Britania Raya", "United Kingdom"), "842": ("Amerika Serikat", "United States"),
    "156": ("Tiongkok", "China"), "699": ("India", "India"),
    "528": ("Belanda", "Netherlands"), "784": ("Uni Emirat Arab", "United Arab Emirates"),
    "710": ("Afrika Selatan", "South Africa"), "704": ("Vietnam", "Viet Nam"),
    "458": ("Malaysia", "Malaysia"), "410": ("Korea Selatan", "South Korea"),
    "682": ("Arab Saudi", "Saudi Arabia"),
}
GOODS = {
    "090111": ("Kopi hijau", "Green coffee", "A01"),
    "090121": ("Kopi sangrai", "Roasted coffee", "C10T12"),
    "180400": ("Lemak dan minyak kakao", "Cocoa butter, fat and oil", "C10T12"),
    "180500": ("Bubuk kakao tanpa gula", "Unsweetened cocoa powder", "C10T12"),
    "151190": ("Minyak sawit selain mentah", "Palm oil other than crude", "C10T12"),
    "030617": ("Udang beku lainnya", "Other frozen shrimp and prawns", "C10T12"),
    "160414": ("Tuna olahan atau diawetkan", "Prepared or preserved tuna", "C10T12"),
    "400122": ("Karet alam TSNR", "Technically specified natural rubber", "C22"),
    "640411": ("Alas kaki olahraga tekstil", "Textile sports footwear", "C13T15"),
    "940360": ("Furnitur kayu lainnya", "Other wooden furniture", "C31T33"),
    "850440": ("Konverter statis", "Static converters", "C27"),
    "720260": ("Feronikel", "Ferronickel", "C24"),
    "721933": ("Baja nirkarat canai dingin", "Cold-rolled stainless steel", "C241_2431"),
}
INPUT_NAMES = {
    "270900": ("Minyak mentah", "Crude petroleum"),
    "271019": ("Minyak olahan selain minyak ringan", "Other refined petroleum oils"),
    "854231": ("Prosesor dan pengendali", "Processors and controllers"),
    "847150": ("Unit pemrosesan komputer", "Computer processing units"),
    "100199": ("Gandum non-durum lainnya", "Other non-durum wheat"),
}
INDUSTRIES = {
    "_T": ("Total Indonesia", "Indonesia total"),
    "A01": ("Tanaman, hewan, dan jasa terkait", "Crops, animals and related services"),
    "C10T12": ("Makanan, minuman, dan tembakau", "Food, beverages and tobacco"),
    "C13T15": ("Tekstil, pakaian, dan kulit", "Textiles, apparel and leather"),
    "C22": ("Karet dan plastik", "Rubber and plastics"),
    "C24": ("Logam dasar", "Basic metals"),
    "C241_2431": ("Besi dan baja dasar", "Basic iron and steel"),
    "C27": ("Peralatan listrik", "Electrical equipment"),
    "C31T33": ("Furnitur dan manufaktur lain", "Furniture and other manufacturing"),
}
WEIGHTS = {"base": (30, 20, 20, 15, 15),
           "domestic": (25, 15, 35, 10, 15),
           "risk": (25, 15, 15, 15, 30)}
LABELS = {
    "potential": ("Potensi baru", "Development opportunity"),
    "continue": ("Lanjutkan dan perkuat", "Continue and strengthen"),
    "hold": ("Hindari atau tunda", "Avoid or defer"),
    "unrated": ("Belum dapat dinilai", "Insufficient evidence"),
}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def json_from(path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_to(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def ratio(numerator, denominator, factor=100):
    return numerator / denominator * factor if numerator is not None and denominator else None


def value(row, field="value_usd"):
    if row is None or row[field] in ("", None):
        return None
    return float(row[field])


def snapshot_trade(provenance):
    result = []
    for key, source in sorted(provenance.items()):
        if not source["file"].endswith(".json"):
            continue
        data = json_from(RAW / source["file"])["data"]
        assert len(data) < 500, (key, "Preview may be truncated")
        for row in data:
            if 376 in (row["reporterCode"], row["partnerCode"]):
                continue
            usd, cif, fob = row["primaryValue"], row["cifvalue"], row["fobvalue"]
            if usd is None:
                continue
            if row["flowCode"] == "X" and usd == fob:
                valuation = "FOB"
            elif usd == cif:
                valuation = "CIF"
            elif usd == fob:
                valuation = "FOB"
            else:
                valuation = "reporter primary value"
            result.append({"source": key, "year": row["refYear"], "reporter": row["reporterCode"],
                           "reporter_name": row["reporterDesc"], "partner": row["partnerCode"],
                           "partner_name": row["partnerDesc"], "hs6": row["cmdCode"],
                           "flow": row["flowCode"], "hs_edition": row["classificationCode"],
                           "original_classification": int(row["isOriginalClassification"]),
                           "reported_record": int(row["isReported"]), "aggregate_record": int(row["isAggregate"]),
                           "value_usd": usd, "net_weight_kg": row["netWgt"],
                           "weight_estimated": int(row["isNetWgtEstimated"]), "valuation": valuation})
    return result


def snapshot_tiva():
    series = {"EXGR", "EXGR_DVA", "EXGR_FVA", "FFD_DVA", "VALU"}
    output = []
    for edition in (2025, 2026):
        source = "tiva" + str(edition)[-2:]
        for row in read_csv(RAW / (source + ".csv")):
            if row["ACTIVITY"] not in INDUSTRIES or row["MEASURE"] not in series:
                continue
            assert row["REF_AREA"] == "IDN" and row["COUNTERPART_AREA"] == "W"
            assert row["UNIT_MEASURE"] == "USD" and row["UNIT_MULT"] == "6"
            output.append({"edition": edition, "year": row["TIME_PERIOD"], "industry": row["ACTIVITY"],
                           "measure": row["MEASURE"], "value_usd_m": row["OBS_VALUE"], "source": source})
    return sorted(output, key=lambda r: (r["edition"], r["year"], r["industry"], r["measure"]))


def pin():
    provenance = {}
    for group in ("screen", "detail", "oecd"):
        provenance.update(json_from(RAW / f"provenance_{group}.json"))
    write_csv(DATA / "comtrade_inputs.csv", snapshot_trade(provenance))
    write_csv(DATA / "tiva_inputs.csv", snapshot_tiva())
    json_to(DATA / "retrieval.json", {"access_date": "2026-12-10", "requests": provenance})


def tiva_summary(rows):
    series = defaultdict(dict)
    for r in rows:
        series[(int(r["edition"]), int(r["year"]), r["industry"])][r["measure"]] = float(r["value_usd_m"])
    output = []
    for (edition, year, industry), items in sorted(series.items()):
        gross, domestic, foreign = (items[k] for k in ("EXGR", "EXGR_DVA", "EXGR_FVA"))
        # The published total has residuals below USD 0.1 million.
        assert abs(gross - domestic - foreign) < .1, (edition, year, industry)
        output.append({"edition": edition, "year": year, "industry": industry,
                       "industry_id": INDUSTRIES[industry][0], "industry_en": INDUSTRIES[industry][1],
                       "gross_exports_usd_m": gross, "domestic_va_in_exports_usd_m": domestic,
                       "foreign_va_in_exports_usd_m": foreign,
                       "component_residual_usd_m": round(gross - domestic - foreign, 3),
                       "dva_share_exports_pct": ratio(domestic, gross),
                       "fva_share_exports_pct": ratio(foreign, gross), "domestic_va_usd_m": items["VALU"],
                       "dva_foreign_demand_usd_m": items["FFD_DVA"],
                       "foreign_demand_share_domestic_va_pct": ratio(items["FFD_DVA"], items["VALU"])})
    return output


def make_screen(rows):
    lookup = {}
    suppliers = defaultdict(list)
    for r in rows:
        source = r["source"]
        k = (r["reporter"], r["hs6"], r["year"], r["partner"])
        if source.startswith(("market_", "mirror_", "world_id_")):
            assert k not in lookup, k
            lookup[k] = r
        elif source.startswith("suppliers_") and r["partner"] not in ("0", "360", "899"):
            suppliers[(r["reporter"], r["hs6"])].append(r)
    output = []
    for market in (m for group in MARKETS for m in group):
        for hs6 in PRODUCTS:
            now = lookup.get((market, hs6, "2025", "0"))
            before = lookup.get((market, hs6, "2022", "0"))
            indonesia = lookup.get((market, hs6, "2025", "360"))
            mirror = lookup.get(("360", hs6, "2025", market))
            world_indonesia = lookup.get(("360", hs6, "2025", "0"))
            usd, old_usd = value(now), value(before)
            local, fob = value(indonesia), value(mirror)
            gross_id = value(world_indonesia)
            same_edition = bool(now and before and now["hs_edition"] == before["hs_edition"] == "H6")
            same_basis = bool(now and before and now["valuation"] == before["valuation"])
            cagr = 100 * ((usd / old_usd) ** (1 / 3) - 1) if usd and old_usd and same_edition and same_basis else None
            weights = (value(now, "net_weight_kg"), value(before, "net_weight_kg"))
            weight_cagr = (100 * ((weights[0] / weights[1]) ** (1 / 3) - 1)
                           if same_edition and all(weights)
                           and now["weight_estimated"] == before["weight_estimated"] == "0" else None)
            same_source = bool(now and indonesia and now["hs_edition"] == indonesia["hs_edition"]
                               and now["valuation"] == indonesia["valuation"])
            share = ratio(local, usd) if same_source else None
            if share is not None:
                assert share <= 100.1, (market, hs6, share)
            competitors = sorted(suppliers[(market, hs6)], key=lambda x: value(x), reverse=True)[:2]
            names = [r["partner_name"] for r in competitors] + [""] * (2 - len(competitors))
            comp_values = [value(r) for r in competitors] + [None] * (2 - len(competitors))
            output.append({"market": market, "country_id": COUNTRIES[market][0], "country_en": COUNTRIES[market][1],
                           "hs6": hs6, "product_id": GOODS[hs6][0], "product_en": GOODS[hs6][1],
                           "sector_proxy": GOODS[hs6][2], "market_imports_2022_usd": old_usd,
                           "market_imports_2025_usd": usd, "market_cagr_2022_25_pct": cagr,
                           "market_weight_cagr_2022_25_pct": weight_cagr,
                           "indonesia_in_market_2025_usd": local, "indonesia_share_market_pct": share,
                           "indonesia_reported_export_2025_fob_usd": fob, "indonesia_world_export_2025_fob_usd": gross_id,
                           "destination_share_of_indonesia_fob_pct": ratio(fob, gross_id),
                           "reporter_minus_mirror_usd": local - fob if local is not None and fob is not None else None,
                           "import_valuation": now["valuation"] if now else "",
                           "supplier_1": names[0], "supplier_1_usd": comp_values[0],
                           "supplier_2": names[1], "supplier_2_usd": comp_values[1],
                           "source_2022": before["source"] if before else "",
                           "source_2025": now["source"] if now else "",
                           "mirror_source": mirror["source"] if mirror else "",
                           "supplier_source": competitors[0]["source"] if competitors else ""})
    return output


def percentile(value_, sample):
    return 100 * (sum(x < value_ for x in sample) + .5 * sum(x == value_ for x in sample)) / len(sample)


def decisions(screen, cases, tiva):
    complete = [x for x in screen if x["market_cagr_2022_25_pct"] is not None
                and x["indonesia_share_market_pct"] is not None]
    fields = ("market_imports_2025_usd", "market_cagr_2022_25_pct", "indonesia_share_market_pct")
    pool = {k: [r[k] for r in complete] for k in fields}
    world = {r["hs6"]: r["indonesia_world_export_2025_fob_usd"] for r in screen}
    domestic = {r["industry"]: r["dva_share_exports_pct"] for r in tiva
                if r["year"] == 2024 and r["edition"] == 2026}
    rules = {(r["market"], r["hs6"]): r for r in cases}
    output = []
    for r in screen:
        case = rules.get((r["market"], r["hs6"]))
        if case is None:
            continue
        share, local = r["indonesia_share_market_pct"], r["indonesia_in_market_2025_usd"]
        cagr, usd = r["market_cagr_2022_25_pct"], r["market_imports_2025_usd"]
        dva = domestic[r["sector_proxy"]]
        rule = "unrated"
        if case["gate"]:
            rule = "hold"
        elif r in complete and case["base_duty_pct"] is not None:
            if local >= 25e6 or (share >= 10 and local >= 5e6):
                rule = "continue"
            elif usd >= 50e6 and cagr > 0 and local > 0:
                rule = "potential"
        if r in complete and case["base_duty_pct"] is not None:
            demand = .65 * percentile(usd, pool[fields[0]]) + .35 * percentile(cagr, pool[fields[1]])
            ready = (.60 * percentile(r["indonesia_world_export_2025_fob_usd"], world.values())
                     + .40 * percentile(share, pool[fields[2]]))
            access = max(0, 100 - 4 * case["base_duty_pct"])
            risk = 100 - 15 * len(case["risk_flags"]) - (35 if case["gate"] else 0)
            scores = (demand, ready, dva, access, max(0, risk))
            totals = {"score_" + label: round(sum(w * v for w, v in zip(weights, scores)) / 100, 3)
                      for label, weights in WEIGHTS.items()}
        else:
            scores = (None, None, dva, None, None)
            totals = {"score_" + label: None for label in WEIGHTS}
        output.append({**r, **{k: v for k, v in case.items() if k not in ("market", "hs6")},
                       "decision": rule, "decision_id": LABELS[rule][0], "decision_en": LABELS[rule][1],
                       **dict(zip(("demand_score", "supply_score", "domestic_proxy_score",
                                   "access_score", "risk_score"), scores)), **totals})
    for kind in WEIGHTS:
        key = "score_" + kind
        for category in ("potential", "continue", "hold"):
            eligible = [r for r in output if r["decision"] == category and r[key] is not None]
            for rank, row in enumerate(sorted(eligible, key=lambda r: (-r[key], r["market"], r["hs6"])), 1):
                row["rank_" + kind] = rank
    for row in output:
        for kind in WEIGHTS:
            row.setdefault("rank_" + kind, None)
    return sorted(output, key=lambda x: (x["decision"], x["rank_base"] or 999, x["market"], x["hs6"]))


def input_concentration(rows):
    grouped = defaultdict(list)
    for row in rows:
        if row["source"].startswith("inputs_"):
            grouped[row["hs6"]].append(row)
    result = []
    for hs6 in STRATEGIC_INPUTS:
        data = grouped[hs6]
        world, = (value(x) for x in data if x["partner"] == "0")
        suppliers = sorted((r for r in data if r["partner"] not in ("0", "899") and value(r) > 0),
                           key=lambda r: -value(r))
        total = sum(value(r) for r in suppliers)
        leading = suppliers[:3]
        assert len(leading) == 3
        result.append({"hs6": hs6, "input_id": INPUT_NAMES[hs6][0], "input_en": INPUT_NAMES[hs6][1],
                       "world_usd": world, "allocation_coverage_pct": ratio(total, world),
                       "supplier_1": leading[0]["partner_name"], "share_1_pct": ratio(value(leading[0]), world),
                       "supplier_2": leading[1]["partner_name"], "share_2_pct": ratio(value(leading[1]), world),
                       "supplier_3": leading[2]["partner_name"], "share_3_pct": ratio(value(leading[2]), world),
                       "top3_share_pct": ratio(sum(value(r) for r in leading), world),
                       "hhi_allocated": sum(ratio(value(r), total) ** 2 for r in suppliers),
                       "source": leading[0]["source"]})
    return result


def audit_v2():
    from decimal import Decimal as D

    read = lambda name: read_csv(ROOT / "data" / (name + ".csv"))
    y25, y26 = read("ytd_customs")
    annual = read("annual_customs")[-1]
    metrics = []

    def add(key, baseline, check, unit, source):
        assert abs(float(baseline) - float(check)) < .011, (key, baseline, check)
        metrics.append({"key": key, "v2_value": float(baseline), "v3_check": float(check),
                        "unit": unit, "source": source})

    balance = lambda r: D(r["exports"]) - D(r["imports"])
    add("merchandise_balance_2025", 41142.7, balance(annual), "USD million", "BPS_M6")
    add("merchandise_balance_ytd_2025", 35918.7, balance(y25), "USD million", "BPS_OCT")
    add("merchandise_balance_ytd_2026", 12260.0, balance(y26), "USD million", "BPS_OCT")
    add("exports_ytd_growth", 6.56, 100 * (D(y26["exports"]) / D(y25["exports"]) - 1), "%", "BPS_OCT")
    add("imports_ytd_growth", 19.71, 100 * (D(y26["imports"]) / D(y25["imports"]) - 1), "%", "BPS_OCT")
    for row, source in zip(read("official_contributions"), ("GDP_BRS", "GDP_Q3_2025", "GDP_Q3")):
        add("net_export_" + row["period"], row["net_exports_pp"],
            D(row["exports_pp"]) + D(row["imports_pp_signed"]), "percentage points", source)
    ict = next(r for r in read("services_breakdown") if r["period"] == "2026Q2")
    add("ict_balance_q2_2026", -626, D(ict["ict_credits_usd_m"]) - D(ict["ict_debits_usd_m"]),
        "USD million", "BI_SERV")
    ranks = read("comtrade_crosscheck")
    for flow, scope in ((f, s) for f in ("X", "M") for s in ("hs2", "partner")):
        verified = sum(r["rank_agrees"] == "True" for r in ranks if r["flow"] == flow and r["scope"] == scope)
        add(f"rank_matches_{scope}_{flow}", 10, verified, "ranks", "CT_HS" if scope == "hs2" else "CT_PARTNER")
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pin", action="store_true", help="Replace V3-only pinned inputs from the downloaded snapshots.")
    args = parser.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)
    if args.pin:
        pin()
    trade = read_csv(DATA / "comtrade_inputs.csv")
    tiva = tiva_summary(read_csv(DATA / "tiva_inputs.csv"))
    screen = make_screen(trade)
    cases = decisions(screen, json_from(DATA / "cases.json"), tiva)
    imports = input_concentration(trade)
    audit = audit_v2()
    options = {"tiva": tiva, "market_screen": screen, "market_decisions": cases,
               "import_concentration": imports, "audit_v2": audit}
    for name, records in options.items():
        if name == "market_decisions":
            cleaned = [{**r, "risk_flags": " | ".join(r["risk_flags"]), "sources": " | ".join(r["sources"])}
                       for r in records]
        else:
            cleaned = records
        write_csv(DATA / f"{name}.csv", cleaned)
    options["baseline"] = json_from(ROOT / ".research" / "build" / "facts.json")
    options["observations_v3"] = json_from(DATA / "impact_observations.json")
    json_to(BUILD / "facts.json", options)
    print(f"V3 tables: {len(screen)} screened combinations, {len(cases)} access cases, {len(imports)} inputs.")


if __name__ == "__main__":
    main()
