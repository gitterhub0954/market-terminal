"""Live audit of publicly usable, derived aggregate metrics. No individual forecasts."""
from datetime import date
from fundamentals import snapshot, CALENDAR, download
import json


def review():
    data = snapshot(date.today())
    calendar = download(CALENDAR).decode('latin1')
    pos = calendar.find('2026')
    print('::notice::Calendar '+repr(calendar[pos-260:pos+280]))
    for key in ('erp','survey','market','profit','sectors','errors'):
        value = data.get(key)
        subset = value
        if value and key == 'erp':
            subset = [[r['date'], round(r['erp'], 4)] for r in value[-85:]]
        if value and key=='survey':
            subset = value[-6:]
        print('::notice::Audit '+key+' '+str(len(value or []))+' '+json.dumps(subset,ensure_ascii=False,separators=(',',':')))
