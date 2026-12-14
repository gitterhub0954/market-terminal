"""Read-only inventory of V0.8.8 sources and further official fields."""

import csv
import io
import json
import time
import urllib.parse as up
from collections import defaultdict
from datetime import UTC, datetime
from unittest.mock import patch

import build
import economic_calendar
import economic_tables
import positioning
import sources as s

from metrics import log_request, metric, results, today

# Field choices fixed before the run. Single request for federal TFF aggregates.
codes = (
    *positioning.INDICES,
    positioning.VIX,
    positioning.BTC,
    *positioning.SECTORS.values(),
)
tff_fields = positioning.FIELDS[2:] + (
    "dealer_positions_long_all",
    "dealer_positions_short_all",
    "other_rept_positions_long",
    "other_rept_positions_short",
)
curve_fields = {
    "nominal": [
        "BC_1MONTH",
        "BC_2MONTH",
        "BC_3MONTH",
        "BC_4MONTH",
        "BC_6MONTH",
        "BC_1YEAR",
        "BC_3YEAR",
        "BC_7YEAR",
        "BC_20YEAR",
    ],
    "real": ["TC_7YEAR", "TC_20YEAR", "TC_30YEAR"],
}
nipa_fields = {
    "monthly": {
        "DPCERC": "USD mn SAAR",
        "A065RC": "USD mn SAAR",
        "A067RC": "USD mn SAAR",
        "A071RC": "USD mn SAAR",
        "PSAVERT": "%",
        "DPCERG": "index",
        "DPCCRG": "index",
        "A011RC": "USD mn SAAR",
    },
    "quarterly": {
        "A191RC": "USD mn SAAR",
        "A191RX": "chained USD mn SAAR",
        "A191RG": "index",
        "A053RC": "USD mn SAAR",
        "A051RC": "USD mn SAAR",
        "A041RC": "USD mn SAAR",
        "A055RC": "USD mn SAAR",
        "A551RC": "USD mn SAAR",
        "A054RC": "USD mn SAAR",
    },
}
ny_fields = {
    "sofr": ["percentPercentile1", "percentPercentile99"],
    "fed": [
        "percentPercentile1",
        "percentPercentile25",
        "percentPercentile75",
        "percentPercentile99",
        "volumeInBillions",
    ],
    "rrp": [
        "totalAmtSubmitted",
        "totalAmtAccepted",
        "participatingCounterparties",
        "rate",
        "offeringRate",
        "totalCounterparties",
    ],
}
coin_fields = [
    "PriceUSD",
    "CapMrktCurUSD",
    "CapMVRVCur",
    "CapRealUSD",
    "SplyCur",
    "IssTotNtv",
    "IssTotUSD",
    "FeeTotNtv",
    "FeeTotUSD",
    "RevUSD",
    "RevNtv",
    "HashRate",
    "DiffMean",
    "AdrActCnt",
    "TxCnt",
    "TxTfrValAdjUSD",
    "FlowInExUSD",
    "FlowOutExUSD",
    "SplyInProfitPct",
    "SOPR",
    "NUPL",
    "ReferenceRateUSD",
    "SplyAct1yr",
    "SplyAct30d",
    "SplyAct90d",
    "SplyAct180d",
    "FeeMeanNtv",
    "TxTfrValNtv",
    "TxTfrCnt",
    "BlkCnt",
    "BlkSizeByte",
    "HashRate30d",
    "PriceUSDOpen",
    "PriceUSDHigh",
    "PriceUSDLow",
    "VolumeUSD",
]
units = {
    "unemp": "%",
    "wage": "USD/h",
    "hours": "h",
    "m2": "USD bn",
    "fed": "%",
    "rrp": "USD bn",
    "tga": "USD bn",
    "fdLoans": "USD bn",
    "fdCRE": "%",
    "pce": "% YoY",
    "profits": "% YoY",
    "adjusted": "USD bn SAAR",
    "cotGap": "rank points",
    "positioning": "points",
    "fear": "points",
    "fdStress": "points",
    "ratio": "x",
    "btc": "USD",
    "ma200": "USD",
    "realized": "USD",
    "drawdown": "%",
    "mvrv": "z",
    "ratevol": "bp annualized",
    "rateBasket": "bp annualized",
    "curve": "pp",
    "be5": "pp",
    "be10": "pp",
    "claims4": "claims",
    "continued4": "claims",
    "tga4": "USD bn",
    "funding": "bp",
    "dispersion": "bp",
    "m2Real": "USD bn at PCE base",
    "payGain": "thousand jobs",
    "payMomentum": "thousand jobs",
    "posNet": "markets (net count)",
    "posExtremes": "markets (net count)",
    "u3mean": "%",
    "fdGrowth": "% YoY",
    "adjustedGrowth": "% YoY",
}


def properties(k):
    if k in s.DEFINITIONS:
        d = s.DEFINITIONS[k]
        return d["freq"], units.get(k, d["unit"])
    if k in s.COT_IDS:
        return "W", units.get(k, "pp" if k in positioning.SECTORS else "%")
    if k in s.COIN_IDS:
        return "W" if k == "ma200" else "D", units[k]
    if k in s.DERIVED:
        return properties(s.DERIVED[k][0])[0], units.get(
            k, "pp" if k.startswith("u3") or k == "m2Accel" else "%"
        )
    return "D", units[k]


def job_for(url):
    if url.startswith(s.GPO):
        return next(
            k for k, (page, _) in s.TABLES.items() if url.endswith(f"Pg{page}.xls")
        )
    if url.startswith(s.UST):
        return "real" if "real_yield" in url else "nominal"
    if url in s.NIPA.values():
        return next(k for k, v in s.NIPA.items() if url == v)
    if url.startswith(s.CFTC):
        return "cot"
    if url.startswith(s.COMMUNITY):
        return "cmapi"
    if url == s.ARCHIVE:
        return "coin"
    for job, path in zip(("fed", "rrp", "sofr"), s.NY_PATHS):
        if url.startswith(s.NY + path):
            return job
    for job, urls in s.calendar_urls(today).items():
        if url in urls:
            return job
    if url == s.RELEASE:
        return "dolPDF"
    if job := s.direct_job(url):
        return job
    raise PermissionError


def additional(group, samples):
    from defusedxml.ElementTree import fromstring

    if group in curve_fields:
        fields = curve_fields[group]
        allrows = [
            {c.tag.split("}")[-1]: c.text for c in node}
            for block in samples
            for node in fromstring(block).findall(".//{*}properties")
        ]
        for f in fields:
            metric(
                f,
                [(r["NEW_DATE"][:10], r.get(f)) for r in allrows],
                "B",
                "% p.a.",
                (-10, 40),
                group,
            )
    elif group in nipa_fields:
        data = defaultdict(list)
        for row in csv.reader(io.StringIO(samples[0])):
            if row and row[0] in nipa_fields[group]:
                code, p, val = row
                month = (int(p[5:]) - 1) * (3 if group == "quarterly" else 1) + 1
                data[code].append((f"{p[:4]}-{month:02d}-01", val.replace(",", "")))
        for f, u in nipa_fields[group].items():
            metric(f, data[f], "Q" if group == "quarterly" else "M", u, group=group)
    elif group in ny_fields:
        repo = group == "rrp"
        rows = []
        for block in samples:
            data = json.loads(block)
            if repo:
                rows.extend(
                    r
                    for r in data["repo"]["operations"]
                    if r["term"] == "Overnight"
                    and r["operationType"] == "Reverse Repo"
                    and r["auctionStatus"] == "Results"
                )
            else:
                rows.extend(data["refRates"])
        for f in ny_fields[group]:
            unit = {
                "volumeInBillions": "USD bn",
                "totalAmtAccepted": "USD",
                "totalAmtSubmitted": "USD",
                "participatingCounterparties": "institutions",
                "totalCounterparties": "institutions",
            }.get(f, "% p.a.")
            metric(
                group + "_" + f,
                [
                    (r["operationDate" if repo else "effectiveDate"], r.get(f))
                    for r in rows
                ],
                "B",
                unit,
                (-10, 100) if unit == "% p.a." else (0, 1e15),
                group,
            )
    elif group == "cot":
        rows = json.loads(samples[0])
        if len(rows) >= 50000:
            raise ValueError
        for code in codes:
            sub = [r for r in rows if r["cftc_contract_market_code"] == code]
            for f in tff_fields:
                excess = sum(
                    int(r[f]) > int(r["open_interest_all"]) for r in sub if r.get(f)
                )
                metric(
                    code + "_" + f,
                    [(r["report_date_as_yyyy_mm_dd"][:10], r.get(f)) for r in sub],
                    "W",
                    "contracts",
                    (0, 1e10),
                    group,
                    aboveOI=excess,
                )
    elif group in ("coin", "cmapi"):
        archive = group == "coin"
        rows = (
            list(csv.DictReader(io.StringIO(samples[0])))
            if archive
            else [
                r
                for sample in samples
                for r in json.loads(sample)["data"]
                if r["asset"] == "btc"
            ]
        )
        for f in coin_fields if archive else coin_fields[:3]:
            unit = {
                "BlkSizeByte": "bytes",
                "BlkCnt": "blocks",
                "TxTfrCnt": "transfers",
                "HashRate30d": "TH/s",
                "PriceUSD": "USD/BTC",
                "CapMVRVCur": "x",
                "SplyCur": "BTC",
                "HashRate": "TH/s",
                "DiffMean": "ratio",
                "AdrActCnt": "addresses",
                "TxCnt": "transactions",
                "SplyInProfitPct": "%",
                "SOPR": "x",
                "NUPL": "ratio",
                "ReferenceRateUSD": "USD/BTC",
            }.get(f, "BTC" if f.endswith("Ntv") or f.startswith("SplyAct") else "USD")
            metric(
                group + "_" + f,
                [
                    (r["time"][:10], r.get(f))
                    for r in rows
                    if r["time"][:10] < str(today)
                ],
                "D",
                unit,
                (-1e9 if f == "NUPL" else 0, 1e21),
                group,
            )


def collect():
    original = build.fetch
    samples = defaultdict(list)
    issues = defaultdict(dict)
    changes = defaultdict(int)
    parse = economic_tables.parse

    def track(sheet, job, issue, day):
        rows = parse(sheet, job, issue, day)
        for d, row in rows.items():
            for k, v in row.items():
                if d in issues[k] and issues[k][d] != v:
                    changes[k] += 1
                issues[k][d] = v
        return rows

    def load(url):
        job = job_for(url)
        if job == "cot":
            q = dict(up.parse_qsl(up.urlsplit(url).query))
            q.pop("$select")
            q["$limit"] = 50000
            q["$where"] = q["$where"].split(" AND ")[0]
            url = s.CFTC + "?" + up.urlencode(q)
        start = time.monotonic()
        try:
            body = original(url)
        except Exception as e:
            log_request(
                job, getattr(e, "code", type(e).__name__), 0, time.monotonic() - start
            )
            raise
        log_request(
            job,
            200,
            len(body if isinstance(body, bytes) else body.encode()),
            time.monotonic() - start,
        )
        if job in (*curve_fields, *nipa_fields, *ny_fields, "cot", "coin", "cmapi"):
            samples[job].append(body)
        if job == "cot":
            start = str(today - build.timedelta(weeks=600))
            return json.dumps(
                [
                    r
                    for r in json.loads(body)
                    if r["report_date_as_yyyy_mm_dd"][:10] >= start
                ]
            )
        return body

    with (
        patch.object(build, "fetch", load),
        patch.object(economic_tables, "parse", track),
    ):
        data = build.collect()
    for k, job in s.ORIGINS.items():
        f, u = properties(k)
        if f == "D" and k not in s.COIN_IDS:
            f = "B"
        rows = data["series"].get(k, [])
        extra = {}
        if k in issues:
            extra["revisions"] = changes[k]
        if rows and rows[-1].get("published"):
            extra["pub"] = str(datetime.fromisoformat(rows[-1]["published"]).date())
        metric(k, [(r["date"], r["value"]) for r in rows], f, u, group=job, **extra)
    for job, blocks in samples.items():
        try:
            additional(job, blocks)
        except Exception as e:  # noqa: BLE001 - isolate heterogeneous parser failures
            from metrics import requests

            requests[job]["error"] = type(e).__name__
    for job, r in economic_calendar.collect(load, datetime.now(UTC)).items():
        for code in s.CALENDAR_TYPES[job]:
            stamps = sorted(v[:10] for c, v in r["events"] if c == code)
            row = {
                "g": job,
                "n": len(stamps),
                "f": "E",
                "u": "release",
                "state": r["state"],
            }
            if stamps:
                row.update(
                    first=stamps[0], last=stamps[-1], dup=len(stamps) - len(set(stamps))
                )
            results["calendar_" + code] = row
