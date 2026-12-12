"""Read-only manual audit of FRED series definitions, including linked indicators."""
import json
import os
import time
from urllib.parse import urlencode

from build import FRED, fetch

REFERENCE_ONLY = ('VIXCLS', 'BAMLH0A0HYM2', 'BAMLC0A0CM', 'BAMLH0A3HYC', 'BAMLH0A2HYB')


def metadata(sid):
    params = urlencode(dict(series_id=sid, api_key=os.environ['FRED_API_KEY'], file_type='json'))
    data = json.loads(fetch('https://api.stlouisfed.org/fred/series?' + params))
    row, = data['seriess']
    if row['id'] != sid:
        raise ValueError('Different series returned')
    return ' | '.join(row[k] for k in ('id', 'title', 'units', 'frequency', 'seasonal_adjustment_short'))


if __name__ == '__main__':
    errors = []
    for sid in [entry[0] for entry in FRED.values()] + list(REFERENCE_ONLY):
        try:
            description = metadata(sid)
        except (OSError, KeyError, TypeError, ValueError) as exc:
            # URLs include the API key. Don't print exceptions or response bodies.
            errors.append(sid)
            print(f'::warning::{sid} {type(exc).__name__}')
        else:
            print('::notice::' + description.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A'))
        time.sleep(.65)
    if errors:
        raise SystemExit('Missing metadata for ' + ', '.join(errors))
