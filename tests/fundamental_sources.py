"""One-off review of public documentation and download formats on the build runner."""
import html
import re
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor

URLS = {
    'annual':'https://pages.stern.nyu.edu/~adamodar/pc/archives/pedata25.xls',
    'about':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html',
    'pe':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/pedata.html',
    'margin':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/margin.html',
    'histgr':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/histgr.html',
    'rates':'https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPbymonth.xlsx',
    'median':'https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/data-files/files/Median_CPROF_Level.xlsx',
    'indiv':'https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/data-files/files/Individual_CPROF.xlsx',
    'doc':'https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/spf-release-dates.txt',
    'aboutus':'https://www.philadelphiafed.org/about-us/privacy-notice',
    'archived':'https://pages.stern.nyu.edu/adamodar/New_Home_Page/dataarchived.html',
    'spf':'https://www.philadelphiafed.org/surveys-and-data/cprof',

}


def check(item):
    key, url = item
    try:
        req = Request(url, headers={'User-Agent':'Market-Terminal/0.8 gitterhub0954@users.noreply.github.com'})
        with urlopen(req, timeout=16) as res:
            if key=='annual':return key+' '+str(res.headers.get('Content-Type'))+' '+repr(res.read(6))
            if key in ('rates','median','indiv'):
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
                return key+' '+str(ET.fromstring(z.read('xl/workbook.xml')).find(ns+'workbookPr').attrib)+' '+str(vals[:1])[:600]+(' '+str(vals[-2:])[-750:] if key!='indiv' else '')
            data = res.read(1800000).decode('utf-8','replace')
        title = re.search('<title[^>]*>(.*?)</title>',data,re.I|re.S)
        body = re.sub(r'<(style|script).*?</\1>', '', data, flags=re.I|re.S)
        text = ' '.join(html.unescape(re.sub('<[^>]*>', ' ',body)).split())
        terms = re.findall(r'.{0,55}(?:redistribut|permission|acknowledg|commercial use|may use|free to use|copyrighted|reproduc|use of (?:my|this) data).{0,125}',text,re.I)
        links = re.findall(r'href=["\x27]([^"\x27]+)',data,re.I)
        if key=='about':return text[text.find('at making rules')+2100:text.find('at making rules')+3500]
        if key=='aboutus':return text[1600:2450]
        if key in ['pe','margin','histgr']:
            rows=re.findall(r'<tr[^>]*>(.*?)</tr>',body,re.S|re.I)
            values=[[' '.join(html.unescape(re.sub('<[^>]*>', ' ',c)).split()) for c in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S|re.I)] for r in rows]
            return key+' '+str([r for r in values if 'Industry Name' in r or 'Advertising' in r or 'Total Market' in r])[:800] + (' '+str([r[0] for r in values if len(r)==10]) if key=='pe' else '')
        if key=='archived':return key+' '+str([l for l in links if re.search('/pe(data)?[0-9]',l,re.I)][-8:])
        if key=='doc':return key+' '+text[:300]+str(re.findall(r'.{0,14}202[56].{0,43}',text)[:11])
        return key+' '+text[710:1060]
    except Exception as exc:
        return key+' '+str(exc)[:90]


def review():
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(check,URLS.items()))
    for i in range(0,len(results),3):
        print('::notice::Providers '+(' | '.join(results[i:i+3])).replace('%','%25').replace('\n',' ').replace('\r',' '))

