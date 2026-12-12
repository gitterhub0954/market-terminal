"""Public schema checks, separate from simulated tests."""
import json
from urllib.request import urlopen
import positioning
from build import TODAY, fetch


def audit():
    metadata = json.loads(fetch('https://publicreporting.cftc.gov/api/views/gpe5-46if.json'))
    fields = {r['fieldName'] for r in metadata['columns']}
    missing = set(positioning.FIELDS) - fields
    print('::notice::CFTC ' + metadata['name'] + ' ' + str(sorted(f for f in fields if 'nonrept_positions' in f)))
    assert not missing, missing
    rows = json.loads(fetch(positioning.query(TODAY)))
    data = positioning.calculate(rows, TODAY)
    print('::notice::CFTC series ' + str({k: (len(a), a[-1]['date']) for k,a in data.items()}))
    assert len(data['cotGap']) >= 250


if __name__ == '__main__':
    import re
    from html import unescape
    for url in ['https://www.naaim.org/programs/naaim-exposure-index/',
                'https://www.aaii.com/sentimentsurvey',
                'https://www.cftc.gov/MarketReports/CommitmentsofTraders/ExplanatoryNotes/index.htm']:
        try:
            html = unescape(fetch(url))
            text = ' '.join(re.sub('<[^>]+>', ' ', html).split())
            print('::notice::' + url + ' ' + str(re.findall(r'.{0,55}(?:transitioned|historical data|historical results|download data|copyright|institutional|nonreportable).{0,185}',text,re.I)[:6]) + str(re.findall(r'href="([^"]*(?:xls|exposure-index-data)[^"]*)"',html,re.I))[:300])
        except OSError:
            print('::notice::Unavailable ' + url)
    try:
        catalog = json.loads(fetch('https://community-api.coinmetrics.io/v4/catalog-v2/asset-metrics?assets=btc&page_size=1000'))
        print('::notice::' + str(re.findall(r'.{0,25}ETF.{0,50}',str(catalog),re.I)[:10]) + str(catalog)[:190])
    except OSError:
        pass
    audit()
