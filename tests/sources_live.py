"""Check public provider documentation and schemas without collecting licensed quotes."""
import json
import re
import time
from html import unescape
from urllib.request import Request, urlopen


def inspect(url, label, summarize):
    try:
        req = Request(url, headers={'User-Agent':'MarketTerminal research https://github.com/gitterhub0954/market-terminal'})
        with urlopen(req, timeout=12) as res:
            data = res.read(15000000).decode('utf-8', errors='replace')
            summary = summarize(data)
    except Exception as exc:
        summary = f'{type(exc).__name__} {getattr(exc, "code", "")}'
    print('::notice::' + label + ' ' + str(summary)[:2300].replace('%','%25').replace('\n',' ').replace('\r',' '))


def terms(html):
    text = re.sub(r'<(script|style).*?</\1>', ' ', html, flags=re.I|re.S)
    text = ' '.join(unescape(re.sub('<[^>]+>', ' ', text)).split())
    return text[:100] + ' | ' + ' '.join(re.findall(r'.{0,55}(?:redistribut|personal use|disseminat|reproduc|re-publish|republish|internal use|non-commercial|commercial use|permission|prohibit).{0,120}', text, re.I)[:8])


def tags(raw):
    facts = json.loads(raw)['facts']
    return {ns: [key for key in group if re.search('issu|rede|capitalshare|proceeds|repur|subscr|creat',key,re.I)] for ns, group in facts.items()}


if __name__ == '__main__':
    inspect('https://publicreporting.cftc.gov/api/views/gpe5-46if.json','CFTC',lambda s:
            (json.loads(s)['name'], [(c['name'],c['fieldName']) for c in json.loads(s)['columns'][:23]]))
    inspect('https://publicreporting.cftc.gov/resource/gpe5-46if.json?%24select=distinct%20market_and_exchange_names%2Ccftc_contract_market_code',
            'TFF markets',lambda s: [r for r in json.loads(s) if re.search('NASDAQ|RUSSELL|S&P|DJIA|VIX|DOW|VOLATILITY',str(r),re.I)])
    for cik in ('0001980994','0001852317','0001869699'):
        inspect('https://data.sec.gov/api/xbrl/companyfacts/CIK'+cik+'.json',cik,tags)
        time.sleep(1)
    inspect('https://www.cboe.com/terms/','Cboe',terms)
    inspect('https://www.naaim.org/programs/naaim-exposure-index/','NAAIM',terms)
    inspect('https://www.aaii.com/sentimentsurvey','AAII',terms)
    inspect('https://sentimentrader.com/terms','SentimenTrader',terms)
    inspect('https://www.cnn.com/markets/fear-and-greed','CNN',terms)
