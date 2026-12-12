"""One-off review of public documentation and download formats on the build runner."""
import html
import re
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor

URLS = {
    'dam':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datacurrent.html',
    'hist':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/histimpl.html',
    'usage':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datausage.html',
    'rules':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datarules.html',
    'about':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html',
    'pe':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/pedata.html',
    'margin':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/margin.html',
    'philly':'https://www.philadelphiafed.org/surveys-and-data/data-files',
    'terms':'https://www.philadelphiafed.org/about-us/terms-of-use',
    'spf':'https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/survey-of-professional-forecasters',
    'legal':'https://www.philadelphiafed.org/about-us',
    'rates':'https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPbymonth.xlsx',
    'factset':'https://go.factset.com/legal-statement',
    'annual':'https://pages.stern.nyu.edu/~adamodar/pc/datasets/histimpl.xls',
    'federal':'https://www.federalreserve.gov/data/financial-stability-report-data.htm',

}


def check(item):
    key, url = item
    try:
        req = Request(url, headers={'User-Agent':'Market-Terminal/0.8 gitterhub0954@users.noreply.github.com'})
        with urlopen(req, timeout=16) as res:
            if key=='annual':return key+' '+str(res.headers.get('Content-Type'))+' '+repr(res.read(6))
            if key=='rates':
                from zipfile import ZipFile
                from io import BytesIO
                import xml.etree.ElementTree as ET
                z=ZipFile(BytesIO(res.read()))
                ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
                strings=[''.join(n.itertext()) for n in ET.fromstring(z.read('xl/sharedStrings.xml'))]
                return key+' '+str([x for x in strings if not re.search(r'\d\d\d\d',x)][:35])[:1600]+str([n.get('name') for n in ET.fromstring(z.read('xl/workbook.xml')).iter(ns+'sheet')])
            data = res.read(1800000).decode('utf-8','replace')
        title = re.search('<title[^>]*>(.*?)</title>',data,re.I|re.S)
        body = re.sub(r'<(style|script).*?</\1>', '', data, flags=re.I|re.S)
        text = ' '.join(html.unescape(re.sub('<[^>]*>', ' ',body)).split())
        terms = re.findall(r'.{0,55}(?:redistribut|permission|acknowledg|commercial use|may use|free to use|copyrighted|reproduc|use of (?:my|this) data).{0,125}',text,re.I)
        links = re.findall(r'href=["\x27]([^"\x27]+)',data,re.I)
        include = r'disclaim|legal|terms|copyright|policies|policy-and|profits|all-data|spf-|meanlevel|permission|historical-data|[Ii]mplprem|ERPbymonth|histimpl|usage|rule|aboutdata|margin.xls|pe[data.]+|/peg.xls|/faq|historicalimpl|datafile/impl|earnings-insight'
        filtered=list(dict.fromkeys(l.split('?')[0] for l in links if re.search(include,l,re.I) and not l.endswith('.css')))
        if key=='dam':filtered=links[:12]+filtered
        if key in ['philly','spf','legal']:filtered+=links[-18:]
        return ' '.join([key,(title.group(1).strip() if title else '')[:90],str(terms[:3]),str(filtered[:30])[:1500], (text[:1700] if key in ['usage','rules'] else text[:450] if key in ['hist','pe','margin'] else '')])
    except Exception as exc:
        return key+' '+str(exc)[:90]


def review():
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(check,URLS.items()))
    for i in range(0,len(results),4):
        print('::notice::Providers '+(' | '.join(results[i:i+4])).replace('%','%25').replace('\n',' ').replace('\r',' '))

