"""One-off review of public documentation and download formats on the build runner."""
import html
import re
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor

URLS = {
    'shiller':'https://www.econ.yale.edu/~shiller/data.htm',
    'shiller-new':'https://shillerdata.com/',
    'dam':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datacurrent.html',
    'historical':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/data.html',
    'faq':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafaq.html',
    'histimpl':'https://pages.stern.nyu.edu/~adamodar/pc/implprem/histimpl.xls',
    'factset':'https://insight.factset.com/tag/earnings',
    'sp':'https://www.spglobal.com/spdji/en/indices/equity/sp-500/',
    'yardeni':'https://yardeni.com/',
    'sec':'https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets',
    'bea':'https://www.bea.gov/help/faq/1016',
    'fed':'https://www.federalreserve.gov/releases/z1/',
    'spy':'https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy',
    'qqq':'https://www.invesco.com/qqq-etf/en/home.html',
    'philly':'https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/survey-of-professional-forecasters',
    'phillyterms':'https://www.philadelphiafed.org/terms-of-use',
    'secapi':'https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json',
    'spf':'https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/cprof',
    'spfx':'https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/survey-of-professional-forecasters/data-files/files/meanlevel.xlsx',
    'nyu':'https://pages.stern.nyu.edu/~adamodar/',
    'fred':'https://fred.stlouisfed.org/series/NCBEILQ027S',
}


def check(item):
    key, url = item
    try:
        req = Request(url, headers={'User-Agent':'Market-Terminal/0.8 gitterhub0954@users.noreply.github.com'})
        with urlopen(req, timeout=16) as res:
            if key in ['histimpl','spfx','secapi']:
                return key+' '+str(res.status)+' '+str(res.headers.get('Content-Type'))+' '+repr(res.read(6))
            data = res.read(1800000).decode('utf-8','replace')
        title = re.search('<title[^>]*>(.*?)</title>',data,re.I|re.S)
        body = re.sub(r'<(style|script).*?</\1>', '', data, flags=re.I|re.S)
        text = ' '.join(html.unescape(re.sub('<[^>]*>', ' ',body)).split())
        terms = re.findall(r'.{0,55}(?:redistribut|permission|acknowledg|commercial use|may use|free to use|copyrighted|reproduc|use of (?:my|this) data).{0,125}',text,re.I)
        links = re.findall(r'href=["\x27]([^"\x27]*(?:[Tt]erms|[Cc]opyright|[Cc]prof|[Mm]eanlevel|[Ff][Aa][Qq]|[Ll]egal|[Ii]mplprem)[^"\x27]*)',data)
        return ' '.join([key,(title.group(1).strip() if title else '')[:90],str(terms[:5]),str(links[:4])])
    except Exception as exc:
        return key+' '+str(exc)[:90]


def review():
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(check,URLS.items()))
    for i in range(0,len(results),6):
        print('::notice::Providers '+(' | '.join(results[i:i+6])).replace('%','%25').replace('\n',' ').replace('\r',' '))

