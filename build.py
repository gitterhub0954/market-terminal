"""Generate the static site. Only the FRED step needs a secret."""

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
from statistics import StatisticsError, correlation, stdev
from urllib.error import HTTPError

import analytics
import positioning
import sources as registry

# Historical definitions used in offline unit tests. Network access is separate.
FRED = {k: (r["code"], r["factor"]) for k, r in registry.FED.items()}
FRED["rrp"] = ("RRPONTSYD", 1)
TODAY = datetime.now(UTC).date()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise PermissionError("Unreviewed redirect")


blocked = set()


def fetch(url):
    registry.authorize(url)
    host = urllib.parse.urlsplit(url).netloc
    for attempt in range(2):
        if host in blocked:
            raise OSError("Throttled")
        time.sleep(1.05 if host == "markets.newyorkfed.org" else 0.75)
        try:
            with urllib.request.build_opener(NoRedirect).open(
                url, timeout=30
            ) as response:
                return response.read().decode("utf-8")
        except HTTPError as e:
            if e.code == 429:
                blocked.add(host)
            if e.code < 500 or attempt:
                raise
        except (PermissionError, ValueError):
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


def fred(name, key):
    sid, factor = FRED[name]
    query = urllib.parse.urlencode(
        dict(
            series_id=sid,
            api_key=key,
            file_type="json",
            observation_start=(
                TODAY - timedelta(days=3653 if name == "profits" else 2200)
            ).isoformat(),
            units="pc1" if name in ("pce", "profits") else "lin",
        )
    )
    data = json.loads(
        fetch("https://api.stlouisfed.org/fred/series/observations?" + query)
    )
    if data.get("count", len(data["observations"])) != len(data["observations"]):
        raise ValueError("Truncated response")
    if "units" in data and data["units"] != (
        "pc1" if name in ("pce", "profits") else "lin"
    ):
        raise ValueError("Unexpected transformation")
    rows = {}
    for row in data["observations"]:
        d, v = day(row["date"]), number(row["value"])
        if d and v is not None:
            if d in rows:
                raise ValueError("Duplicate observation")
            rows[d] = v * factor
        elif "count" in data and (not d or row["value"] != "."):
            raise ValueError("Invalid data")
    if len(rows) < 30:
        raise ValueError("Insufficient history")
    return [point(d, rows[d]) for d in sorted(rows)]


def liquidity(assets, treasury, repo):
    """Align backward only, rejecting missing weeks. Output in trillion USD."""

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


def metadata(name, key):
    entry = registry.FED[name]
    query = urllib.parse.urlencode(
        dict(series_id=entry["code"], api_key=key, file_type="json")
    )
    (row,) = json.loads(fetch(registry.FRED + "?" + query))["seriess"]
    if (row["id"], row["frequency_short"], row["units"]) != (
        entry["code"],
        entry["freq"],
        entry["unit"],
    ):
        raise ValueError("Unexpected definition")
    if "copyright" in row.get("notes", "").lower():
        raise PermissionError("Terms require review")
    return row["title"]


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
            if not d or not start <= d <= end:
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


def permissions():
    return dict(
        sources=registry.POLICY,
        ids=registry.SOURCES,
        definitions=registry.FED,
        release=dict(
            run=int(os.getenv("GITHUB_RUN_ID", "0")),
            attempt=int(os.getenv("GITHUB_RUN_ATTEMPT", "0")),
        ),
        models=registry.MODELS,
        version=registry.VERSION,
        browser=registry.BROWSER,
    )


def collect(key, cache=None):
    import fundamentals

    series, attempts, vintages = {}, {}, {}
    cache = {} if cache is None else cache

    def request(job, ids, loader, hours=0):
        if not all(registry.permitted(k) for k in ids):
            return
        old = cache.get(job, {})
        info = attempts[job] = dict(
            ids=list(ids), attempt=now(), success=old.get("success"), error=None
        )
        try:
            if (
                hours
                and old.get("success")
                and old.get("rows")
                and timedelta(0)
                <= datetime.now(UTC) - datetime.fromisoformat(old["success"])
                < timedelta(hours=hours)
            ):
                rows = old["rows"]
                info.update(attempt=old["attempt"], cached=True)
            else:
                rows = loader()
            output = {}
            if job in registry.VINTAGES:
                if not rows or any(
                    not day(r["validFrom"]) or not day(r["date"]) for r in rows
                ):
                    raise ValueError("Invalid editions")
                analytics.first_editions(rows)
                current = {
                    r["date"]: r
                    for r in rows
                    if r["validTo"]
                    >= str(TODAY if not info.get("cached") else old["success"][:10])
                }
                output[job] = [current[d] for d in sorted(current)]
            else:
                output = rows
            if set(output) - set(ids) or not output:
                raise ValueError("Unknown series")
            for k, values in output.items():
                bounds = {
                    "tight": (-100, 100),
                    "late": (0, 100),
                    "unemp": (0, 100),
                    "btc": (0.000001, 1e10),
                }
                analytics.validate(values, TODAY, 2, bounds.get(k, (-1e12, 1e12)))
            if job in registry.VINTAGES:
                vintages[job] = rows
            series.update(output)
            if not info.get("cached"):
                info["success"] = now()
                cache[job] = dict(
                    attempt=info["attempt"],
                    success=info["success"],
                    rows=rows if hours else None,
                )
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            AttributeError,
            ArithmeticError,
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

    def federal(name):
        metadata(name, key)
        if name in registry.VINTAGES:
            return fundamentals.vintage_history(
                key, TODAY, fetch, registry.FED[name]["code"]
            )
        return {name: fred(name, key)}

    for name, definition in registry.FED.items():
        request(
            name,
            [name],
            lambda name=name: federal(name),
            dict(M=20, Q=20, W=10).get(definition["freq"], 0),
        )
    for k in ("fed", "rrp"):
        request(k, [k], lambda k=k: {k: ny_series(k)})
    request(
        "cot",
        registry.COT_IDS,
        lambda: positioning.calculate(
            json.loads(fetch(positioning.query(TODAY))), TODAY
        ),
        10,
    )
    request("coin", registry.COIN_IDS, coin_data)

    def derive(name, inputs, fn):
        if registry.permitted(name) and all(k in series for k in inputs):
            values = fn(*[series[k] for k in inputs])
            if values:
                series[name] = analytics.validate(values, TODAY)

    derive(
        "liq",
        ["fedassets", "tga", "rrp"],
        lambda *a: aligned(a, lambda b, t, r: b - (t + r) / 1000),
    )
    derive("ratevol", ["us10"], rate_vol)
    derive("rateBasket", ["us2", "us5", "us10", "us30"], lambda *a: rate_basket(a))
    for name, left, right in [
        ("cpRisk", "cpa2", "cpaa"),
        ("be10", "us10", "real"),
        ("be5", "us5", "real5"),
        ("curve", "us10", "us2"),
    ]:
        derive(
            name,
            [left, right],
            lambda a, b, name=name: aligned(
                [a, b], lambda x, y: (x - y) * (100 if name == "cpRisk" else 1)
            ),
        )
    derive("adjustedGrowth", ["adjusted"], analytics.annual_change)
    derive("fear", ["cotManagers", "vixFunds"], analytics.fear)
    derive(
        "creditStress",
        ["tight", "late"],
        lambda *_: analytics.stress(vintages["tight"], vintages["late"]),
    )
    return dict(
        updated=now(),
        series=series,
        attempts=attempts,
        editions=vintages,
        errors=[k for k, v in attempts.items() if v["error"]],
        **permissions(),
    )


def report(data):
    lines = []
    for k, rows in data["series"].items():
        lines.append(
            f"{k} {len(rows)} {rows[0]['date']} {rows[-1]['date']} {rows[-1]['value']:.4g}"
        )
    print(
        "::notice::Registered series "
        + str(len(data["series"]))
        + " / failures "
        + str(data["errors"])
    )
    print("::notice::Series n first last value | " + " | ".join(lines))
    for k in ("fear", "creditStress", "adjustedGrowth"):
        rows = data["series"].get(k, [])
        print("::notice::" + k + " " + json.dumps(rows[-1:]))
        if len(rows) > 2 and "ranks" in rows[-1]:
            try:
                rho = correlation(*zip(*(r["ranks"] for r in rows)))
                print(
                    f"::notice::{k} correlation of directed ranks {rho:.3f}, n={len(rows)}"
                )
            except StatisticsError:
                print(f"::warning::{k} degenerate ranks")
    print("::notice::Editions " + str({k: len(v) for k, v in data["editions"].items()}))


ASSETS = (
    "index.html",
    "model.js",
    "indicators.js",
    "providers.js",
    "quality.js",
    "app.js",
    "style.css",
    "proxy.js",
    "composite.js",
    "local.html",
    "local.js",
)


def write_site(data, site=Path("_site")):
    if set(data) != {
        "series",
        "attempts",
        "editions",
        "updated",
        "errors",
        *permissions(),
    }:
        raise ValueError("Unregistered payload")
    if any(data[k] != v for k, v in permissions().items()):
        raise PermissionError("Registry changed")
    if any(
        k not in registry.VINTAGES or not registry.permitted(k)
        for k in data["editions"]
    ):
        raise PermissionError("Invalid vintage")
    for k, rows in data["series"].items():
        if not registry.permitted(k):
            raise PermissionError("Series blocked")
        analytics.validate(rows, TODAY)
        extra = {
            "cotGap": {"managers", "small", "funds"},
            "positioning": {"parts", "managers", "small", "vix"},
            "creditStress": {"ranks", "parts", "readings", "available"},
            "fear": {"ranks", "parts", "readings", "available"},
        }
        keys = {"date", "value"} | (
            {"validFrom", "validTo"} if k in registry.VINTAGES else extra.get(k, set())
        )
        if any(set(r) != keys for r in rows):
            raise PermissionError("Unregistered field")
    site.mkdir(exist_ok=True)
    if any(
        p.is_symlink() or p.name not in (*ASSETS, "data.json") for p in site.iterdir()
    ):
        raise PermissionError("Unexpected public file")
    for name in ASSETS:
        shutil.copyfile(name, site / name)
    payload = json.dumps(
        data, allow_nan=False, separators=(",", ":"), ensure_ascii=False
    )
    if os.getenv("FRED_API_KEY") and os.environ["FRED_API_KEY"] in payload:
        raise PermissionError("Unexpected credential")
    (site / "data.json").write_text(payload)
    print(
        "::notice::Site bytes "
        + str(sum(p.stat().st_size for p in site.iterdir()))
        + " / data.json "
        + str((site / "data.json").stat().st_size)
    )


def build():
    key = os.getenv("FRED_API_KEY")
    if not key:
        raise SystemExit("Missing FRED_API_KEY")
    cache_path = Path(".observations/state.json")
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    data = collect(key, cache)
    report(data)
    if not data["series"]:
        raise SystemExit("No usable inputs")
    write_site(data)
    cache_path.parent.mkdir(exist_ok=True)
    cache_path.write_text(json.dumps(cache, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    build()
