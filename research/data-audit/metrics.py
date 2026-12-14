"""Only quality metadata leaves memory. No prices, levels, text or provider errors."""

import itertools
import json
import math
import time
from datetime import UTC, date, datetime, timedelta
from statistics import median

today = datetime.now(UTC).date()
results = {}
requests = {}
started = time.monotonic()


def metric(key, pairs, freq, unit, bounds=None, group=None, **extra):
    """Gap candidates relative to the observation grid, never fill gaps."""
    dates = {}
    invalid = missing = bad = duplicates = 0
    for stamp, raw in pairs:
        try:
            d = date.fromisoformat(str(stamp))
            if d > today:
                raise ValueError
        except ValueError:
            invalid += 1
            continue
        if d in dates:
            duplicates += 1
            continue
        dates[d] = None
        if raw in (None, "", ".", "-", "NA", "---", "..."):
            missing += 1
            continue
        try:
            val = float(raw)
            if not math.isfinite(val):
                raise ValueError
        except (ValueError, TypeError):
            invalid += 1
            continue
        if bounds and not bounds[0] <= val <= bounds[1]:
            bad += 1
        dates[d] = val
    days = sorted(d for d, v in dates.items() if v is not None)
    row = dict(
        g=group or key,
        f=freq,
        u=unit,
        n=len(days),
        null=missing,
        dup=duplicates,
        invalid=invalid,
        bad=bad,
        **extra,
    )
    results[key] = row
    if not days:
        return
    a, b = days[0], days[-1]
    row.update(first=str(a), last=str(b), age=(today - b).days)
    lengths = [(q - p).days for p, q in itertools.pairwise(days)]
    if freq in ("D", "B"):
        work = {a + timedelta(days=i) for i in range((b - a).days + 1)}
        if freq == "B":
            work = {d for d in work if d.weekday() < 5}
        row["gaps"] = len(work.difference(days))
    elif freq in ("W", "M", "Q", "Y"):
        if freq == "W":
            idx = lambda d: d.toordinal() // 7
        else:
            idx = lambda d: (
                (12 * d.year + d.month - 1) // {"M": 1, "Q": 3, "Y": 12}[freq]
            )
        row["gaps"] = idx(b) - idx(a) + 1 - len(set(map(idx, days)))
    if lengths:
        row["maxgap"] = max(lengths)
    if len(days) >= 10:
        diffs = [dates[q] - dates[p] for p, q in itertools.pairwise(days)]
        center = median(diffs)
        deviations = [abs(x - center) for x in diffs]
        scale = median(deviations)
        if scale:
            row["flags"] = sum(x > 8 * 1.4826 * scale for x in deviations)


def log_request(group, code, size, seconds):
    r = requests.setdefault(group, {"http": [], "bytes": 0, "ms": 0})
    r["http"].append(code)
    r["bytes"] += size
    r["ms"] += round(1000 * seconds)


def report():
    import base64
    import zlib

    payload = json.dumps(
        {
            "day": str(today),
            "elapsed": round(time.monotonic() - started),
            "results": results,
            "requests": requests,
        },
        separators=(",", ":"),
    )
    blob = base64.b64encode(zlib.compress(payload.encode(), 9)).decode()
    if len(blob) > 38000:
        raise ValueError
    for i in range(0, len(blob), 3800):
        print(f"::notice::AUDIT {i:06} " + blob[i : i + 3800])


def obtain(url, group):
    import urllib.request as ur

    class Stop(ur.HTTPRedirectHandler):
        def redirect_request(self, *args):
            raise PermissionError

    import urllib.parse

    dest = urllib.parse.urlsplit(url)
    allowed = {
        "www.tfx.co.jp": "/historical/",
        "data.bis.org": "/static/bulk/WS_",
        "data-api.ecb.europa.eu": "/service/data/",
        "ec.europa.eu": "/eurostat/api/dissemination/statistics/1.0/data/",
    }
    if (
        dest.scheme != "https"
        or dest.netloc not in allowed
        or not dest.path.startswith(allowed[dest.netloc])
        or ".." in url
    ):
        raise PermissionError
    time.sleep(1.1)
    start = time.monotonic()
    try:
        with ur.build_opener(Stop).open(url, timeout=24) as r:
            body = r.read(24000001)
            if len(body) > 24000000:
                raise ValueError
            log_request(group, r.status, len(body), time.monotonic() - start)
            return body
    except Exception as e:
        log_request(
            group, getattr(e, "code", type(e).__name__), 0, time.monotonic() - start
        )
        raise
