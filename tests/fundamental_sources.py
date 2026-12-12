"""Public live diagnostics, run separately from offline fixtures."""
from datetime import date

from fundamentals import snapshot, download


def review():
    csv = download('https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv')
    assert csv.startswith(b'Date,SP500,Dividend,Earnings,Consumer Price Index,Long Interest Rate')
    print('::notice::Shiller monthly package, last row ' + csv.decode().strip().splitlines()[-1][:10])
    data = snapshot(date.today())
    print('::notice::Fundamentals missing sources ' + str(data['errors']))
    for key in ('erp', 'survey', 'market'):
        rows = data[key]
        dates = [r['date'] for r in rows]
        assert dates and sorted(set(dates)) == dates, key
        print(f'::notice::{key} {len(rows)} dates through {dates[-1]}')
    assert len(data['sectors']) == 11 and data['profit']['margin'] is not None
    assert all(r['sample'] >= 6 for r in data['sectors'])
    assert all(0 <= abs(r.get('breadth',0)) <= 100 for r in data['survey'])
    assert all(r['published'] <= date.today().isoformat() for r in data['survey'])
    print('::notice::11 industry baskets, ERP and matched panel OK')


if __name__ == '__main__':
    review()
