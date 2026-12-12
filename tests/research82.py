from urllib.request import urlopen
from urllib.parse import urlencode
import re,sys,html,time,json
cash='https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance'
groups=[
['https://oui.doleta.gov/robots.txt','https://oui.doleta.gov/unemploy/claims.asp','https://www.dol.gov/general/disclaim','https://www.dol.gov/developers','https://www.dol.gov/developers/api-terms-of-service','https://data.dol.gov/','https://www.dol.gov/general/aboutdol/website-policies','https://www.dol.gov/agencies/eta/press-releases','https://www.financialresearch.gov/financial-stress-index/'],
['https://www.fdic.gov/quarterly-banking-profile/quarterly-banking-profile-q3-2026','https://www.fdic.gov/quarterly-banking-profile/additional-resources','https://api.fdic.gov/banks/docs/risview_properties.yaml','https://api.fdic.gov/banks/docs/swagger.yaml','https://api.fdic.gov/banks/docs/','https://api.fdic.gov/banks/docs/failure_properties.yaml','https://www.fdic.gov/robots.txt','https://www.fdic.gov/open-government/data-inventory'],
[cash+'?'+urlencode({'filter':'account_type:eq:'+n,'fields':'record_date,account_type,open_today_bal,close_today_bal','sort':'record_date','page[size]':10000}) for n in ('Treasury General Account (TGA) Closing Balance','Federal Reserve Account')]+['https://www.financialresearch.gov/about/policies/','https://www.financialresearch.gov/robots.txt','https://www.financialresearch.gov/financial-stress-index/frequently-asked-questions/','https://www.financialresearch.gov/financial-stress-index/technical-description/','https://www.financialresearch.gov/data/','https://www.dol.gov/general/aboutdol/copyright']]
def read(url):
    with urlopen(url,timeout=18) as res:
        s=res.read(3500000).decode('utf8','ignore')
        if url.startswith(cash):
            obj=json.loads(s)
            return str([obj['data'][0],obj['data'][-1],obj['meta']])
        links=list(dict.fromkeys(x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',s,re.I) if re.search(r'data|legal|profile|download|\.txt|\.zip|\.csv|\.xls|\.json|api|licen|term|claim|xml|\.yaml|qbp|faq|technical|method',x,re.I)))
        txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',s))).split())
        if 'stress-index' in url:return str(links[-20:])+' '+txt[4150:7600]
        if 'robots' in url:return txt[:1250]
        if 'doleta' in url:return str(re.findall(r'(?is)<select[^>]*>|<option[^>]*selected[^>]*>',s)[:20])+' '+txt[1180:2400]
        if 'quarterly-banking' in url:return str(links[-55:])+' '+txt[-1700:]
        if 'swagger' in url:return str(re.findall('(?m)^  /[^:]+:',s))+' '+s[:950]
        if 'yaml' in url:return str(re.findall('(?im)^ {0,6}[a-z_0-9]+:|.{0,30}(?:noncurrent|charge-off|reserve coverage|failure date|assistance).{0,55}',s)[:70])
        if 'api.fdic' in url:return txt[:2350]
        return txt[:120]+' '+str(links[-8:])+' '+' '.join(re.findall('(?i).{0,50}(?:public domain|redistribut|copyright|license|terms of service|without charge|reproduc|permission|third.party|lag of|delay of|business days|provided free|updated daily|available by).{0,130}',txt)[:9])
for url in groups[int(sys.argv[1])]:
    try:info=read(url)
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:5000].replace('%','%25').replace('\n',' '),flush=True)
    time.sleep(.65)
