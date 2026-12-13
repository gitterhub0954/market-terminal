"""Descriptive models. Scores contain only complete pairs, never imputed values."""

from datetime import date, timedelta
from math import isfinite

from positioning import common_windows, rank


def validate(rows, today, minimum=1, bounds=(-1e12, 1e12)):
    previous = ""
    for row in rows:
        day, value = row["date"], row["value"]
        d = date.fromisoformat(day)
        if day != d.isoformat() or day <= previous or d > today:
            raise ValueError("Invalid observation date or duplicate")
        if (
            type(value) not in (int, float)
            or not isfinite(value)
            or not bounds[0] <= value <= bounds[1]
        ):
            raise ValueError("Invalid observation")
        previous = day
    if len(rows) < minimum:
        raise ValueError("Incomplete series")
    return rows


def pair(day, ranks, readings, available=None):
    if len(ranks) != 2 or not all(
        type(v) in (float, int) and 0 <= v <= 100 for v in ranks
    ):
        raise ValueError("Incomplete pair")
    parts = [x / 2 for x in ranks]
    return dict(
        date=day.isoformat(),
        value=sum(parts),
        parts=parts,
        ranks=ranks,
        readings=readings,
        available=available,
    )


def fear(managers, funds):
    a, v = [
        {date.fromisoformat(r["date"]): r["value"] for r in rows}
        for rows in (managers, funds)
    ]
    return [
        pair(
            d,
            [
                rank(a[d], [a[t] for t in earlier]),
                100 - rank(v[d], [v[t] for t in earlier]),
            ],
            [a[d], v[d]],
        )
        for d, earlier in common_windows(a, v)
    ]


def first_editions(rows):
    # Exclude old records already in the database on the left boundary.
    first = {}
    seen = set()
    for r in sorted(rows, key=lambda x: x["validFrom"]):
        d = date.fromisoformat(r["date"])
        published = date.fromisoformat(r["validFrom"])
        if d.day != 1 or d.month not in (1, 4, 7, 10) or (d, published) in seen:
            raise ValueError("Invalid quarter or repeated edition")
        seen.add((d, published))
        if d <= published <= d + timedelta(days=185) and r["validFrom"] != "2006-01-01":
            first.setdefault(d, r)
    return first


def stress(standards, delinquencies):
    inputs = [first_editions(rows) for rows in (standards, delinquencies)]
    dates = sorted(inputs[0].keys() & inputs[1].keys())
    result = []
    for i, d in enumerate(dates):
        releases = [m[d]["validFrom"] for m in inputs]
        history = [
            t
            for t in dates[:i]
            if t >= d.replace(year=d.year - 10)
            and all(m[t]["validFrom"] < max(releases) for m in inputs)
        ]
        if len(history) >= 32:
            ranks = [
                rank(m[d]["value"], [m[t]["value"] for t in history]) for m in inputs
            ]
            result.append(pair(d, ranks, [m[d]["value"] for m in inputs], releases))
    return result


def annual_change(rows):
    values = {r["date"]: r["value"] for r in rows}
    out = []
    for d, v in values.items():
        previous = values.get(str(int(d[:4]) - 1) + d[4:])
        if previous is not None and previous > 0:
            out.append(dict(date=d, value=100 * (v / previous - 1)))
    return out


def estimated_flow(previous, current):
    """Research only. Single fund, no aggregation without a known universe."""
    if not all(
        current.get(k) and current[k] == previous.get(k) for k in ("fund", "currency")
    ):
        return None
    if (
        not current.get("previousTradingDay")
        or previous.get("date") != current["previousTradingDay"]
        or current.get("navDate") != current.get("date")
        or not current.get("date")
        or current["date"] <= previous["date"]
        or current.get("active") is not True
        or previous.get("active") is not True
    ):
        return None
    a, b, nav, factor = (
        previous.get("shares"),
        current.get("shares"),
        current.get("nav"),
        current.get("split"),
    )
    if all(
        type(x) in (int, float) and isfinite(x) and x > 0 for x in (a, b, nav, factor)
    ):
        return (b - a * factor) * nav
