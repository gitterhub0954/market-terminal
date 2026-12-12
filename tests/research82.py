from urllib.request import urlopen
from urllib.parse import urlencode
import re,sys,html,time,json,io
import openpyxl
from defusedxml.ElementTree import fromstring
cash='https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance'
groups=[['https://oui.doleta.gov/unemploy/wkclaims/report.asp','https://www.fdic.gov/data.json','https://www.dol.gov/data.json','https://www.fdic.gov/quarterly-banking-profile/quarterly-banking-profile-q3-2026','https://www.fdic.gov/quarterly-banking-profile/quarterly-banking-profile-q2-2026','https://api.fdic.gov/banks/failures?filters=FAILDATE%3A%5B2000-01-01%20TO%20%2A%5D&fields=FAILDATE,RESTYPE,FIN&limit=10000'],['https://www.fdic.gov/quarterly-banking-profile/qbp-time-series-spreadsheets-third-quarter-2026.xlsx'],['https://www.financialresearch.gov/short-term-funding-monitor/api/','https://www.financialresearch.gov/data/interagency-data-inventory/']]
def read(url):
    data=urlencode(dict(level='us',strtdate='2000',enddate='2026',final_yr='2027',filetype='xml',submit='Submit')).encode() if 'doleta' in url else None
    with urlopen(url,data=data,timeout=22) as res:
        raw=res.read(35000000)
        if 'xlsx' in url:
            wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
            sheet=list(wb['Loan Performance'].values)
            print('::notice::'+str([(i+1,str(r[1]),r[172]) for i,r in enumerate(sheet) if r[1] and (('nonfarm' in str(r[1]).lower() or 'commercial real estate' in str(r[1]).lower()) or (168<i<255 and 'Noncurrent' in str(r[1]))) ]))
            ratios=list(wb.worksheets[1].values)
            balance=list(wb['Balance Sheet'].values)
            print('::notice::'+str([(i+1,r[1],r[172]) for i,r in enumerate(ratios) if i<15 or (r[1] and 'All Insured' in r[1])])[:2400])
            from statistics import correlation
            xs=[list(ratios[i-1][2:173]) for i in [112,128,136,152]]
            loans=balance[33][2:173]
            xs.append([None]*4+[100*(x/y-1) for x,y in zip(loans[4:],loans)])
            print('::notice::'+str([(v[-1],next(i for i,x in enumerate(v) if type(x) in (float,int))) for v in xs]))
            for start in [66,106]:
                ranks=[[sum((a<x)+.5*(a==x) for a in v[i-40:i]) for i,x in enumerate(v) if i>=start] for v in xs]
                print('::notice::'+str(start)+' '+str([[round(correlation(a,b),3) for a in ranks] for b in ranks]))
            return 'read'
        s=raw.decode('utf8','ignore')
        if url.startswith(cash):
            obj=json.loads(s)
            from collections import Counter
            print("::notice::"+str([k for k,c in Counter(row["data"]["FIN"] for row in obj['data'] if row['data']['RESTYPE']=='FAILURE').items() if c>1]))
            return str([obj['data'][0],obj['data'][-1],obj['meta']])
        if 'failures' in url:
            obj=json.loads(s)
            from collections import Counter
            print("::notice::"+str([k for k,c in Counter(row["data"]["FIN"] for row in obj['data'] if row['data']['RESTYPE']=='FAILURE').items() if c>1]))
            return str([obj['data'][0],obj['data'][-1],obj['meta'],set(r['data']['RESTYPE'] for r in obj['data'])])
        if 'data.json' in url:
            obj=json.loads(s)
            return str(obj.get("rights"))+str([str(x)[:1500] for x in obj.get("dataset",[]) if "Bank Failures" in x.get("title","") or "ETA-539" in x.get("title","")])+str(len(obj.get("dataset",[])))+str([(x.get('title'),x.get('license'),x.get('accessLevel')) for x in obj.get('dataset',[]) if re.search(r'(?i)statistics|failure|insurance|quarter|employment|job|labor force|public data api|bankfind',str(x.get('title')))])[:1700]
        if 'doleta' in url:
            root=fromstring(raw)
            return str([(w.findtext("weekEnded"),w.findtext("InitialClaims/SA"),w.findtext("ContinuedClaims/SA")) for w in root if w.findtext("InitialClaims/SA","").strip()][-5:])
        if 'pdf' in url:
            from pypdf import PdfReader
            txt=' '.join(' '.join(p.extract_text() for p in PdfReader(io.BytesIO(raw)).pages).split())
            return str(re.findall(r'(?i).{0,55}(?:noncurrent|charge.off|coverage ratio|annualized|reserve|commercial real estate).{0,165}',txt)[:18])
        links=list(dict.fromkeys(x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',s,re.I) if re.search(r'license|stress|\.csv|\.xls|\.json|api|licen|term|claim|xml|\.yaml|qbp|quarterly-banking-profile.+2026',x,re.I)))
        txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',s))).split())
        if 'quarterly' in url:return str([x for x in links if '.xlsx' in x])+ str(re.findall('(?i).{0,65}(?:November|December|release date|2026-11|2026-12|published).{0,50}',txt)[:9])+str([x for x in links if 'quarterly' in x][-12:])
        return txt[:80]+str(links[-14:])+' '+' '.join(re.findall('(?i).{0,55}(?:public domain|redistribut|copyright|license|terms of service|financial stress index|permission|third.party|lag of|delay of|business days|provided free).{0,125}',txt)[:8])
for url in groups[int(sys.argv[1])]:
    try:info=read(url)
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:5000].replace('%','%25').replace('\n',' '),flush=True)
    time.sleep(1.05)
