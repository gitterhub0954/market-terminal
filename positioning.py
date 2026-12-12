"""Public CFTC TFF futures-only data. All rolling windows end at the report date."""
from collections import defaultdict
from datetime import date, timedelta
from math import isfinite
from urllib.parse import urlencode

ENDPOINT = 'https://publicreporting.cftc.gov/resource/gpe5-46if.json'
SP = '13874A'
INDICES = (SP, '209742', '124603', '33874A')
SECTORS = {
    'staples': '138748', 'energy': '138749', 'financials': '13874C',
    'utilities': '13874J', 'tech': '13874I', 'health': '13874E', 'industry': '13874F'
}
VIX = '1170E1'
BTC = '133741'
FIELDS = ('cftc_contract_market_code', 'report_date_as_yyyy_mm_dd', 'open_interest_all',
          'asset_mgr_positions_long', 'asset_mgr_positions_short',
          'nonrept_positions_long_all', 'nonrept_positions_short_all',
          'lev_money_positions_long', 'lev_money_positions_short')


def query(today):
    codes = ','.join(f"'{c}'" for c in (*INDICES, VIX, BTC, *SECTORS.values()))
    start = today - timedelta(weeks=600)
    return ENDPOINT + '?' + urlencode({
        '$select': ','.join(FIELDS),
        '$where': f"cftc_contract_market_code in ({codes}) AND report_date_as_yyyy_mm_dd >= '{start}'",
        '$limit': 10000, '$order': 'report_date_as_yyyy_mm_dd ASC,cftc_contract_market_code ASC'
    })


def net(row, group, oi):
    suffix = '_all' if group == 'nonrept' else ''
    values = []
    for side in ('long', 'short'):
        raw = row.get(f'{group}_positions_{side}{suffix}')
        if isinstance(raw, bool) or not isinstance(raw, (str, int)) or not str(raw).isdigit():
            return None
        if int(raw) > oi:
            return None
        values.append(int(raw))
    return values[0] - values[1]


def rank(v, history):
    return 100 * sum(1 if x < v else .5 if x == v else 0 for x in history) / len(history)


def common_windows(*inputs):
    """Only earlier dates shared by all required inputs can enter a rank."""
    dates = sorted(set.intersection(*(set(data) for data in inputs)))
    for i, d in enumerate(dates):
        try:
            cutoff = d.replace(year=d.year - 5)
        except ValueError:  # February 29
            cutoff = date(d.year - 5, 2, 28)
        past = [t for t in dates[:i] if t >= cutoff]
        if len(past) >= 250:
            yield d, past


def rank_history(managers, small, funds):
    """E-mini proxy. Its optional funds line is independent of the VIX contract."""
    result = []
    for d, past in common_windows(managers, small):
        a = rank(managers[d], [managers[t] for t in past])
        b = rank(small[d], [small[t] for t in past])
        # Optional series may have holes. Never change the primary paired sample.
        fund_history = [funds[t] for t in past if t in funds]
        c = rank(funds[d], fund_history) if d in funds and len(fund_history) >= 250 else None
        result.append(dict(date=d.isoformat(), managers=a, small=b, funds=c, value=a-b))
    return result


def composite(a, b, v):
    """The spread is fully represented by the first two contributions."""
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x <= 100
               for x in (a, b, v)):
        raise ValueError('Invalid positioning rank')
    parts = [.8 * (a - 50), .8 * (50 - b), .2 * (100 - 2 * v)]
    return dict(managers=a, small=b, vix=v, parts=parts, value=sum(parts))


def composite_history(managers, small, vix):
    inputs = (managers, small, vix)
    result = []
    for d, past in common_windows(*inputs):
        ranks = [rank(data[d], [data[t] for t in past]) for data in inputs]
        result.append(dict(date=d.isoformat(), **composite(*ranks)))
    return result


def weeks(series, d, length):
    """Match ISO report weeks even when a holiday moves a report day."""
    dates = [t for t in series if d - timedelta(weeks=length) < t <= d]
    window = {t.isocalendar()[:2]: series[t] for t in dates}
    keys = [(d - timedelta(weeks=i)).isocalendar()[:2] for i in range(length)]
    if all(k in window for k in keys):
        return [window[k] for k in keys]


def breadth(indices):
    result = defaultdict(dict)
    for d in sorted(set.intersection(*(set(data) for data in indices))):
        for size in (10, 40, 53):
            windows = [weeks(data, d, size) for data in indices]
            if not all(windows):
                continue
            if size == 53:
                result['posExtremes'][d] = sum((x[0] > max(x[1:])) - (x[0] < min(x[1:])) for x in windows)
            else:
                result[f'posAbove{size}'][d] = 100 * sum(x[0] > sum(x) / size for x in windows) / len(indices)
        # Net participation over four weeks. No chaining across missing reports.
        changes = [weeks(data, d, 5) for data in indices]
        if all(changes):
            result['posNet'][d] = sum((x[0] > x[-1]) - (x[0] < x[-1]) for x in changes)
    return result


def calculate(rows, today):
    if not isinstance(rows, list) or not rows or len(rows) >= 10000:
        raise ValueError('Missing or truncated CFTC response')
    groups = defaultdict(dict)
    seen = set()
    for row in rows:
        try:
            code = row['cftc_contract_market_code']
            d = date.fromisoformat(row['report_date_as_yyyy_mm_dd'][:10])
            raw = row['open_interest_all']
            if not str(raw).isdigit() or int(raw) <= 0 or d > today:
                continue
            oi = int(raw)
        except (ValueError, KeyError, TypeError):
            continue
        if (code, d) in seen:
            raise ValueError('Duplicate CFTC contract/date')
        seen.add((code, d))
        for group in ('asset_mgr', 'nonrept', 'lev_money'):
            value = net(row, group, oi)
            if value is not None:
                groups[code, group][d] = 100 * value / oi

    am = groups[SP, 'asset_mgr']
    small = groups[SP, 'nonrept']
    result = breadth([groups[code, 'asset_mgr'] for code in INDICES])
    result.update(cotManagers=am, cotSmall=small, vixFunds=groups[VIX, 'lev_money'],
                  btcManagers=groups[BTC, 'asset_mgr'])
    paired = rank_history(am, small, groups[SP, 'lev_money'])
    for name, code in SECTORS.items():
        data = groups[code, 'asset_mgr']
        for d in data:
            window = weeks(data, d, 5)
            if window:
                result[name][d] = window[0] - window[-1]
    series = {key: [{'date': d.isoformat(), 'value': v} for d, v in sorted(data.items()) if isfinite(v)]
            for key, data in result.items() if data}
    if paired:
        series['cotGap'] = paired
    history = composite_history(am, small, groups[VIX, 'lev_money'])
    if history:
        series['positioning'] = history
    return series
