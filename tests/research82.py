from urllib.request import urlopen
from urllib.parse import urlencode
import re,sys,html,time,json,io
import openpyxl
from defusedxml.ElementTree import fromstring
cash='https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance'
groups=[
['https://oui.doleta.gov/unemploy/wkclaims/report.asp',cash+'?'+urlencode({'filter':'account_type:eq:Treasury General Account (TGA)','fields':'record_date,account_type,open_today_bal,close_today_bal','sort':'record_date','page[size]':10000}),'https://api.fdic.gov/banks/failures?filters=FAILDATE%3A%5B2000-01-01%20TO%20%2A%5D&fields=FAILDATE,RESTYPE,FIN&limit=10000','https://www.fdic.gov/quarterly-banking-profile/quarterly-banking-profile-q3-2026','https://www.fdic.gov/quarterly-banking-profile'],
['https://www.fdic.gov/quarterly-banking-profile/qbp-time-series-spreadsheets-third-quarter-2026.xlsx'],
['https://www.dol.gov/data.json','https://www.fdic.gov/data.json','https://www.financialresearch.gov/short-term-funding-monitor/api/','https://www.financialresearch.gov/data/interagency-data-inventory/','https://www.fdic.gov/quarterly-banking-profile/qbp-notes-users-third-quarter-2026.pdf']]
def read(url):
    data=urlencode(dict(level='us',strtdate='2000',enddate='2026',final_yr='2027',filetype='xml',submit='Submit')).encode() if 'doleta' in url else None
    with urlopen(url,data=data,timeout=22) as res:
        raw=res.read(35000000)
        if 'xlsx' in url:
            wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
            for sh in (wb.worksheets[1],wb['Balance Sheet'],wb['Loan Performance']):
                a=list(sh.values)
                ix=[(i+1,[(j+1,str(x)[:98]) for j,x in enumerate(r[:3]) if x!=None],[(j+1,str(x)[:30]) for j,x in enumerate(r) if x!=None][-1:]) for i,r in enumerate(a)]
                if 'Ratios' in sh.title:ix=ix[106:153]
                elif sh.title=='Balance Sheet':ix=ix[:8]+ix[31:36]+ix[88:90]
                else:ix=[r for r in ix if (r[0]%15 in (6,) or r[0]<=6) and r[1]]
                print('::notice::'+sh.title+' '+str(ix)[:4700])
            return 'read'
        s=raw.decode('utf8','ignore')
        if url.startswith(cash):
            obj=json.loads(s)
            return str([obj['data'][0],obj['data'][-1],obj['meta']])
        if 'failures' in url:
            obj=json.loads(s)
            return str([obj['data'][0],obj['data'][-1],obj['meta'],set(r['data']['RESTYPE'] for r in obj['data'])])
        if 'data.json' in url:
            obj=json.loads(s)
            return str(list(obj.keys()))+str(len(obj.get('dataset',[])))+str([(x.get('title'),x.get('license'),x.get('accessLevel')) for x in obj.get('dataset',[]) if re.search(r'(?i)statistics|failure|insurance|quarter|employment|job|labor force|public data api|bankfind',str(x.get('title')))])[:1700]
        if 'doleta' in url:
            root=fromstring(raw)
            return str(len(root))+' '+s[-1100:]
        if 'pdf' in url:
            from pypdf import PdfReader
            txt=' '.join(' '.join(p.extract_text() for p in PdfReader(io.BytesIO(raw)).pages).split())
            return str(re.findall(r'(?i).{0,55}(?:noncurrent|charge.off|coverage ratio|annualized|reserve|commercial real estate).{0,165}',txt)[:18])
        links=list(dict.fromkeys(x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',s,re.I) if re.search(r'license|stress|\.csv|\.xls|\.json|api|licen|term|claim|xml|\.yaml|qbp|quarterly-banking-profile.+2026',x,re.I)))
        txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',s))).split())
        if 'quarterly' in url:return str(re.findall('(?i).{0,65}(?:November|December|release date|2026-11|2026-12|published).{0,50}',txt)[:9])+str([x for x in links if 'quarterly' in x][-12:])
        return txt[:80]+str(links[-14:])+' '+' '.join(re.findall('(?i).{0,55}(?:public domain|redistribut|copyright|license|terms of service|financial stress index|permission|third.party|lag of|delay of|business days|provided free).{0,125}',txt)[:8])
for url in groups[int(sys.argv[1])]:
    try:info=read(url)
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:5000].replace('%','%25').replace('\n',' '),flush=True)
    time.sleep(1.05)
