"""One-off review of public documentation and download formats on the build runner."""
import html
import re
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor

URLS = {
    'dam':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datacurrent.html',
    'about':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html',
    'pe':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/pedata.html',
    'margin':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/margin.html',
    'philly':'https://www.philadelphiafed.org/surveys-and-data/data-files',
    'peg':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/peg.html',
    'histgr':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/histgr.html',
    'rates':'https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPbymonth.xlsx',
    'spf':'https://www.philadelphiafed.org/surveys-and-data/cprof',
    'doc':'https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/spf-release-dates.txt',
    'aboutus':'https://www.philadelphiafed.org/about-us/privacy-notice',
    'archived':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/dataarchived.html',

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
                root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
                def cell(c):
                    val=c.findtext(ns+'v')
                    return c.get('r')+' '+str(strings[int(val)] if val and c.get('t')=='s' else val)
                vals=[[cell(c) for c in r.iter(ns+'c') if c.findtext(ns+'v')] for r in root.iter(ns+'row')]
                vals=[r for r in vals if r]
                return key+' '+str(vals[:3])[:900]+' '+str(vals[-3:])[-950:]
            data = res.read(1800000).decode('utf-8','replace')
        title = re.search('<title[^>]*>(.*?)</title>',data,re.I|re.S)
        body = re.sub(r'<(style|script).*?</\1>', '', data, flags=re.I|re.S)
        text = ' '.join(html.unescape(re.sub('<[^>]*>', ' ',body)).split())
        terms = re.findall(r'.{0,55}(?:redistribut|permission|acknowledg|commercial use|may use|free to use|copyrighted|reproduc|use of (?:my|this) data).{0,125}',text,re.I)
        links = re.findall(r'href=["\x27]([^"\x27]+)',data,re.I)
        if key=='about':return text[text.find('at making rules')-100:text.find('at making rules')+2200]
        if key in ['pe','margin','histgr','peg']:return key+' '+text[400:800]+' '+text[-500:]
        if key=='dam' or key=='archived':return key+' '+str([l for l in links if re.search('pedata|/peg[.]|histgr|growth[.]|fundgr|margin[.]|histgr[.]|/pe[.]|/pe[0-9]|roe[.]',l,re.I)][:16])
        if key=='doc':return key+' '+text[:180]+text[-340:]
        return key+' '+str([l.split('?')[0] for l in links if re.search('cprof|profit|data-files/files|mean.*xls|median.*xls|files/files|copyright|xlsx|.xls',l,re.I)][:20])+' '+str(terms[:3])+' '+text[1150:1670]
    except Exception as exc:
        return key+' '+str(exc)[:90]


def review():
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(check,URLS.items()))
    for i in range(0,len(results),4):
        print('::notice::Providers '+(' | '.join(results[i:i+4])).replace('%','%25').replace('\n',' ').replace('\r',' '))

