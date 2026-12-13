"""Fetch only allowlisted sources. Produce an isolated, study-only monthly panel."""

import hashlib
import json
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode

import analytics
import build
import economy
import feeds
import positioning
import sources

END = date(2026, 11, 30)
DAY = timedelta(days=1)
HORIZONS = (1, 3, 6, 12)
PANEL = Path(__file__).with_name("panel.json")
INPUTS = ("positioning", "btc", "real", "us10", "fdStress", "fdNC")
CREDIT = "U.S. CFTC TFF, U.S. Treasury, FDIC QBP. BTC/USD derived returns, trends and drawdowns: Coin Metrics Community, https://github.com/coinmetrics/data (https://creativecommons.org/licenses/by-nc/4.0/), noncommercial only."


def check_rights():
    for key in INPUTS:
        if not sources.permitted(key):
            raise PermissionError(key)


def month_end(d, shift=0):
    return economy.lag(d, -shift - 1) - DAY


def indexed(rows):
    return {
        date.fromisoformat(r["date"]): r["value"]
        for r in analytics.validate(rows, build.TODAY)
        if r["date"] <= str(END)
    }


def prior(values, d, limit):
    for i in range(limit + 1):
        if d - i * DAY in values:
            return d - i * DAY


def btc_target(prices, start, end):
    """Start at the decision close. Every subsequent daily price is required."""
    peak = loss = 0
    for i in range((end - start).days + 1):
        value = prices.get(start + i * DAY)
        if value is None or value <= 0:
            return None
        peak = max(peak, value)
        loss = max(loss, 100 * (1 - value / peak))
    return 100 * (prices[end] / prices[start] - 1), loss


def blocked_month(d):
    # Ex ante exclusion windows, not reconstructed report release dates.
    month = str(d)[:7]
    return (
        "2018-12" <= month <= "2019-03"
        or "2023-02" <= month <= "2023-03"
        or "2025-10" <= month <= "2026-01"
    )


def real_score(values, d):
    try:
        cutoff = d.replace(year=d.year - 5)
    except ValueError:
        # Match JS Date.setUTCFullYear on February 29.
        cutoff = date(d.year - 5, 3, 1)
    history = [v for dt, v in values.items() if cutoff <= dt < d]
    if len(history) >= 30:
        return 100 - positioning.rank(values[d], history)


def features(d, cot, real, stress):
    result = {}
    if d.year >= 2014 and not blocked_month(d):
        for lag in (14, 91):
            obs = prior(cot, d - lag * DAY, 6)
            if obs:
                row = cot[obs]
                for key, x in zip(
                    ("CFTC", "AM", "NonReport", "VIX"),
                    (row["value"], *row["parts"]),
                    strict=True,
                ):
                    result[f"{key}_{lag}"] = [str(obs), x]
    obs = prior(real, d - 2 * DAY, 5)
    if obs:
        result["TC10"] = [str(obs), real[obs]]
        score = real_score(real, obs)
        if score is not None:
            result["Rates"] = [str(obs), score]
    if d.month % 3 == 0:
        q = month_end(d, -6)
        if q in stress:
            result["FDIC"] = [str(q), stress[q]]
    return result


def make_panel(cot, real, nominal, stress, noncurrent, prices):
    records = []
    d = date(2011, 1, 31)
    while d < END:
        x = features(d, cot, real, stress)
        phase = None
        if d.year >= 2014:
            trend = btc_target(prices, month_end(d, -6), d)
            if trend:
                phase = "up" if trend[0] > 0 else "flat_down"
        for h in HORIZONS:
            end = month_end(d, h)
            if not x or end > END:
                continue
            y = {}
            btc = btc_target(prices, d, end) if d.year >= 2014 else None
            if btc:
                y["BTC"], y["MDD"] = btc
            if "TC10" in x:
                a, b = prior(nominal, d, 5), prior(nominal, end, 5)
                if a and b:
                    y["YieldBP"] = 100 * (nominal[b] - nominal[a])
            if (
                "FDIC" in x
                and h % 3 == 0
                and d in noncurrent
                and end in noncurrent
                and month_end(end, 6) <= END
            ):
                y["CreditPP"] = noncurrent[end] - noncurrent[d]
            if y:
                records.append([str(d), h, phase, x, y])
        d = month_end(d, 1)
    return records


def collect():
    check_rights()
    # Limit the TFF request to the two contracts required for the existing model.
    url = (
        sources.CFTC
        + "?"
        + urlencode(
            {
                "$select": ",".join(positioning.FIELDS),
                "$where": "cftc_contract_market_code in ('13874A','1170E1') AND report_date_as_yyyy_mm_dd >= '2006-01-01' AND report_date_as_yyyy_mm_dd <= '2026-11-30'",
                "$limit": 10000,
                "$order": "report_date_as_yyyy_mm_dd ASC,cftc_contract_market_code ASC",
            }
        )
    )
    tff = positioning.calculate(json.loads(build.fetch(url)), END)
    weeks = analytics.validate(tff["positioning"], END, 250, (-100, 100))
    cot = {date.fromisoformat(row["date"]): row for row in weeks}
    prices = indexed(build.coin_data()["btc"])
    yields = {}
    for job, key in (("real", "real"), ("nominal", "us10")):
        rows = []
        for year in range(2020, END.year + 1):
            block = build.treasury_year(
                build.fetch(sources.curve_url(job, year)), job, year
            )[key]
            rows.extend(analytics.validate(block, build.TODAY, 200))
        yields[job] = indexed(rows)
    qbp = feeds.qbp(build.fetch, build.TODAY)
    quarterly = economy.structural(qbp["fdNCO"], qbp["fdCover"], build.TODAY)

    def quarters(rows):
        return {
            month_end(d, 2): v
            for d, v in indexed(rows).items()
            if month_end(d, 2) <= END
        }

    stress, noncurrent = quarters(quarterly), quarters(qbp["fdNC"])
    data = [cot, yields["real"], yields["nominal"], stress, noncurrent, prices]
    stats = {}
    for k, series in zip(
        ("CFTC", "real", "nominal", "FDIC", "NC", "BTC"), data, strict=True
    ):
        stats[k] = [str(min(series)), str(max(series)), len(series)]
        print(k, *stats[k])
    return stats, make_panel(*data)


if __name__ == "__main__":
    if PANEL.exists():
        raise FileExistsError("Use a fresh directory for a new data vintage")
    stats, rows = collect()
    if not rows:
        raise ValueError("No complete windows")
    payload = {
        "credit": CREDIT,
        "retrieved": build.now(),
        "end": str(END),
        "coverage": stats,
        "records": rows,
    }
    content = json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n"
    PANEL.write_text(content, encoding="utf-8")
    print(
        "::notice::Research panel",
        len(rows),
        hashlib.sha256(content.encode()).hexdigest(),
    )
