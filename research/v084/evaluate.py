"""Reproduce the fixed V0.8.4 study offline. No calibration or site output."""

import csv
import hashlib
import io
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from math import ceil, isfinite, sqrt
from pathlib import Path
from random import Random
from statistics import fmean, median

from .prepare import (
    CREDIT,
    END,
    HORIZONS,
    PANEL,
    blocked_month,
    check_rights,
    month_end,
)

SIGNALS = (
    "CFTC_14",
    "AM_14",
    "NonReport_14",
    "VIX_14",
    "CFTC_91",
    "AM_91",
    "NonReport_91",
    "VIX_91",
    "Rates",
    "TC10",
    "FDIC",
)
PANEL_SHA256 = "362caf307ba419acacb626bef500ebd0228a70343bee25da3615eb396a5fb0b4"
RESULTS = Path(__file__).with_name("results.csv")


@dataclass(frozen=True)
class Case:
    start: date
    end: date
    available: date
    phase: str | None
    x: float
    y: float


@dataclass(frozen=True)
class Prediction:
    case: Case
    n_train: int
    estimate: float
    mean: float
    naive: float

    @property
    def benefit(self):
        return abs(self.case.y - self.mean) - abs(self.case.y - self.estimate)


def check_observation(name, d, obs, x):
    if name not in SIGNALS or type(x) not in (int, float) or not isfinite(x):
        raise ValueError("Invalid signal")
    age = (d - obs).days
    if name == "FDIC":
        ok = d.month % 3 == 0 and obs == month_end(d, -6) and 0 <= x <= 100
    elif name in ("TC10", "Rates"):
        ok = 2 <= age <= 7 and (-10 <= x <= 40 if name == "TC10" else 0 <= x <= 100)
    else:
        key, lag = name.split("_")
        bounds = {"CFTC": 100, "AM": 40, "NonReport": 40, "VIX": 20}
        ok = (
            int(lag) <= age <= int(lag) + 6
            and not blocked_month(d)
            and abs(x) <= bounds[key]
        )
    if not ok:
        raise ValueError("Incorrect timing or scale")


def groups(panel):
    if panel["end"] != str(END) or panel["credit"] != CREDIT:
        raise ValueError("Wrong sample or attribution")
    result = defaultdict(list)
    seen = set()
    for start, h, phase, signals, targets in panel["records"]:
        d = date.fromisoformat(start)
        e = month_end(d, h)
        if (
            d != month_end(d)
            or h not in HORIZONS
            or e > END
            or (d, h) in seen
            or phase not in ("up", "flat_down", None)
        ):
            raise ValueError("Invalid or duplicate window")
        seen.add((d, h))
        for lag in (14, 91):
            parts = [
                signals.get(f"{k}_{lag}") for k in ("CFTC", "AM", "NonReport", "VIX")
            ]
            if any(parts) and (
                not all(parts)
                or len({p[0] for p in parts}) != 1
                or abs(parts[0][1] - sum(p[1] for p in parts[1:])) > 1e-10
            ):
                raise ValueError("Inconsistent CFTC decomposition")
        for name, (obs, x) in signals.items():
            check_observation(name, d, date.fromisoformat(obs), x)
            for target, y in targets.items():
                if (
                    target not in ("BTC", "MDD", "YieldBP", "CreditPP")
                    or type(y) not in (int, float)
                    or not isfinite(y)
                ):
                    raise ValueError("Unknown or invalid target")
                if target == "YieldBP" and name not in ("TC10", "Rates"):
                    continue
                if target == "CreditPP" and name != "FDIC":
                    continue
                if target in ("BTC", "MDD") and d.year < 2014:
                    raise ValueError("BTC before study")
                if (target == "MDD" and not 0 <= y <= 100) or (
                    target == "BTC" and y <= -100
                ):
                    raise ValueError("Invalid price outcome")
                available = month_end(e, 6) if target == "CreditPP" else e
                if available > END or (target == "CreditPP" and h % 3):
                    raise ValueError("Immature label")
                result[name, target, h].append(Case(d, e, available, phase, x, y))
    return result


def walk(cases, name, target):
    """Fit y=a+b*x only on prior outcomes that have cleared the embargo."""
    cut = 2023 if name in ("Rates", "TC10") else 2018
    minimum = 12 if name == "FDIC" else 24
    history = []
    forecasts = []
    for row in sorted(cases, key=lambda r: r.start):
        train = [p for p in history if p.available < row.start]
        history.append(row)
        if row.start.year < cut or len(train) < minimum:
            continue
        mx = fmean(p.x for p in train)
        my = fmean(p.y for p in train)
        xx = sum((p.x - mx) ** 2 for p in train)
        if xx == 0:
            continue
        slope = sum((p.x - mx) * (p.y - my) for p in train) / xx
        naive = median(p.y for p in train) if target == "MDD" else 0.0
        forecasts.append(
            Prediction(row, len(train), my + slope * (row.x - mx), my, naive)
        )
    return forecasts


def disjoint(rows):
    end = None
    n = 0
    for p in rows:
        if end is None or p.case.start >= end:
            end = p.case.end
            n += 1
    return n


def interval(rows, block):
    """Paired circular moving blocks of realized loss differences."""
    n = len(rows)
    if n < 8 * block or disjoint(rows) < 8:
        return None, None
    rng = Random(840)
    scores = [r.benefit for r in rows]
    dist = []
    for _ in range(2000):
        sample = []
        while len(sample) < n:
            start = rng.randrange(n)
            sample.extend(scores[(start + j) % n] for j in range(block))
        dist.append(fmean(sample[:n]))
    dist.sort()
    return dist[49], dist[1949]


def correlation(rows):
    x = fmean(p.case.x for p in rows)
    y = fmean(p.case.y for p in rows)
    denom = sqrt(
        sum((p.case.x - x) ** 2 for p in rows) * sum((p.case.y - y) ** 2 for p in rows)
    )
    return sum((p.case.x - x) * (p.case.y - y) for p in rows) / denom if denom else None


def summarize(key, cases):
    name, target, h = key
    rows = walk(cases, name, target)
    result = dict(
        signal=name,
        target=target,
        months=h,
        windows=len(cases),
        n=len(rows),
        disjoint=disjoint(rows),
    )
    if len(rows) < 12:
        return result
    block = max(3, ceil(h / (3 if name == "FDIC" else 1)))
    lo, hi = interval(rows, block)

    def mae(field):
        return fmean(abs(p.case.y - getattr(p, field)) for p in rows)

    result.update(
        first=rows[0].case.start,
        last=rows[-1].case.start,
        min_train=rows[0].n_train,
        mae=mae("estimate"),
        mean_mae=mae("mean"),
        naive_mae=mae("naive"),
        gain=fmean(p.benefit for p in rows),
        block=block,
        low95=lo,
        high95=hi,
        r=correlation(rows),
    )
    if target in ("BTC", "MDD"):
        for phase in ("up", "flat_down"):
            sample = [p.benefit for p in rows if p.case.phase == phase]
            result["n_" + phase] = len(sample)
            result["gain_" + phase] = fmean(sample) if len(sample) >= 12 else None
    return result


def evaluate(raw):
    check_rights()
    if hashlib.sha256(raw).hexdigest() != PANEL_SHA256:
        raise ValueError("Unexpected data vintage. Preserve the frozen V0.8.4 sample.")
    data = groups(json.loads(raw))
    summaries = [
        summarize(k, data[k])
        for k in sorted(data, key=lambda k: (SIGNALS.index(k[0]), k[1], k[2]))
    ]
    if not summaries:
        raise ValueError("No observations")
    text = io.StringIO()
    columns = list(dict.fromkeys(k for row in summaries for k in row))
    writer = csv.DictWriter(text, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in summaries:
        writer.writerow(
            {k: round(v, 5) if isinstance(v, float) else v for k, v in row.items()}
        )
    return text.getvalue()


if __name__ == "__main__":
    raw = PANEL.read_bytes()
    print("Panel SHA-256", hashlib.sha256(raw).hexdigest())
    result = evaluate(raw)
    RESULTS.write_text(result, encoding="utf-8")
    print(len(result.splitlines()) - 1, "comparisons in", RESULTS)
