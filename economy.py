"""Calendar-exact transformations. Never infer historical release dates."""

from datetime import date, timedelta
from math import isfinite

from analytics import validate


def growth(current, base, months=12):
    if not all(
        type(v) in (float, int) and isfinite(v) and v > 0
        for v in (current, base, months)
    ):
        return None
    return 100 * ((current / base) ** (12 / months) - 1)


def lag(d, months):
    year, m = divmod(d.year * 12 + d.month - 1 - months, 12)
    return date(year, m + 1, 1)


def monthly(rows, today, formula):
    values = {date.fromisoformat(r["date"]): r["value"] for r in validate(rows, today)}
    result = []
    for d in values:
        if d.day != 1:
            raise ValueError("Monthly period must be month start")
        v = formula(lambda n: values.get(lag(d, n)))
        if v is not None:
            result.append(dict(date=d.isoformat(), value=v))
    return result


def labour(u3, today):
    def moving(get):
        a = [get(i) for i in range(3)]
        return sum(a) / 3 if None not in a else None

    def distance(get):
        a = [get(i) for i in range(1, 13)]
        return get(0) - min(a) if None not in a else None

    avg = monthly(u3, today, moving)
    return dict(
        u3mean=avg,
        u3gap=monthly(avg, today, distance) if avg else [],
        **{
            f"u3change{n}": monthly(
                u3, today, lambda g: g(0) - g(n) if g(n) is not None else None
            )
            for n in (3, 6, 12)
        },
    )


def net_liquidity(assets, tga, rrp, today):
    """Same Wednesday closes only. Levels in USD billions. No fills."""
    maps = [
        {date.fromisoformat(r["date"]): r["value"] for r in validate(rows, today)}
        for rows in (assets, tga, rrp)
    ]
    matched = {}
    out = []
    for d in sorted(set.intersection(*(set(m) for m in maps))):
        if d.weekday() != 2:
            continue
        row = [m[d] * s for m, s in zip(maps, (1, -1, -1))]
        matched[d] = row
        moves = {}
        for n in (4, 13, 52):
            prev = matched.get(d - timedelta(weeks=n))
            if prev is not None:
                parts = [a - b for a, b in zip(row, prev)]
                moves[n] = dict(value=sum(parts), parts=parts)
        out.append(dict(date=str(d), value=sum(row), changes=moves))
    return out


def stress_categories(total, parts, tolerance=0.005):
    if (
        len(parts) != 5
        or not all(type(v) in (int, float) and isfinite(v) for v in [total, *parts])
        or abs(sum(parts) - total) > tolerance
    ):
        raise ValueError("Incomplete or inconsistent contributions")
    return parts


def deflate(money, prices, today):
    """Price index, base year = 100. Require identical observation months."""
    p = {r["date"]: r["value"] for r in validate(prices, today)}
    return [
        dict(date=r["date"], value=100 * r["value"] / p[r["date"]])
        for r in validate(money, today)
        if r["date"].endswith("-01") and p.get(r["date"], 0) > 0 and r["value"] > 0
    ]


def trailing(rows, periods, today, annualized=False):
    return monthly(
        rows, today, lambda g: growth(g(0), g(periods), periods if annualized else 12)
    )


def weekly_average(rows, today, n=4):
    ix = {date.fromisoformat(r["date"]): r["value"] for r in validate(rows, today)}
    out = []
    for d in ix:
        group = [ix.get(d - timedelta(weeks=i)) for i in range(n)]
        if None not in group:
            out.append(dict(date=str(d), value=sum(group) / n))
    return out


def treasury_balance(data, account, field, start, end, today):
    rows, meta = data["data"], data["meta"]
    if (
        not rows
        or len(rows) != meta["total-count"]
        or meta["total-pages"] != 1
        or meta["dataFormats"][field] != "$1,000,000"
    ):
        raise ValueError("Incomplete DTS or incorrect unit")
    out = []
    for r in rows:
        day = r["record_date"]
        if (
            not start <= day <= end
            or r["account_type"] != account
            or not r[field].isdigit()
        ):
            raise ValueError("Unexpected account, field or date")
        out.append(dict(date=day, value=int(r[field]) / 1000))
    return validate(out, today, 1, (0, 10000))


def structural(losses, coverage, today):
    from analytics import pair
    from positioning import rank

    maps = [
        {date.fromisoformat(r["date"]): r["value"] for r in validate(rows, today)}
        for rows in (losses, coverage)
    ]
    result = []
    common = maps[0].keys() & maps[1].keys()
    for d in sorted(common):
        if d.month not in (1, 4, 7, 10) or d.day != 1 or lag(d, -3) > today:
            raise ValueError("Invalid completed quarter")
        prev = [lag(d, 3 * i) for i in range(1, 41)]
        if not common.issuperset(prev):
            continue
        a, b = [rank(m[d], [m[t] for t in prev]) for m in maps]
        result.append(pair(d, [a, 100 - b], [m[d] for m in maps]))
    return result


def four_weeks(rows, today):
    values = {date.fromisoformat(r["date"]): r["value"] for r in validate(rows, today)}
    return [
        dict(date=str(d), value=v - values[d - timedelta(weeks=4)])
        for d, v in values.items()
        if d - timedelta(weeks=4) in values
    ]


def macro(name, inputs, today):
    first = inputs[0]
    if name.startswith("u3"):
        return labour(first, today)[name]
    if name in ("funding", "dispersion"):
        # Percent per annum to basis points, only dates on both calendars.
        a, b = [{r["date"]: r["value"] for r in validate(x, today)} for x in inputs]
        return [
            dict(date=d, value=round(100 * (v - b[d]), 8))
            for d, v in a.items()
            if d in b
        ]
    if name in ("m2Real", "m2RealYoY"):
        real = deflate(*inputs, today)
        return real if name == "m2Real" or not real else trailing(real, 12, today)
    if name == "payGain":
        return monthly(
            first, today, lambda g: g(0) - g(1) if g(1) is not None else None
        )
    if name == "payMomentum":

        def momentum(g):
            if None not in [g(i) for i in range(7)]:
                return ((g(0) - g(3)) - (g(3) - g(6))) / 3

        return monthly(first, today, momentum)
    if name == "m2Accel":
        yoy = trailing(first, 12, today)
        return (
            monthly(yoy, today, lambda g: g(0) - g(3) if g(3) is not None else None)
            if yoy
            else []
        )
    periods = {
        "pay1": 1,
        "pay3": 3,
        "pay12": 12,
        "wageYoY": 12,
        "m2YoY": 12,
        "m2a3": 3,
        "m2a6": 6,
    }
    return trailing(first, periods[name], today, annualized=name in ("m2a3", "m2a6"))
