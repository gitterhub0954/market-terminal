"""Generate the static site. Only the FRED step needs a secret."""
import positioning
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
from datetime import datetime, timedelta, timezone, date
from pathlib import Path
from statistics import stdev

FRED = {
    'eurusd': ('DEXUSEU', 1), 'fed': ('DFF', 1),
    'us2': ('DGS2', 1), 'us10': ('DGS10', 1),
    'real': ('DFII10', 1), 'curve': ('T10Y2Y', 1),
    'pce': ('PCEPILFE', 1), 'claims': ('ICSA', 1),
    'unemp': ('UNRATE', 1), 'fedassets': ('WALCL', 1e-6),
    'tga': ('WTREGEN', .001), 'rrp': ('RRPONTSYD', 1),
    'usd': ('DTWEXBGS', 1), 'nfci': ('NFCI', 1),
    'nfcicredit': ('NFCICREDIT', 1), 'be5': ('T5YIE', 1),
    'be10': ('T10YIE', 1), 'us30': ('DGS30', 1),
    'sahm': ('SAHMREALTIME', 1), 'brent': ('DCOILBRENTEU', 1),
    'profits': ('CP', 1), 'us5': ('DGS5', 1),
    'cpaa': ('DCPN30', 1), 'cpa2': ('RIFSPPNA2P2D30NB', 1),
}
ARCHIVE = 'https://raw.githubusercontent.com/coinmetrics/data/master/csv/btc.csv'
COMMUNITY = 'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics'
TODAY = datetime.now(timezone.utc).date()


def fetch(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                return response.read().decode('utf-8')
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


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
    return {'date': d.isoformat(), 'value': v}


def fred(name, key):
    sid, factor = FRED[name]
    query = urllib.parse.urlencode(dict(
        series_id=sid, api_key=key, file_type='json',
        observation_start=(TODAY - timedelta(days=3653 if name == 'profits' else 2200)).isoformat(),
        units='pc1' if name in ('pce', 'profits') else 'lin'))
    data = json.loads(fetch('https://api.stlouisfed.org/fred/series/observations?' + query))
    rows = {}
    for row in data['observations']:
        d, v = day(row['date']), number(row['value'])
        if d and v is not None:
            rows[d] = v * factor
    if len(rows) < 30:
        raise ValueError('Insufficient history')
    return [point(d, rows[d]) for d in sorted(rows)]


def liquidity(assets, treasury, repo):
    """Align backward only, rejecting missing weeks. Output in trillion USD."""
    def lookup(rows):
        dates = [date.fromisoformat(x['date']) for x in rows]

        def at(d):
            i = bisect_right(dates, d) - 1
            if i >= 0 and (d - dates[i]).days < 7:
                return rows[i]['value']
        return at

    tga, rrp = lookup(treasury), lookup(repo)
    result = []
    for row in assets:
        d = date.fromisoformat(row['date'])
        t, r = tga(d), rrp(d)
        if t is not None and r is not None:
            result.append(point(d, row['value'] - (t + r) / 1000))
    return result


def rate_vol(rows):
    # 20 consecutive trading-day changes, percentage points to basis points.
    changes, result = [], []
    for prev, row in zip(rows, rows[1:]):
        d = date.fromisoformat(row['date'])
        if (d - date.fromisoformat(prev['date'])).days > 5:
            changes.clear()
            continue
        changes.append((row['value'] - prev['value']) * 100)
        if len(changes) >= 20:
            result.append(point(d, stdev(changes[-20:]) * math.sqrt(252)))
    return result


def bitcoin(records):
    """Use complete UTC days. Z denominator is expanding population SD."""
    data = {}
    for row in records:
        d = day(str(row.get('time', ''))[:10])
        price = number(row.get('PriceUSD'))
        if d and d < TODAY and price and price > 0:
            data[d] = (price, number(row.get('CapMVRVCur')), number(row.get('CapMrktCurUSD')))
    out = {k: [] for k in ('btc', 'drawdown', 'ma200', 'ratio', 'realized', 'mvrv')}
    high = mean = m2 = n = 0
    sundays = []
    for d, (price, ratio, cap) in sorted(data.items()):
        high = max(high, price)
        out['btc'].append(point(d, price))
        out['drawdown'].append(point(d, 100 * (price / high - 1)))
        if d.weekday() == 6:
            sundays.append(price)
            if len(sundays) >= 200 and d - timedelta(weeks=199) in data:
                window = [data.get(d - timedelta(weeks=i)) for i in range(200)]
                if all(window):
                    out['ma200'].append(point(d, sum(x[0] for x in window) / 200))
        if cap and cap > 0:
            n += 1
            delta = cap - mean
            mean += delta / n
            m2 += delta * (cap - mean)
        if ratio and ratio > 0:
            out['ratio'].append(point(d, ratio))
            out['realized'].append(point(d, price / ratio))
            if cap and cap > 0 and n >= 365 and m2 > 0:
                out['mvrv'].append(point(d, (cap - cap / ratio) / math.sqrt(m2 / n)))
    return out


def coin_data(errors):
    records = list(csv.DictReader(io.StringIO(fetch(ARCHIVE))))
    last = max(d for r in records if (d := day(r['time'][:10])) and number(r.get('PriceUSD')))
    if last < TODAY - timedelta(days=1):
        try:
            # Fetch just the gap. Never use a partial current day.
            start = last + timedelta(days=1)
            while start < TODAY:
                end = min(TODAY, start + timedelta(days=999))
                query = urllib.parse.urlencode(dict(
                    assets='btc', metrics='PriceUSD,CapMrktCurUSD,CapMVRVCur',
                    frequency='1d', page_size=1000, start_time=start, end_time=end))
                extra = json.loads(fetch(COMMUNITY + '?' + query))['data']
                if not extra or not any(number(r.get('PriceUSD')) for r in extra):
                    raise ValueError('Missing BTC prices')
                records.extend(extra)
                start = end
        except (OSError, KeyError, ValueError, TypeError, AttributeError):
            errors.append('Coin Metrics API')
    return bitcoin(records)


def aligned(inputs, transform):
    """Match actual observation dates only, with no interpolation."""
    maps = [{x['date']: x['value'] for x in rows} for rows in inputs]
    common = set.intersection(*(set(m) for m in maps))
    return [{'date': d, 'value': transform(*(m[d] for m in maps))} for d in sorted(common)]


def rate_basket(curves):
    # Compute volatility on the same yield dates for every tenor.
    common = aligned(curves, lambda *xs: xs)
    vols = [rate_vol([dict(date=x['date'], value=x['value'][i]) for x in common])
            for i in range(len(curves))]
    return aligned(vols, lambda *xs: sum(xs) / len(xs))


def build():
    import fundamentals
    key = os.getenv('FRED_API_KEY')
    if not key:
        raise SystemExit('Missing FRED_API_KEY')
    series, errors = {}, []
    for name, (sid, _) in FRED.items():
        try:
            series[name] = fred(name, key)
            print(sid, len(series[name]))
        except (OSError, KeyError, ValueError, TypeError) as exc:
            # Never log request URLs including credentials.
            print(sid, type(exc).__name__)
            errors.append(sid)
        time.sleep(.65)
    if errors:
        print('::error::Incomplete FRED build: ' + ', '.join(errors))
        raise SystemExit('Incomplete FRED build: ' + ', '.join(errors))
    series['liq'] = liquidity(series['fedassets'], series['tga'], series['rrp'])
    series['ratevol'] = rate_vol(series['us10'])
    series['rateBasket'] = rate_basket([series[k] for k in ('us2', 'us5', 'us10', 'us30')])
    series['cpRisk'] = aligned([series['cpa2'], series['cpaa']], lambda a, b: (a - b) * 100)
    series.update(coin_data(errors))
    print('::notice::FRED series: %d. BTC through %s. Warnings: %s' % (len(FRED), series['btc'][-1]['date'], errors))
    if any(len(rows) < 30 for rows in series.values()):
        raise SystemExit('Insufficient derived data')
    try:
        reports = json.loads(fetch(positioning.query(TODAY)))
        cot = positioning.calculate(reports, TODAY)
        if not cot.get('cotGap'):
            raise ValueError('Missing paired observations')
        series.update(cot)
        print(f"::notice::CFTC {len(cot)} series, spread through {cot['cotGap'][-1]['date']}")
    except (OSError, KeyError, TypeError, ValueError):
        errors.append('CFTC TFF')
    research = fundamentals.snapshot(TODAY)
    try:
        research['editions'] = fundamentals.vintage_history(key, TODAY, fetch)
        research['metadata']['editions'] = dict(source='ALFRED CPATAX', frequency='quarter', unit='USD bn SAAR',
                                                horizon=None, published=None)
        print(f"::notice::ALFRED CPATAX {len(research['editions'])} observations across vintages")
    except (OSError, KeyError, ValueError, TypeError):
        research['errors'].append('ALFRED CPATAX')
    write_site(series, errors, research)


def write_site(series, errors, research, site=Path('_site')):
    site.mkdir(exist_ok=True)
    for name in ('index.html', 'style.css', 'app.js', 'providers.js', 'proxy.js', 'composite.js', 'valuation.js', 'fundamentals.js', 'model.js', 'indicators.js', 'local.html', 'local.js'):
        shutil.copyfile(name, site / name)
    for name in ('manifest.json', 'icon.png'):
        if Path(name).exists():
            shutil.copyfile(name, site / name)
    payload = dict(updated=datetime.now(timezone.utc).isoformat(timespec='minutes'),
                   series=series, errors=errors, fundamentals=research)
    (site / 'data.json').write_text(json.dumps(payload, allow_nan=False, separators=(',', ':')))


if __name__ == '__main__':
    build()
