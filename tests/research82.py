from urllib.request import urlopen,Request
import re,sys,html,time,json
cash='https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance'
groups=[
['https://www.financialresearch.gov/legal-notices/','https://www.financialresearch.gov/about/policies/','https://www.financialresearch.gov/financial-stress-index/','https://www.financialresearch.gov/short-term-funding-monitor/api-specs/metadata/','https://api.fdic.gov/banks/docs/','https://www.fdic.gov/quarterly-banking-profile','https://www.fdic.gov/open-government','https://www.fdic.gov/quarterly-banking-profile/quarterly-banking-profile-data','https://banks.data.fdic.gov/docs/risview_properties.yaml'],
[cash+'?sort=-record_date&page[size]=5',cash+'?filter=record_date:eq:2021-01-04',cash+'?fields=account_type','https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/operating-cash-balance/','https://oui.doleta.gov/unemploy/claims.asp','https://oui.doleta.gov/unemploy/wkclaims/report.asp','https://www.dol.gov/agencies/eta/claims-data','https://www.dol.gov/developers','https://www.dol.gov/developers/api-terms-of-service'],
['https://www.federalreserve.gov/datadownload/Output.aspx?rel='+a+'&filetype='+b for a in ('H6','H41') for b in ('sdmx','csv')]+['https://www.federalreserve.gov/releases/h41/current/h41.pdf','https://download.bls.gov/pub/time.series/ln/ln.txt','https://download.bls.gov/pub/time.series/ce/ce.txt','https://api.bls.gov/publicAPI/','https://www.dol.gov/general/aboutdol/website-policies','https://www.dol.gov/agencies/bls']]
def read(url):
    head='federalreserve' in url or 'download.bls' in url
    with urlopen(Request(url,method='HEAD' if head else 'GET'),timeout=15) as res:
        if head:return str(res.status)+' '+str(res.headers.get('Content-Type'))
        raw=res.read(3500000)
        s=raw.decode('utf8','ignore')
        if url.startswith(cash):
            obj=json.loads(s)
            return str(obj["data"][:8])+' '+str(obj["meta"])[:440]
        links=list(dict.fromkeys(x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',s,re.I) if re.search(r'data|legal|profile|download|\.txt|\.zip|\.csv|\.xls|\.json|api|licen|term|claim|xml|\.yaml|qbp',x,re.I)))
        txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',s))).split())
        if 'legal-notices' in url:return txt[800:5800]
        if 'stress-index' in url:return txt[850:4150]
        if 'doleta' in url:return str(re.findall(r'(?is)<form[^>]*>|<input[^>]+>',s)[:20])+' '+txt[380:1200]
        if 'quarterly-banking' in url:return str(links[-55:])
        if 'risview' in url:return s[:350]+str(re.findall('(?i).{0,55}(?:noncurrent|charge-off|reserve coverage).{0,70}',txt)[:12])
        return txt[:70]+' '+str(links[-15:])+' '+' '.join(re.findall('(?i).{0,50}(?:public domain|redistribut|copyright|license|terms of service|without charge|reproduc|permission|third.party|lag of|delay of|business days|provided free|updated daily|available by).{0,130}',txt)[:9])
for url in groups[int(sys.argv[1])]:
    try:info=read(url)
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:5000].replace('%','%25'),flush=True)
    time.sleep(.65)
