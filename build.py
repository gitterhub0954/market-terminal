"""Static site from direct, allowlisted feeds only."""

import base64
import hashlib
import re
from copy import deepcopy
import csv
import io
import json
import math
import os
import shutil
import time
import urllib.parse
import urllib.request
from bisect import bisect_right
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise
from pathlib import Path
from statistics import stdev
from urllib.error import HTTPError

import economy
import economic_tables
import economic_calendar
import feeds
import analytics
import positioning
import sources as registry

TODAY = datetime.now(UTC).date()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        if (
            args
            and getattr(args[0], "full_url", "").startswith(registry.GPO)
            and args[2] == 302
        ):
            raise economic_tables.NotReleased()
        raise PermissionError("Unreviewed redirect")


blocked = set()


def fetch(url):
    registry.authorize(url)
    host = urllib.parse.urlsplit(url).netloc
    for attempt in range(2):
        if host in blocked:
            raise OSError("Throttled")
        time.sleep(
            1.05
            if host in ("markets.newyorkfed.org", "www.fdic.gov", "www.govinfo.gov")
            else 0.75
        )
        try:
            with urllib.request.build_opener(NoRedirect).open(
                url,
                data=urllib.parse.urlencode(
                    dict(
                        level="us",
                        strtdate="2000",
                        enddate=str(TODAY.year),
                        final_yr=str(TODAY.year + 1),
                        filetype="xml",
                        submit="Submit",
                    )
                ).encode()
                if url == registry.ETA
                else None,
                timeout=40,
            ) as response:
                if url.endswith((".xlsx", ".pdf", ".xls")):
                    return response.read()
                return response.read().decode("utf-8")
        except HTTPError as e:
            if e.code == 429:
                blocked.add(host)
            if e.code < 500 or attempt:
                raise
        except (PermissionError, ValueError, economic_tables.NotReleased):
            raise
        except OSError:
            if attempt:
                raise
        time.sleep(2)


def number(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (ValueError, TypeError):
        return None


def day(value):
    try:
        d = date.fromisoformat(value)
        if d <= TODAY and d.isoformat() == value:
            return d
    except (ValueError, TypeError):
        pass


def point(d, v):
    return {"date": d.isoformat(), "value": v}


def liquidity(assets, treasury, repo):
    """Legacy regression only. Never used with DTS. See economy.net_liquidity."""

    def lookup(rows):
        dates = [date.fromisoformat(x["date"]) for x in rows]

        def at(d):
            i = bisect_right(dates, d) - 1
            if i >= 0 and (d - dates[i]).days < 7:
                return rows[i]["value"]

        return at

    tga, rrp = lookup(treasury), lookup(repo)
    result = []
    for row in assets:
        d = date.fromisoformat(row["date"])
        t, r = tga(d), rrp(d)
        if t is not None and r is not None:
            result.append(point(d, row["value"] - (t + r) / 1000))
    return result


def rate_vol(rows):
    # 20 consecutive trading-day changes, percentage points to basis points.
    changes, result = [], []
    for prev, row in pairwise(rows):
        d = date.fromisoformat(row["date"])
        if (d - date.fromisoformat(prev["date"])).days > 5:
            changes.clear()
            continue
        changes.append((row["value"] - prev["value"]) * 100)
        if len(changes) >= 20:
            result.append(point(d, stdev(changes[-20:]) * math.sqrt(252)))
    return result


def bitcoin(records):
    """Use complete UTC days. Z denominator is expanding population SD."""
    data = {}
    for row in records:
        d = day(str(row.get("time", ""))[:10])
        price = number(row.get("PriceUSD"))
        if d and d < TODAY and price and price > 0:
            data[d] = (
                price,
                number(row.get("CapMVRVCur")),
                number(row.get("CapMrktCurUSD")),
            )
    out = {k: [] for k in ("btc", "drawdown", "ma200", "ratio", "realized", "mvrv")}
    high = mean = m2 = n = 0
    sundays = []
    for d, (price, ratio, cap) in sorted(data.items()):
        high = max(high, price)
        out["btc"].append(point(d, price))
        out["drawdown"].append(point(d, 100 * (price / high - 1)))
        if d.weekday() == 6:
            sundays.append(price)
            if len(sundays) >= 200 and d - timedelta(weeks=199) in data:
                window = [data.get(d - timedelta(weeks=i)) for i in range(200)]
                if all(window):
                    out["ma200"].append(point(d, sum(x[0] for x in window) / 200))
        if cap and cap > 0:
            n += 1
            delta = cap - mean
            mean += delta / n
            m2 += delta * (cap - mean)
        if ratio and ratio > 0:
            out["ratio"].append(point(d, ratio))
            out["realized"].append(point(d, price / ratio))
            if cap and cap > 0 and n >= 365 and m2 > 0:
                out["mvrv"].append(point(d, (cap - cap / ratio) / math.sqrt(m2 / n)))
    return out


def aligned(inputs, transform):
    """Match actual observation dates only, with no interpolation."""
    maps = [{x["date"]: x["value"] for x in rows} for rows in inputs]
    common = set.intersection(*(set(m) for m in maps))
    return [
        {"date": d, "value": transform(*(m[d] for m in maps))} for d in sorted(common)
    ]


def rate_basket(curves):
    # Compute volatility on the same yield dates for every tenor.
    common = aligned(curves, lambda *xs: xs)
    vols = [
        rate_vol([dict(date=x["date"], value=x["value"][i]) for x in common])
        for i in range(len(curves))
    ]
    return aligned(vols, lambda *xs: sum(xs) / len(xs))


def now():
    return datetime.now(UTC).isoformat(timespec="seconds")


def coin_extension(records):
    latest = max(
        d for r in records if (d := day(r["time"][:10])) and number(r.get("PriceUSD"))
    )
    extra = []
    while latest < TODAY - timedelta(days=1):
        end = min(TODAY, latest + timedelta(days=999))
        query = urllib.parse.urlencode(
            dict(
                assets="btc",
                metrics="PriceUSD,CapMrktCurUSD,CapMVRVCur",
                frequency="1d",
                page_size=1000,
                start_time=latest + timedelta(days=1),
                end_time=end,
            )
        )
        block = json.loads(fetch(registry.COMMUNITY + "?" + query))["data"]
        if not block or any(
            r["asset"] != "btc" or not day(r["time"][:10]) for r in block
        ):
            raise ValueError("Invalid BTC extension")
        extra.extend(
            r
            for r in block
            if latest < day(r["time"][:10]) <= end and day(r["time"][:10]) < TODAY
        )
        latest = end
    return extra


def price_days(rows):
    # The archive includes a trailing metric-only day. Reject duplicates
    # within each response before joining disjoint completed price dates.
    dates = [r["time"][:10] for r in rows]
    if len(set(dates)) != len(dates) or any(not day(d) for d in dates):
        raise ValueError("Invalid or duplicate BTC date")
    return [
        r
        for r in rows
        if day(r["time"][:10]) < TODAY and (number(r.get("PriceUSD")) or 0) > 0
    ]


def coin_data():
    rows = price_days(list(csv.DictReader(io.StringIO(fetch(registry.ARCHIVE)))))
    extension = price_days(coin_extension(rows))
    return bitcoin(rows + extension)


def secured():
    out = {k: [] for k in registry.JOBS["sofr"]}
    end = TODAY
    for _ in range(6):
        start = end - timedelta(days=364)
        query = urllib.parse.urlencode(dict(startDate=start, endDate=end))
        raw = json.loads(fetch(registry.NY + registry.NY_PATHS[2] + "?" + query))
        part = secured_batch(raw["refRates"], start, end)
        for k, rows in part.items():
            out[k][0:0] = rows
        end = start - timedelta(days=1)
    return {k: rows for k, rows in out.items() if rows}


def secured_batch(batch, start, end):
    fields = dict(
        sofr="percentRate",
        sofr25="percentPercentile25",
        sofr75="percentPercentile75",
        sofrVolume="volumeInBillions",
    )
    out = {k: [] for k in fields}
    for r in batch:
        d = day(r["effectiveDate"])
        if r["type"] != "SOFR" or not d or not start <= d <= end or d >= TODAY:
            raise ValueError("Invalid secured rate date or type")
        for k, field in fields.items():
            v = r.get(field)
            if k != "sofr" and v in (None, "NA"):
                continue
            if type(v) not in (int, float):
                raise ValueError("Invalid SOFR field")
            if (k == "sofr25" and v > r["percentRate"]) or (
                k == "sofr75" and v < r["percentRate"]
            ):
                raise ValueError("Inconsistent SOFR distribution")
            out[k].append(point(d, v))
    for k, rows in out.items():
        rows.sort(key=lambda r: r["date"])
        if rows or k == "sofr":
            analytics.validate(
                rows,
                TODAY,
                200 if k == "sofr" else 1,
                (1, 20000) if k == "sofrVolume" else (-10, 100),
            )
    return out


def ny_series(name):
    repo = name == "rrp"
    result = []
    end = TODAY
    for _ in range(6):
        start = end - timedelta(days=364)
        params = dict(startDate=start, endDate=end)
        if repo:
            params.update(operationTypes="Reverse Repo", term="overnight")
        data = json.loads(
            fetch(
                registry.NY
                + registry.NY_PATHS[int(repo)]
                + "?"
                + urllib.parse.urlencode(params)
            )
        )
        batch = []
        for row in data["repo"]["operations"] if repo else data["refRates"]:
            if repo:
                if row["operationType"] == "Repo" or row["term"] != "Overnight":
                    continue
                if (
                    row["operationType"],
                    row["operationMethod"],
                    row["auctionStatus"],
                ) != ("Reverse Repo", "Fixed Rate", "Results"):
                    raise ValueError("Unexpected operation")
                d = day(row["operationDate"])
                value = row["totalAmtAccepted"] / 1e9
            else:
                if row["type"] != "EFFR":
                    raise ValueError("Not EFFR")
                d = day(row["effectiveDate"])
                value = row["percentRate"]
            if not d or not start <= d <= end or (not repo and d >= TODAY):
                raise ValueError("Invalid NY date")
            batch.append(point(d, value))
        if repo:
            from collections import Counter

            counts = Counter(r["date"] for r in batch)
            ambiguous = {d for d, n in counts.items() if n > 1}
            if ambiguous:
                print(
                    "::warning::Excluded multiple ON RRP operations "
                    + str(sorted(ambiguous))[:300]
                )
                batch = [r for r in batch if r["date"] not in ambiguous]
        result.extend(
            analytics.validate(
                sorted(batch, key=lambda r: r["date"]),
                TODAY,
                200,
                (0, 10000) if repo else (-10, 100),
            )
        )
        end = start - timedelta(days=1)
    return sorted(result, key=lambda r: r["date"])


def treasury_year(text, job, year):
    from defusedxml.ElementTree import fromstring, ParseError

    try:
        feed = fromstring(text)
    except ParseError as error:
        raise ValueError("Invalid Treasury XML") from error
    if (
        feed.tag != "{http://www.w3.org/2005/Atom}feed"
        or feed.find("{*}link[@rel='next']") is not None
    ):
        raise ValueError("Unexpected or partial feed")
    columns = registry.CURVES[job]
    result = {i: [] for i in columns}
    seen = set()
    for entry in feed.findall("{*}entry"):
        fields = entry.find("{*}content/{*}properties")
        if fields is None:
            raise ValueError("Missing Treasury fields")
        row = {f.tag.split("}")[-1]: f.text for f in fields}
        d = day(row["NEW_DATE"][:10])
        if len(row) != len(fields) or not d or d.year != year or d in seen:
            raise ValueError("Invalid Treasury date or duplicate")
        seen.add(d)
        for k, code in columns.items():
            if row[code] is None:
                continue
            v = number(row[code])
            if v is None or not -10 <= v <= 40:
                raise ValueError("Invalid Treasury rate")
            result[k].append(point(d, v))
    return {
        i: analytics.validate(sorted(rows, key=lambda r: r["date"]), TODAY)
        for i, rows in result.items()
    }


def treasury(job):
    result = {i: [] for i in registry.CURVES[job]}
    for year in range(TODAY.year - 6, TODAY.year + 1):
        batch = treasury_year(fetch(registry.curve_url(job, year)), job, year)
        for i, rows in batch.items():
            if year < TODAY.year and len(rows) < 230:
                raise ValueError("Incomplete Treasury year")
            result[i].extend(rows)
    return result


def nipa(job):
    monthly = job == "monthly"
    rows = csv.reader(io.StringIO(fetch(registry.NIPA[job])))
    if next(rows, None) != ["%SeriesCode", "Period", "Value"]:
        raise ValueError("Wrong NIPA format")
    names = {registry.DEFINITIONS[i]["code"]: i for i in registry.JOBS[job]}
    out = {i: [] for i in names.values()}
    for row in rows:
        if not row or row[0] not in names:
            continue
        code, period, raw = row
        year = int(period[:4])
        if year < TODAY.year - 12:
            continue
        n = int(period[5:])
        if period != (f"{year}M{n:02}" if monthly else f"{year}Q{n}") or not 1 <= n <= (
            12 if monthly else 4
        ):
            raise ValueError("Invalid period")
        d = date(year, n if monthly else 3 * n - 2, 1)
        if (
            d.replace(month=d.month + (1 if monthly else 3))
            if d.month < (12 if monthly else 10)
            else date(year + 1, 1, 1)
        ) > TODAY:
            raise ValueError("Unfinished period")
        if raw in ("", "---", "..."):
            continue
        if not re.fullmatch(r"-?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?", raw):
            raise ValueError("Invalid NIPA value")
        i = names[code]
        out[i].append(
            point(d, float(raw.replace(",", "")) * registry.DEFINITIONS[i]["factor"])
        )
    if monthly and not out["pceAll"]:
        del out["pceAll"]
    for i, values in out.items():
        analytics.validate(values, TODAY, 40, (10, 500) if monthly else (-20000, 20000))
        if i not in ("adjusted", "pceAll"):
            out[i] = analytics.annual_change(values)
    return out


def permissions():
    return dict(
        schema="direct-v1",
        sources=deepcopy(registry.POLICY),
        ids=deepcopy(registry.SOURCES),
        definitions=deepcopy(registry.DEFINITIONS),
        release=dict(
            run=int(os.getenv("GITHUB_RUN_ID", "0")),
            attempt=int(os.getenv("GITHUB_RUN_ATTEMPT", "0")),
        ),
        models=deepcopy(registry.MODELS),
        version=registry.VERSION,
        browser=deepcopy(registry.BROWSER),
    )


def calculate(name, series):
    inputs = [series[k] for k in registry.DERIVED[name]]
    if name in registry.MACRO:
        return economy.macro(name, inputs, TODAY)
    if name == "fdStress":
        return economy.structural(*inputs, TODAY)
    if name in ("claims4", "continued4"):
        return economy.weekly_average(*inputs, TODAY)
    if name == "tga4":
        return economy.four_weeks(*inputs, TODAY)
    if name == "fdGrowth":
        return analytics.annual_change(*inputs)
    if name == "fear":
        return analytics.fear(*inputs)
    if name == "adjustedGrowth":
        return analytics.annual_change(*inputs)
    if name == "ratevol":
        return rate_vol(*inputs)
    if name == "rateBasket":
        return rate_basket(inputs)
    if name in ("be5", "be10", "curve"):
        return aligned(inputs, lambda a, b: a - b)
    raise PermissionError("Unknown calculation")


def collect():
    series, attempts = {}, {}

    def load(job):
        if job in registry.TABLES:
            return economic_tables.series(fetch, job, TODAY)
        if job == "sofr":
            return secured()
        if job == "dts":
            return {
                "tga": [
                    r
                    for band in registry.CASH
                    for r in economy.treasury_balance(
                        json.loads(fetch(registry.cash_url(band[0]))), *band, TODAY
                    )
                ]
            }
        if job == "eta":
            return feeds.claims(fetch, TODAY)
        if job == "qbp":
            return feeds.qbp(fetch, TODAY)
        if job == "failures":
            return {
                "fdFail": feeds.failures(json.loads(fetch(registry.FAILURES)), TODAY)
            }
        if job in registry.CURVES:
            return treasury(job)
        if job in registry.NIPA:
            return nipa(job)
        if job in ("fed", "rrp"):
            return {job: ny_series(job)}
        if job == "coin":
            return coin_data()
        if job == "cot":
            return positioning.calculate(
                json.loads(fetch(positioning.query(TODAY))), TODAY
            )
        raise PermissionError("Unknown job")

    for job, ids in registry.JOBS.items():
        if not all(registry.permitted(k) for k in ids):
            continue
        info = attempts[job] = dict(
            ids=list(ids), attempt=now(), success=None, error=None
        )
        try:
            output = load(job)
            if set(output) - set(ids) or not output:
                raise ValueError("Unknown series")
            for k, values in output.items():
                analytics.validate(
                    values, TODAY, 2, (0.000001, 1e10) if k == "btc" else (-1e12, 1e12)
                )
            series.update(output)
            info["success"] = now()
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            AttributeError,
            ArithmeticError,
            csv.Error,
        ) as e:
            info["error"] = type(e).__name__
            print(
                "::warning::"
                + job
                + " "
                + info["error"]
                + " "
                + str(getattr(e, "code", ""))
            )
    for name, inputs in registry.DERIVED.items():
        if registry.permitted(name) and all(k in series for k in inputs):
            values = calculate(name, series)
            if values:
                series[name] = analytics.validate(values, TODAY)
    return dict(
        updated=now(),
        series=series,
        attempts=attempts,
        origins={i: registry.ORIGINS[i] for i in series},
        errors=[k for k, v in attempts.items() if v["error"]],
        **permissions(),
    )


def report(data):
    print("::notice::" + registry.NY_NOTICE)
    print(
        "::notice::CEA / JEC Economic Indicators via GPO · BLS, Board of Governors. BEA NIPA. Eigene Berechnungen."
    )
    print(
        "::notice::Macro "
        + " | ".join(
            f"{k} {len(v)} {v[0]['date']} {v[-1]['date']} {v[-1]['value']:.5f}"
            for k, v in data["series"].items()
            if k in registry.MACRO
            or k == "pceAll"
            or registry.ORIGINS[k] in (*registry.TABLES, "sofr")
        )
    )
    print(
        "::notice::Official observations "
        + " | ".join(
            f"{k} {len(v)} {v[0]['date']} {v[-1]['date']} {v[-1]['value']:.5f}"
            for k, v in data["series"].items()
            if k.startswith("fd")
            or k
            in (
                "tga",
                "tga4",
                "claims",
                "claims4",
                "continued",
                "continued4",
                "fed",
                "rrp",
            )
        )
    )
    lines = [
        f"{k} {len(rows)} {rows[0]['date']} {rows[-1]['date']}"
        for k, rows in data["series"].items()
    ]
    print(
        "::notice::Registered series "
        + str(len(lines))
        + " / failures "
        + str(data["errors"])
    )
    print("::notice::Series n first last | " + " | ".join(lines))


ASSETS = (
    "index.html",
    "model.js",
    "indicators.js",
    "providers.js",
    "quality.js",
    "strategy.js",
    "calendar.js",
    "app.js",
    "style.css",
    "proxy.js",
    "composite.js",
    "local.html",
    "local.js",
)


def version_assets(html, site):
    """Fingerprint the exact published bytes, including local CSV page assets."""
    def reference(match):
        attr, name = match.groups()
        if name not in ASSETS:
            raise PermissionError("Unknown asset")
        digest = hashlib.sha256((site / name).read_bytes()).digest()
        integrity = base64.b64encode(digest).decode("ascii")
        return f'{attr}="{name}?v={digest.hex()[:20]}" integrity="sha256-{integrity}"'

    return re.sub(r'(src|href)="([^"]+\.(?:js|css))"', reference, html)


def write_site(data, site=Path("_site_direct")):
    if set(data) - {"calendar"} != {
        "series",
        "attempts",
        "origins",
        "updated",
        "errors",
        *permissions(),
    }:
        raise ValueError("Unregistered payload")
    if any(data[k] != v for k, v in permissions().items()):
        raise PermissionError("Registry changed")
    if set(data["series"]) != set(data["origins"]):
        raise PermissionError("Origin mismatch")
    if data["errors"] != [k for k, a in data["attempts"].items() if a["error"]]:
        raise PermissionError("Invalid diagnostics")
    if "calendar" in data:
        economic_calendar.validate(data["calendar"], datetime.fromisoformat(data["updated"]))
    else:
        datetime.fromisoformat(data["updated"])
    for job, info in data["attempts"].items():
        if (
            job not in registry.JOBS
            or set(info) != {"ids", "success", "error", "attempt"}
            or info["ids"] != registry.JOBS[job]
            or not all(registry.permitted(i) for i in info["ids"])
            or bool(info["success"]) == bool(info["error"])
        ):
            raise PermissionError("Unexpected job")
        datetime.fromisoformat(info["attempt"])
        if info["success"]:
            datetime.fromisoformat(info["success"])
        elif not re.fullmatch("[A-Za-z]+", info["error"]):
            raise PermissionError("Invalid job error")
    for k, rows in data["series"].items():
        origin = data["origins"][k]
        if not registry.permitted(k) or origin != registry.ORIGINS[k]:
            raise PermissionError("Series blocked")
        if origin == "derived":
            if not all(
                i in data["series"] for i in registry.DERIVED[k]
            ) or rows != calculate(k, data["series"]):
                raise PermissionError("Invalid derivation")
        elif not data["attempts"].get(origin, {}).get("success"):
            raise PermissionError("Missing receipt")
        analytics.validate(rows, TODAY)
        extra = {
            "cotGap": {"managers", "small", "funds"},
            "positioning": {"parts", "managers", "small", "vix"},
            "fdStress": {"ranks", "parts", "readings", "available"},
            "fear": {"ranks", "parts", "readings", "available"},
        }
        keys = {"date", "value"} | extra.get(k, set())
        if origin in registry.TABLES:
            keys.add("issue")
            for row in rows:
                issue = date.fromisoformat(row["issue"] + "-01")
                if not day(row["date"]) <= issue < TODAY.replace(day=1) or not row[
                    "date"
                ].endswith("-01"):
                    raise PermissionError("Invalid edition")
        if origin == "eta" and "published" in rows[-1]:
            end = rows[-1]
            pub = day(end["published"])
            if not pub or not 1 <= (pub - day(end["date"])).days <= 14:
                raise PermissionError("Invalid weekly publication")
            end = {key: end[key] for key in end if key != "published"}
            rows = [*rows[:-1], end]
        if any(set(r) != keys for r in rows):
            raise PermissionError("Unregistered field")
        for r in rows:
            for field in extra.get(k, ()):
                v = r[field]
                if field == "available":
                    if v is not None:
                        raise PermissionError("Unverified vintage")
                    continue
                size = {
                    "parts": 3 if k == "positioning" else 2,
                    "ranks": 2,
                    "readings": 2,
                }.get(field)
                values = v if size else [v]
                if (
                    not isinstance(values, list)
                    or len(values) != (size or 1)
                    or not all(
                        type(x) in (float, int) and math.isfinite(x) for x in values
                    )
                ):
                    raise PermissionError("Unexpected detail")
    if site.is_symlink():
        raise PermissionError("Unexpected public directory")
    site.mkdir(exist_ok=True)
    if any(
        p.is_symlink() or p.name not in (*ASSETS, "direct-v1.json")
        for p in site.iterdir()
    ):
        raise PermissionError("Unexpected public file")
    for name in ASSETS:
        text = Path(name).read_text().lower()
        if any(token in text for token in registry.DENIED_ASSET_TOKENS):
            raise PermissionError("Blocked static reference")
    for name in ASSETS:
        if not name.endswith(".html"):
            shutil.copyfile(name, site / name)
    for name in ("index.html", "local.html"):
        (site / name).write_text(version_assets(Path(name).read_text(), site))
    payload = json.dumps(
        data, allow_nan=False, separators=(",", ":"), ensure_ascii=False
    )
    (site / "direct-v1.json").write_text(payload)
    print(
        "::notice::Site bytes "
        + str(sum(p.stat().st_size for p in site.iterdir()))
        + " / direct-v1.json "
        + str((site / "direct-v1.json").stat().st_size)
    )


def build():
    start = time.monotonic()
    data = collect()
    if not data["series"]:
        raise SystemExit("No usable direct data")
    data["calendar"] = economic_calendar.collect(fetch, datetime.fromisoformat(data["updated"]))
    write_site(data)
    report(data)
    print(f"::notice::Build seconds {time.monotonic() - start:.1f}")


if __name__ == "__main__":
    build()
