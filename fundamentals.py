"""Public aggregate research data only. No raw filings, quotes or survey participants in the site."""
import io
import json
import math
import re
import time
from collections import defaultdict
from datetime import date, datetime, timezone
from statistics import median
from urllib.request import urlopen

import openpyxl
import xlrd

NYU = 'https://pages.stern.nyu.edu/~adamodar/pc/'
SPF = 'https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/'
ERP = NYU + 'implprem/ERPbymonth.xlsx'
SURVEY = SPF + 'data-files/files/Individual_CPROF.xlsx'
CALENDAR = SPF + 'spf-release-dates.txt'


def download(url):
    with urlopen(url, timeout=24) as response:
        payload = response.read(12_000_001)
    if len(payload) > 12_000_000:
        raise ValueError('Oversized workbook')
    return payload


def numeric(value):
    if type(value) in (float, int) and math.isfinite(value):
        return value


def positive(value):
    if numeric(value) is not None and value > 0:
        return value


def peg(pe, rate):
    """Growth must be a positive, economically meaningful annual percentage."""
    if positive(pe) and positive(rate) and 1 <= rate <= 100:
        return pe / rate


def xlsx(raw, sheet):
    workbook = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True, keep_links=False)
    try:
        table = workbook[sheet] if sheet else workbook.worksheets[0]
        rows = table.values
        headers = [str(x).strip() for x in next(rows)]
        for row in rows:
            yield dict(zip(headers, row))
    finally:
        workbook.close()


def premium(raw, today):
    observations = {}
    for row in xlsx(raw, 'Historical ERP'):
        stamp, rate = row['Start of month'], numeric(row['ERP (T12m)'])
        if isinstance(stamp, datetime):
            stamp = stamp.date()
        if not isinstance(stamp, date) or stamp > today or rate is None:
            continue
        if stamp.day != 1 or abs(rate) > .5 or stamp in observations:
            raise ValueError('Unexpected ERP date or unit')
        observations[stamp] = dict(date=stamp.isoformat(), erp=100 * rate)
    if len(observations) < 60:
        raise ValueError('Insufficient ERP history')
    return [observations[t] for t in sorted(observations)]


def releases(text):
    """Keep actual news dates only, never the deadline or an estimated lag."""
    result = {}
    stamp = r'(\d{1,2}/\d{1,2}/\d{2,4})\**'
    year = None
    for line in text.splitlines():
        match = re.match(r'^\s*(?:(\d{4})\s+)?Q([1-4])\s+' + stamp + r'\s+' + stamp, line)
        if not match:
            continue
        y, q, _, news = match.groups()
        year = int(y) if y else year
        if not year or year < 2006:
            continue
        month, day, published_year = map(int, news.split('/'))
        if published_year in (year, year % 100):
            result[year, int(q)] = date(year, month, day)
    return result


def survey(records, calendar, today):
    """Anonymous cross-sectional medians and matched annual forecast changes."""
    panels = defaultdict(dict)
    for row in records:
        y, q, person = row['YEAR'], row['QUARTER'], row['ID']
        if (y, q) not in calendar or calendar[y, q] > today or person is None:
            continue
        key = (int(y), int(q))
        if person in panels[key]:
            raise ValueError('Duplicate respondent')
        panels[key][person] = row

    def med(panel, field):
        xs = [r[field] for r in panel.values() if positive(r[field])]
        return median(xs) if len(xs) >= 5 else None

    history = []
    for (year, quarter), panel in sorted(panels.items()):
        current, following = med(panel, 'CPROFA'), med(panel, 'CPROFB')
        if not current or not following:
            continue
        release = calendar[year, quarter].isoformat()
        result = dict(date=release, published=release, survey=f'{year} Q{quarter}', target=year,
                      current=current, following=following, growth=100*(following/current-1),
                      quarters=[med(panel, f'CPROF{i}') for i in range(1, 7)])
        for lag in (1, 4):
            previous_year, offset = divmod(year * 4 + quarter - 1 - lag, 4)
            previous = panels.get((previous_year, offset+1), {})
            field = 'CPROFA' if previous_year == year else 'CPROFB'
            base = med(previous, field)
            if not base:
                continue
            result['change' + str(3*lag)] = 100 * (current / base - 1)
            if lag == 1:
                pairs = [(r['CPROFA'], previous[k][field]) for k, r in panel.items()
                         if k in previous and positive(r['CPROFA']) and positive(previous[k][field])]
                if len(pairs) >= 5:
                    up = sum(a > b for a,b in pairs)
                    down = sum(a < b for a,b in pairs)
                    result.update(up=up, down=down, count=len(pairs), breadth=100*(up-down)/len(pairs))
        history.append(result)
    return history


# Fixed, disclosed industry baskets. Never map an individual company's data to an index.
BASKETS = {
    'Technologie': ['Semiconductor', 'Computers/Peripherals', 'Computer Services',
                    'Software (System & Application)', 'Semiconductor Equip'],
    'Kommunikation': ['Broadcasting', 'Cable TV', 'Entertainment', 'Telecom. Services', 'Telecom (Wireless)'],
    'Zyklischer Konsum': ['Apparel', 'Auto & Truck', 'Restaurant/Dining', 'Homebuilding', 'Retail (General)'],
    'Basiskonsum': ['Beverage (Soft)', 'Food Processing', 'Household Products', 'Tobacco', 'Retail (Grocery and Food)'],
    'Energie': ['Oil/Gas (Integrated)', 'Oil/Gas (Production and Exploration)', 'Oilfield Svcs/Equip.'],
    'Finanzen': ['Bank (Money Center)', 'Banks (Regional)', 'Insurance (General)', 'Insurance (Life)',
                 'Brokerage & Investment Banking'],
    'Gesundheit': ['Drugs (Pharmaceutical)', 'Drugs (Biotechnology)', 'Healthcare Products',
                   'Healthcare Support Services', 'Hospitals/Healthcare Facilities'],
    'Industrie': ['Machinery', 'Aerospace/Defense', 'Transportation', 'Electrical Equipment', 'Engineering/Construction'],
    'Grundstoffe': ['Chemical (Basic)', 'Chemical (Specialty)', 'Steel', 'Metals & Mining', 'Paper/Forest Products'],
    'Immobilien': ['R.E.I.T.', 'Real Estate (Development)', 'Real Estate (Operations & Services)'],
    'Versorger': ['Power', 'Utility (General)', 'Utility (Water)'],
}


def industry_table(raw):
    book = xlrd.open_workbook(file_contents=raw)
    sheet = book.sheet_by_name('Industry Averages') if 'Industry Averages' in book.sheet_names() else book.sheet_by_index(0)
    stamp, headers, values = None, None, {}
    for cells in sheet.get_rows():
        fields = [c.value if c.ctype != xlrd.XL_CELL_ERROR else None for c in cells]
        first = ' '.join(str(fields[0]).split())
        if first.lower().startswith('date updated') and numeric(fields[1]):
            stamp = xlrd.xldate_as_datetime(fields[1], book.datemode).date()
        if first == 'Industry Name':
            headers = [' '.join(str(f).lower().split()) for f in fields]
        elif headers and first:
            values[first] = dict(zip(headers, fields))
    if not stamp or 'Total Market' not in values:
        raise ValueError('Missing industry table or analysis date')
    return stamp, values


def annual(raw):
    stamp, table = industry_table(raw)
    total = table['Total Market']
    if not {'trailing pe', 'forward pe'} <= total.keys():
        raise ValueError('Missing multiples')
    result = dict(date=stamp.isoformat(), trailing=positive(total['trailing pe']),
                  forward=positive(total['forward pe']))
    groups = {}
    for name, industries in BASKETS.items():
        group = {}
        for label, key in [('forward pe','forward'),('trailing pe','trailing'),
                           ('expected growth - next 5 years','growth')]:
            values = [numeric(table.get(industry, {}).get(label)) for industry in industries]
            good = [v for v in values if v is not None and (key == 'growth' or v > 0)]
            if len(good) > len(industries)/2:
                group[key] = median(good) * (100 if key=='growth' else 1)
        groups[name] = group
    return result, groups


def profitability(margin, history, groups):
    total = history['Total Market']
    def percent(row, prefix):
        key = next((k for k in row if k.startswith(prefix)), None)
        v = numeric(row.get(key))
        return 100*v if v is not None else None
    growth = percent(total, 'expected growth in eps')
    earnings = percent(total, 'cagr in net income')
    revenue = percent(total, 'cagr in revenues')
    for name, industries in BASKETS.items():
        margins = [percent(margin.get(i,{}), 'net margin') for i in industries]
        valid = [x for x in margins if x is not None]
        if len(valid) > len(industries)/2:
            groups[name]['margin'] = median(valid)
    return dict(margin=percent(margin['Total Market'], 'net margin'), epsGrowth=growth,
                earnings=earnings, revenue=revenue,
                difference=earnings-revenue if None not in (earnings,revenue) else None)


def sector_ranks(groups, earlier):
    for name, group in groups.items():
        curr = group.get('trailing')
        history = [g[name]['trailing'] for g in earlier if g[name].get('trailing')]
        group['sample'] = len(history)
        if curr and len(history) >= 6:
            group['percentile'] = 100*sum(1 if v<curr else .5 if v==curr else 0 for v in history)/len(history)
        group['peg'] = peg(curr, group.get('growth'))


def snapshot(today, fetch=download):
    failed = []
    def source(name, reader):
        try:
            return reader()
        except Exception as exc:
            # Optional feeds must not interrupt the existing dashboard. Do not log request data.
            failed.append(name)
            print(f'::warning::Fundamentals {name} {type(exc).__name__}')
            return None

    data = dict(retrieved=datetime.now(timezone.utc).isoformat(timespec='seconds'), errors=failed,
                metadata={
                    'erp': dict(source=ERP, frequency='month', unit='%', horizon='implied T12m', published=None),
                    'survey': dict(source=SURVEY, calendar=CALENDAR, frequency='quarter', unit='USD bn SAAR',
                                   derivedUnits=dict(growth='%', change3='%', change12='%', breadth='%',
                                                     up='people', down='people', count='people'),
                                   horizon='CPROFA year, CPROFB year+1, CPROF1..6 Q-1..Q+4'),
                    'market': dict(source=NYU+'datasets/pedata.xls', frequency='year', unit='x',
                                   horizon='trailing / next four quarters', published=None),
                    'profit': dict(source=[NYU+'datasets/'+k+'.xls' for k in ('margin','histgr')], frequency='year',
                                   unit='%', horizon='5y CAGR historical and expected', published=None)},
                pointInTime=False)
    data['erp'] = source('ERP', lambda: premium(fetch(ERP), today)) or []
    data['survey'] = source('SPF', lambda: survey(xlsx(fetch(SURVEY), None),
                                                releases(fetch(CALENDAR).decode('latin1')), today)) or []
    latest = source('PE', lambda: annual(fetch(NYU+'datasets/pedata.xls')))
    if latest and latest[0]['date'] <= today.isoformat():
        current, groups = latest
        market, prior = {}, {}
        year = int(current['date'][:4])
        # Archived filenames refer to the prior year. Validate the workbook date itself.
        data['metadata']['market']['archive'] = {}
        for y in range(year-11, year-1):
            time.sleep(.35)
            old = source('PE'+str(y), lambda: annual(fetch(NYU+f'archives/pedata{y%100:02}.xls')))
            if old and int(old[0]['date'][:4]) < year:
                dated, sectors = old
                market[dated['date']] = dated
                prior[dated['date']] = sectors
                data['metadata']['market']['archive'][dated['date']] = NYU+f'archives/pedata{y%100:02}.xls'
        data['market'] = [market[k] for k in sorted(market)] + [current]
        sector_ranks(groups, prior.values())
        def margins():
            m, g = [industry_table(fetch(NYU+'datasets/'+k+'.xls')) for k in ('margin','histgr')]
            if m[0].year != year or g[0].year != year or max(m[0],g[0]) > today:
                raise ValueError('Different vintages')
            return dict(date=max(m[0],g[0]).isoformat(), **profitability(m[1],g[1],groups))
        data['profit'] = source('Profit', margins)
        data['metadata']['sectors'] = dict(source=['market','profit'], frequency='year',
            units={'trailing':'x','forward':'x','margin':'%','growth':'% p.a.','peg':'x','percentile':'rank'},
            horizon='trailing / next four quarters / expected EPS growth 5y', published=None)
        data['sectors'] = [dict(name=k, date=current['date'], industries=BASKETS[k], **v) for k,v in groups.items()]
    return data


def vintages(rows, today):
    """ALFRED validity intervals describe the database edition, not release timestamps."""
    result = []
    for row in rows:
        try:
            obs = date.fromisoformat(row['date'])
            start = date.fromisoformat(row['realtime_start'])
            end = date.fromisoformat(row['realtime_end'])
            value = float(row['value'])
        except (ValueError, KeyError, TypeError):
            continue
        if not math.isfinite(value) or not obs <= start <= today or start > end:
            continue
        result.append(dict(date=obs.isoformat(), validFrom=start.isoformat(), validTo=end.isoformat(), value=value))
    return sorted(result, key=lambda x:(x['date'],x['validFrom']))


def vintage_history(key, today, fetch, sid='CPATAX'):
    from urllib.parse import urlencode
    params = urlencode(dict(series_id=sid, api_key=key, file_type='json', output_type=1,
                            realtime_start='2006-01-01', realtime_end=today.isoformat(),
                            observation_start='2006-01-01', limit=100000))
    data = json.loads(fetch('https://api.stlouisfed.org/fred/series/observations?' + params))
    if len(data['observations']) != data['count']:
        raise ValueError('Truncated revision history')
    return vintages(data['observations'], today)
