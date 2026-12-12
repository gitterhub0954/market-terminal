"""Review producers' public documentation. No keys or market payloads."""
import html, re, sys, urllib.request, time
groups=[
['https://www.bls.gov/developers/termsOfService.htm','https://www.bls.gov/developers/','https://www.dol.gov/general/aboutdol/copyright','https://www.dol.gov/agencies/eta/ui-claims','https://oui.doleta.gov/unemploy/claims.asp','https://oui.doleta.gov/unemploy/wkclaims/report.asp','https://www.federalreserve.gov/disclaimer.htm','https://www.federalreserve.gov/releases/h6/current/','https://www.federalreserve.gov/releases/h41/'],
['https://www.financialresearch.gov/financial-stress-index/','https://www.financialresearch.gov/website-policies/','https://www.financialresearch.gov/terms-of-use/','https://www.financialresearch.gov/short-term-funding-monitor/api-specs/','https://www.financialresearch.gov/ofr-data/','https://fiscaldata.treasury.gov/api-documentation/','https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/operating-cash-balance/','https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance?fields=account_type&page%5Bsize%5D=1'],
['https://www.fdic.gov/policies','https://www.fdic.gov/website-policies','https://www.fdic.gov/about/website-policies','https://www.fdic.gov/quarterly-banking-profile','https://www.fdic.gov/bank-financial-reports/quarterly-banking-profile','https://api.fdic.gov/banks/docs/','https://banks.data.fdic.gov/docs/','https://www.fdic.gov/open-government','https://api.fdic.gov/banks/docs/swagger.yaml']]
def read(url):
    with urllib.request.urlopen(url,timeout=14) as res:
        raw=res.read(3500000)
        s=raw.decode('utf8','ignore')
        links=[x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',s,re.I) if re.search(r'disclaim|polic|legal|copyright|notice|download|\.txt|\.zip|\.csv|\.xls|\.json|api|licen|privac|term|claim|xml|\.yaml',x,re.I)]
        txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',s))).split())
        info=txt[:88]+' '+str(list(dict.fromkeys(links))[:15])+' '+' '.join(re.findall('(?i).{0,60}(?:public domain|redistribut|copyright|free to|licens|attribution|terms of service|without charge|reproduc|permission|third.party|lag of|delay of|business days|provided free).{0,150}',txt)[:9])
        if 'termsOfService' in url:info=txt[:5500]
        return info
for url in groups[int(sys.argv[1])]:
    try:info=read(url)
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:5000].replace('%','%25'),flush=True)
    time.sleep(.8)
