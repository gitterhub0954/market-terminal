"""Public data checks (manual run only). No respondent IDs or credentials logged."""
from datetime import date
from fundamentals import snapshot, download
import json
import re
import html


def review():
    urls = ['https://www.philadelphiafed.org/surveys-and-data/cprof','https://fred.stlouisfed.org/series/CPATAX']
    for url in urls:
        text=' '.join(html.unescape(re.sub('<[^>]*>', ' ',download(url).decode('utf8','ignore'))).split())
        i=text.find('Billions of dollars') if 'cprof' in url else text.find('Corporate Profits')
        print('::notice::Definition '+text[i:i+460].replace('%','%25'))
    data = snapshot(date.today())
    for key in ('sectors','errors','profit','market','erp','survey'):
        value = data.get(key)
        subset = value
        if value and key == 'erp':
            subset = [[r['date'], round(r['erp'], 4)] for r in value[-85:]]
        if value and key=='survey':
            subset = value[-6:]
        print('::notice::Audit '+key+' '+str(len(value or []))+' '+json.dumps(subset,ensure_ascii=False,separators=(',',':')))


if __name__ == '__main__':
    review()
