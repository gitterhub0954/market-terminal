"""One-off review of public documentation and download formats on the build runner."""
import html
import re
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor

URLS = {
    'dam':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datacurrent.html',
    'hist':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/data.html',
    'damhelp':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datalinks.html',
    'histimpl':'https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPbymonth.xlsx',
    'impl':'https://pages.stern.nyu.edu/~adamodar/pc/implprem/implprem.xls',
    'philly':'https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/survey-of-professional-forecasters',
    'faq':'https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/spf-faqs',
    'phillyterms':'https://www.philadelphiafed.org/disclaimer',
    'yardeni':'https://yardeni.com/copyright',
    'nyu':'https://pages.stern.nyu.edu/~adamodar/',
    'factset':'https://insight.factset.com/',
    'factterms':'https://www.factset.com/legal',
    'bea':'https://www.bea.gov/about/policies-and-information/data-dissemination-practices',
    'shiller':'https://shillerdata.com/',
    'fred':'https://fred.stlouisfed.org/series/CP',
    'fed':'https://www.federalreserve.gov/disclaimer.htm',
    'spfdata':'https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/spf-data-files',
    'ssga':'https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy',

}


def check(item):
    key, url = item
    try:
        req = Request(url, headers={'User-Agent':'Market-Terminal/0.8 gitterhub0954@users.noreply.github.com'})
        with urlopen(req, timeout=16) as res:
            if key in ['histimpl','impl']:
                return key+' '+str(res.status)+' '+str(res.headers.get('Content-Type'))+' '+repr(res.read(6))
            data = res.read(1800000).decode('utf-8','replace')
        title = re.search('<title[^>]*>(.*?)</title>',data,re.I|re.S)
        body = re.sub(r'<(style|script).*?</\1>', '', data, flags=re.I|re.S)
        text = ' '.join(html.unescape(re.sub('<[^>]*>', ' ',body)).split())
        terms = re.findall(r'.{0,55}(?:redistribut|permission|acknowledg|commercial use|may use|free to use|copyrighted|reproduc|use of (?:my|this) data).{0,125}',text,re.I)
        links = re.findall(r'href=["\x27]([^"\x27]+)',data,re.I)
        include = r'disclaim|legal|terms|copyright|profits|all-data|data-files|spf-.*data|meanlevel|permission|historical-data|[Ii]mplprem|ERPbymonth|histimpl|datafaq|margin.xls|/pe.xls|/peg.xls|/faq|historicalimpl|datafile/impl|earnings-insight'
        filtered=list(dict.fromkeys(l for l in links if re.search(include,l,re.I) and not l.endswith('.css')))
        more=re.findall(r'.{0,55}(?:use the data|data usage|attribution|cite|citing|public domain|corporate profits|[Ff]ree to|limitations on use).{0,135}',text,re.I)
        return ' '.join([key,(title.group(1).strip() if title else '')[:90],str(terms[:3]),str(more[:4]),str(filtered[:18]), (text[:700] if key in ['dam','hist','faq','nyu'] else '')])
    except Exception as exc:
        return key+' '+str(exc)[:90]


def review():
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(check,URLS.items()))
    for i in range(0,len(results),4):
        print('::notice::Providers '+(' | '.join(results[i:i+4])).replace('%','%25').replace('\n',' ').replace('\r',' '))

