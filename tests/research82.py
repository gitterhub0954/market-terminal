from urllib.request import urlopen,Request
from urllib.parse import urlencode
import re,sys,html,time,json,io
import openpyxl
cash='https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance'
groups=[
['https://oui.doleta.gov/unemploy/wkclaims/report.asp',cash+'?filter=record_date:eq:2021-12-17',cash+'?fields=account_type','https://api.fdic.gov/banks/failures?sort_by=FAILDATE&sort_order=DESC&fields=FAILDATE,RESTYPE,RESTYPE1,FIN&limit=5','https://api.fdic.gov/banks/docs/failure_properties.yaml','https://www.fdic.gov/quarterly-banking-profile'],
['https://www.fdic.gov/quarterly-banking-profile/qbp-time-series-spreadsheets-third-quarter-2026.xlsx'],
['https://www.financialresearch.gov/data.json','https://home.treasury.gov/data.json','https://www.financialresearch.gov/data/interagency-data-inventory/','https://catalog.data.gov/dataset/ofr-financial-stress-index','https://www.bls.gov/data.json','https://www.dol.gov/data.json','https://www.fdic.gov/data.json','https://www.federalreserve.gov/releases/h6/h6.zip','https://www.federalreserve.gov/releases/h41/h41.zip']]
def read(url):
    data=urlencode(dict(level='us',strtdate='2024',enddate='2026',final_yr='2027',filetype='xml',submit='Submit')).encode() if 'doleta' in url else None
    with urlopen(Request(url,data=data,method='HEAD' if 'federalreserve' in url else None),timeout=25) as res:
        raw=res.read(35000000)
        if 'xlsx' in url:
            wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
            print('::notice::'+str(wb.sheetnames)[:3300])
            for sh in wb.worksheets[:8]:
                a=[[str(x)[:60] for x in r[:5] if x is not None] for r in sh.iter_rows(max_row=200,values_only=True)]
                print('::notice::'+sh.title+' '+str([r for r in a[:9] if r])[:500]+str([(i+1,r[:2]) for i,r in enumerate(a) if re.search('(?i)noncurrent|charge.off|loan loss|reserve|total loans|leases|failures|coverage|real estate',str(r[:2]))])[:1750])
            return 'read'
        s=raw.decode('utf8','ignore')
        if url.startswith(cash):
            obj=json.loads(s)
            return str(obj["data"][:16])[:2350]
        if 'data.json' in url:
            obj=json.loads(s)
            return str(obj.get('license'))+str([(x.get('title'),x.get('license'),x.get('accessLevel'),str(x.get('distribution'))[:220]) for x in obj['dataset'] if re.search(r'(?i)financial stress|employment situation|employment statistics|current population|banking profile|public data api',x['title'])])[:2800]
        if 'doleta' in url:return res.headers.get_content_type()+' '+s[:850].replace('\n',' ')
        if 'failure_properties' in url:return s[s.index('      RESTYPE:'):][:650]
        if 'failures' in url:return s[:900]
        links=list(dict.fromkeys(x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',s,re.I) if re.search(r'license|stress|\.csv|\.xls|\.json|api|licen|term|claim|xml|\.yaml|qbp|quarterly-banking-profile.+2026',x,re.I)))
        txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',s))).split())
        return txt[:80]+str(links[-14:])+' '+' '.join(re.findall('(?i).{0,55}(?:public domain|redistribut|copyright|license|terms of service|financial stress index|permission|third.party|lag of|delay of|business days|provided free).{0,125}',txt)[:8])
for url in groups[int(sys.argv[1])]:
    try:info=read(url)
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:5000].replace('%','%25').replace('\n',' '),flush=True)
    time.sleep(1.05)
