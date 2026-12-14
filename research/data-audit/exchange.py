import csv
import io
import urllib.parse as up
from datetime import date

from metrics import obtain

names = {
    "cfd": "HistoricalCfdData",
    "fx": "HistoricalData",
    "futures": "HistoricalFuturesData",
}
fields = {
    "cfd": "settlement_price open high low last day_settlement_price day_before_ratio equivalent_rate divident_equivalent trading_volume open_interest",
    "fx": "settlement_price open high low last day_settlement_price day_before_ratio swap_point trading_volume open_interest",
    "futures": "open high low last trading_volume official_closing_price day_settlement_price open_interest_quantity exercise_price exercise_volume exercised volatility",
}


def link(kind, start, end, products):
    name = names[kind]
    params = {name + "[submit_type]": "csv"}
    for key, d in [("start", start), ("end", end)]:
        pref = name + f"[period_{key}]"
        params[pref[:-1] + "_type]"] = "date"
        for part in ("year", "month", "day"):
            params[pref + "[" + part + "]"] = getattr(d, part)
    for n, vals in products.items():
        params[name + f"[product_type{n}][]"] = vals
    if kind == "futures":
        params[name + "[product_type2]"] = "1"
    params[name + "[get_preference_all][]"] = "all"
    params[name + "[get_preference][]"] = fields[kind].split()
    return f"https://www.tfx.co.jp/historical/{kind}/result?" + up.urlencode(
        params, doseq=True
    )


import functools
import math
import operator
import re
from collections import Counter, defaultdict

from metrics import metric, results, today

fx = {
    1: [
        "USD",
        "EUR",
        "GBP",
        "AUD",
        "CHF",
        "CAD",
        "NZD",
        "ZAR",
        "TRY",
        "NOK",
        "SEK",
        "HKD",
        "PLN",
        "MXN",
        "CNH",
        "HUF",
        "CZK",
    ],
    2: [
        "EUR/USD",
        "GBP/USD",
        "AUD/USD",
        "NZD/USD",
        "USD/CAD",
        "GBP/CHF",
        "USD/CHF",
        "EUR/CHF",
        "EUR/AUD",
        "GBP/AUD",
        "EUR/GBP",
    ],
    3: ["USL/JPY", "EUL/JPY", "GBL/JPY", "AUL/JPY", "EUL/USL"],
    4: ["CNY/JPY", "KRW/JPY", "INR/JPY"],
}
fx[1] = [v + "/JPY" for v in fx[1]]
family = {
    "N": "Nikkei 225",
    "Q": "NASDAQ",
    "D": "DJIA",
    "F": "FTSE",
    "X": "DAX",
    "M": "Micro",
    "V": "Silver",
    "P": "Platinum",
    "C": "Crude",
    "R": "Russell",
    "G": "Gold",
}
legacy = {"N": "NKY", "D": "DJI", "F": "FTS", "X": "DAX"}
years = {
    21: "NDFX",
    22: "NDFXGCQ",
    23: "NDFXGCQ",
    24: "NDFXGCQRVP",
    25: "NDFXGCQRVPM",
    26: "NDFXGCQRVPM",
    27: "NDFXGCQRVPM",
}


def products(year):
    buckets = defaultdict(list)
    if year <= 2021:
        buckets[2] = [v + "/JPY" for v in [*legacy.values(), "XIN"]]
    for n, chars in years.items():
        if n not in (year - 2000, year - 1999):
            continue
        for c in chars:
            active = n == 27 or n == 26 and c != "N"
            buckets[1 if active else 2].append(f"{c}{n}/JPY")
    return buckets


def number(x):
    try:
        v = float(x.replace(",", "").strip())
        if math.isfinite(v):
            return v
    except ValueError:
        pass


def parse(body, kind, available, start, end, series):
    try:
        t = body.decode("cp932")
    except UnicodeError:
        t = body.decode("utf-8-sig")
    ir = kind == "futures"
    rows = csv.reader(io.StringIO(t))
    head = next(r for r in rows if "取引日" in r and "始値" in r)
    if len(head) != len(fields[kind].split()) + (4 if ir else 3):
        raise ValueError
    if (
        head[4:8] != ["始値", "高値", "安値", "終値"]
        or head[8] != "当日清算価格"
        and not ir
    ):
        raise ValueError
    skipped = 0
    for row in rows:
        if not row:
            continue
        if len(row) != len(head):
            skipped += 1
            continue
        if ir:
            key = next((k for k, s in rates.items() if row[0] == s), None)
            if (
                not key
                and "オプション" in row[0]
                and ("Euroyen" in row[1] or "TONA" in row[1])
            ):
                key = (
                    ("Euroyen" if "Euroyen" in row[1] else "3m")
                    + "_opt"
                    + ("_block" if "ブロック" in row[0] else "")
                )
        elif kind == "fx":
            key = row[0]
        else:
            title = row[1].lower().replace(" ", "")
            c = next(
                (
                    k
                    for k, s in [
                        ("M", "Micro"),
                        ("C", "WTI"),
                        ("D", "Dow"),
                        *family.items(),
                    ]
                    if s.lower().replace(" ", "") in title
                ),
                None,
            )
            m = re.search(r"(\d{2})$", title) if "reset" in title else None
            # FTSE China and FTSE 100 share the same family token.
            if not m and ("china" in title or "xinhua" in title):
                key = "XIN/JPY"
            else:
                code = c + m[1] if c and m else legacy.get(c, "")
                key = code + "/JPY"
        if key not in available:
            skipped += 1
            continue
        stamp = date.fromisoformat(row[3 if ir else 2].replace("/", "-"))
        if not start <= stamp <= end:
            raise ValueError
        vals = list(map(number, row[4 if ir else 3 :]))
        # Never combine settlements across expiries or option strikes.
        contract = (start.year, row[2], row[12], row[1]) if ir else ()
        series[key][contract].append((stamp, vals))
    return skipped


rates = {
    k + suffix: "無担保コールオーバーナイト" + name + "金利先物" + tail + block
    for k, name in [
        ("3m", "３ヵ月"),
        ("1m", "１ヵ月"),
        ("meeting", "日本銀行決定会合間"),
    ]
    for suffix, tail, block in [
        ("", "", ""),
        ("_block", "", "ブロック取引"),
        ("_opt", "オプション", ""),
        ("_opt_block", "オプション", "ブロック取引"),
    ]
    if k == "3m" or not tail
}
for suffix, text in [
    ("", ""),
    ("_opt", "オプション"),
    ("_block", "ブロック取引"),
    ("_opt_block", "オプションブロック取引"),
]:
    rates["Euroyen" + suffix] = "ユーロ円３ヵ月金利先物" + text


def inspect(key, kind, panels, windows):
    ir = kind == "futures"
    columns = fields[kind].split()
    count = Counter({"bars": 0, "ohlc_bad": 0, "size_bad": 0, "zero_volume": 0})
    for rows in panels.values():
        values = []
        for stamp, vals in rows:
            count["rows"] += 1
            if vals[columns.index("trading_volume")] == 0:
                count["zero_volume"] += 1
            for name, v in zip(columns, vals):
                if v is not None:
                    count["valid_" + name] += 1
                if (
                    name
                    in ("open_interest", "open_interest_quantity", "trading_volume")
                    and v is not None
                    and (v < 0 or v % 1)
                ):
                    count["size_bad"] += 1
            o, h, l, c = vals[0:4] if ir else vals[1:5]
            if None not in (o, h, l, c):
                count["bars"] += 1
                if not l <= min(o, c) <= max(o, c) <= h:
                    count["ohlc_bad"] += 1
            values.append(
                (
                    stamp,
                    vals[
                        columns.index(
                            "trading_volume"
                            if key.endswith("_block")
                            else "day_settlement_price"
                        )
                    ],
                )
            )
        metric("temp", values, "B", "", (-1000, 1000) if ir else (0, 1e8))
        r = results.pop("temp")
        for field in ("dup", "gaps", "invalid", "flags", "bad", "n", "null"):
            if field in r:
                count[field] += r[field]
        if "first" in r:
            count["first"] = min(count.get("first", r["first"]), r["first"])
            count["last"] = max(count.get("last", r["last"]), r["last"])
            count["age"] = (today - date.fromisoformat(count["last"])).days
            count["maxgap"] = max(count["maxgap"], r.get("maxgap", 0))
    unit = (
        "contracts"
        if key.endswith("_block")
        else "price points"
        if ir
        else "quote/base"
        if kind == "fx"
        else "JPY ETF"
        if key[0] in "GVPC"
        else "index points (JPY settlement)"
    )
    results[kind + "_" + key] = dict(
        g=kind, f="B", u=unit, windows=windows, panels=len(panels), **count
    )


def collect(kind):
    series = defaultdict(lambda: defaultdict(list))
    windows = defaultdict(list)
    plans = []
    if kind == "cfd":
        for y in range(2010, 2027):
            plans.append((date(y, 1, 1), date(y, 12, 31), products(y)))
    if kind == "fx":
        for y in range(2005, 2027):
            plans.append((date(y, 1, 1), date(y, 12, 31), fx))
    if kind == "futures":
        for y, m in [(2022, 1), (2023, 4), (2026, 1), (2026, 4), (2026, 7), (2026, 10)]:
            plans.append(
                (
                    date(y, m, 1),
                    date(y, m + 2, 30 if m in (4, 7) else 31),
                    {
                        i: [
                            v
                            for k, v in rates.items()
                            if k.startswith("Euroyen") == (i == 3)
                        ]
                        for i in [1, 3]
                    },
                )
            )
    from metrics import requests

    for a, b, sel in plans:
        b = min(b, today, date(2026, 12, 14))
        keys = set(
            rates
            if kind == "futures"
            else functools.reduce(operator.iadd, sel.values(), [])
        )
        for key in keys:
            windows[key].append(a.isoformat())
        try:
            raw = obtain(link(kind, a, b, sel), kind)
            ignored = parse(raw, kind, keys, a, b, series)
            requests[kind].setdefault("unmapped", []).append(ignored)
        except (
            ValueError,
            KeyError,
            TypeError,
            IndexError,
            OSError,
            ArithmeticError,
            csv.Error,
            StopIteration,
        ) as e:
            requests[kind].setdefault("failed", []).append((str(a), type(e).__name__))
            if (
                getattr(e, "code", None) in (401, 403, 429)
                or len(requests[kind]["failed"]) >= 2
            ):
                break
    for key in sorted(windows):
        inspect(key, kind, series[key], windows[key])
