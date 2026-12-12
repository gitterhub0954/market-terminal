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


def naaim(html):
    text = ' '.join(unescape(re.sub('<[^>]+>', ' ', html)).split())
    start = text.find('Express permission')
    import zipfile
    import io
    from urllib.parse import urljoin
    links = re.findall(r'href=["\']([^"\']+\.xlsx?)',html,re.I)
    print('::notice::NAAIM', text[start-600:start+140], links)
    print('::notice::NAAIM method',re.findall(r'.{0,80}(?:Wednesday|average exposure|equity exposure).{0,110}',text)[:6])
    if links:
        url = urljoin('https://www.naaim.org/',links[0])
        if url.startswith(('https://naaim.org/', 'https://www.naaim.org/')):
            with urlopen(url, timeout=15) as res, zipfile.ZipFile(io.BytesIO(res.read())) as z:
                return z.read('xl/workbook.xml').decode().split('<sheets>')[-1][:350], re.findall('<t[^>]*>([^<>]+)</t>',z.read('xl/sharedStrings.xml').decode())[:24], re.findall('<row [^>]+>(.*?)</row>',z.read('xl/worksheets/sheet1.xml').decode())[:2]


def markets(data):
    return [(r['cftc_contract_market_code'],r['market_and_exchange_names'].split(' - ')[0],r['n'],r['d'][:10])
            for r in json.loads(data) if re.search('S&P|VIX|VOLATILITY|NASDAQ|DJIA|BITCOIN|RUSSELL 2000',r['market_and_exchange_names'],re.I)]


if __name__ == '__main__':
    from urllib.parse import urlencode
    q = urlencode({'$select':'cftc_contract_market_code,market_and_exchange_names,count(*) as n,max(report_date_as_yyyy_mm_dd) as d',
                   '$group':'cftc_contract_market_code,market_and_exchange_names',
                   '$where':"report_date_as_yyyy_mm_dd > '2020-01-01'"})
    inspect('https://publicreporting.cftc.gov/resource/gpe5-46if.json?'+q,'CFTC universe',markets)
    inspect('https://www.naaim.org/programs/naaim-exposure-index/','XLS',naaim)
    inspect('https://www.aaii.com/terms','AAII',terms)
    inspect('https://www.cnn.com/terms','CNN',terms)
    inspect('https://fred.stlouisfed.org/series/BAMLH0A0HYM2','ICE',terms)
    inspect('https://community-api.coinmetrics.io/v4/catalog-v2/asset-metrics?assets=btc&page_size=1000','BTC ETF metrics',
            lambda s:[r['metric'] for r in json.loads(s)['data'] if 'ETF' in r['metric']])
