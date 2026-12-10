"""Retrieve source snapshots for the V3 analysis without an API key."""

import argparse
import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / ".research" / "v3" / "raw"
TRADE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
SDMX = "https://sdmx.oecd.org/sti-public/rest/data/OECD.STI.PIE,"
PRODUCTS = ("090111", "090121", "180400", "180500", "151190", "030617", "160414",
            "400122", "640411", "940360", "850440", "720260", "721933")
MARKETS = (("36", "124", "276", "392", "826"), ("842", "156", "699", "528", "784"),
           ("710", "704", "458", "410", "682"))
STRATEGIC_INPUTS = ("270900", "271019", "854231", "847150", "100199")


def trade_url(year, reporters, products, flow, partners=None):
    fields = {"period": year, "reporterCode": ",".join(reporters), "cmdCode": ",".join(products),
              "flowCode": flow, "partner2Code": 0, "customsCode": "C00", "motCode": 0,
              "maxRecords": 500, "includeDesc": "true"}
    if partners is not None:
        fields["partnerCode"] = ",".join(partners)
    return TRADE + "?" + urlencode(fields)


def fetch(name, url, extension):
    path = RAW / (name + "." + extension)
    for attempt in range(6):
        try:
            if not path.is_file():
                accept = "application/json" if extension == "json" else "text/csv"
                request = Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": accept})
                with urlopen(request, timeout=35) as response:
                    data = response.read()
                if extension == "json":
                    parsed = json.loads(data)
                    if "data" not in parsed:
                        raise ValueError(str(parsed.get("error", "Missing Comtrade data")))
                path.write_bytes(data)
            data = path.read_bytes()
            count = len(json.loads(data)["data"]) if extension == "json" else len(data.splitlines()) - 1
            print(name, count, flush=True)
            return {"file": path.name, "url": url, "sha256": hashlib.sha256(data).hexdigest(),
                    "count": count}
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(f"{name}: HTTP {exc.code}. {exc.read(350).decode(errors='replace')}") from exc
            if attempt == 5:
                raise
            delay = exc.headers.get("Retry-After", "")
            time.sleep(min(25, int(delay)) if delay.isdigit() else min(20, 2 ** (attempt + 1)))
        except URLError:
            if attempt == 5:
                raise
            time.sleep(min(20, 2 ** (attempt + 1)))


def run_trade_requests(jobs):
    output = {}
    for index, (name, url) in enumerate(jobs):
        if index and not (RAW / (name + ".json")).is_file():
            time.sleep(1.25)
        output[name] = fetch(name, url, "json")
    return output


def screen_jobs():
    jobs = []
    for year in (2025, 2022):
        for index, reporters in enumerate(MARKETS):
            jobs.append((f"market_{year}_{index + 1}", trade_url(year, reporters, PRODUCTS, "M", ("0", "360"))))
        jobs.append((f"world_id_{year}", trade_url(year, ("360",), PRODUCTS, "X", ("0",))))
    for index, partners in enumerate(MARKETS):
        jobs.append((f"mirror_2025_{index + 1}", trade_url(2025, ("360",), PRODUCTS, "X", partners)))
    for code in STRATEGIC_INPUTS:
        jobs.append((f"inputs_2025_{code}", trade_url(2025, ("360",), (code,), "M")))
    return jobs


def detail_jobs(pairs_path):
    with pairs_path.open(encoding="utf-8") as stream:
        cases = json.load(stream)
    return [(f"suppliers_{market}_{code}", trade_url(2025, (market,), (code,), "M"))
            for market, code in sorted({(row["market"], row["hs6"]) for row in cases})]


def oecd_jobs():
    levels = "DSD_TIVA_MAINLV@DF_MAINLV,"
    return {
        "tiva26": SDMX + levels + "1.2/.IDN..W..A?startPeriod=2020&endPeriod=2024&format=csvfilewithlabels",
        "tiva25": SDMX + levels + "1.1/.IDN..W..A?startPeriod=2022&endPeriod=2022&format=csvfilewithlabels",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", choices=("screen", "detail", "oecd"))
    parser.add_argument("--pairs", type=Path, default=ROOT / "data" / "v3" / "cases.json")
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    if args.scope == "oecd":
        jobs = oecd_jobs()
        with ThreadPoolExecutor(max_workers=2) as pool:
            requests = {name: pool.submit(fetch, name, url, "csv") for name, url in jobs.items()}
            output = {name: request.result() for name, request in requests.items()}
    else:
        jobs = screen_jobs() if args.scope == "screen" else detail_jobs(args.pairs)
        output = run_trade_requests(jobs)
    (RAW / f"provenance_{args.scope}.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
