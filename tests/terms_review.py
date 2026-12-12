"""Public notices and government bulk download formats."""
import urllib.request, re, time, sys, html
urls=['https://home.treasury.gov/', 'https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_real_yield_curve&field_tdr_date_value=2026','https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2026','https://oui.doleta.gov/unemploy/claims.asp','https://oui.doleta.gov/unemploy/DataDownloads.asp','https://www.dol.gov/general/aboutdol/website-policies','https://www.bea.gov/about/policies-and-information/data-dissemination','https://www.bea.gov/help/guidelines-for-citing-bea','https://www.bea.gov/itable/national-gdp-and-personal-income','https://www.bea.gov/data/income-saving/corporate-profits'] if len(sys.argv)==1 else ['https://apps.bea.gov/national/Release/TXT/'+n for n in ('NipaDataQ.txt','NipaDataM.txt','NipaNotes.txt','NipaDataQ.zip')]+['https://apps.bea.gov/national/Release/XLS/Section1all_xls.xlsx','https://apps.bea.gov/national/Release/XLS/Section2all_xls.xlsx','https://www.bea.gov/data/consumer-spending/price-index-excluding-food-and-energy','https://www.bea.gov/open-data','https://www.dol.gov/agencies/eta/data','https://www.dol.gov/agencies/eta/ui-claims-data']
for url in urls:
    try:
        with urllib.request.urlopen(url,timeout=12) as res:
            raw=res.read(1000000)
            s=raw.decode('utf8','ignore')
            if '<html' in s.lower():
                links=[x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',s,re.I) if re.search(r'polic|legal|copyright|notice|download|\.txt|\.zip|\.csv|\.xls|\.do\?|claim|\.cgi',x,re.I)]
                txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',s))).split())
                info=txt[:50]+' '+str(list(dict.fromkeys(links))[:28])+' '+' '.join(re.findall('(?i).{0,55}(?:public domain|redistribut|copyright|free to|licens|attribution|terms of service|without charge|citation).{0,130}',txt)[:5])
            elif '<feed' in s:info=str(sorted(set(re.findall('<d:(\\w+)',s))))+' next '+str('rel="next"' in s)
            else: info=res.headers.get_content_type()+' '+str(raw[:145])
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:1900].replace('%','%25'),flush=True)
    time.sleep(.8)
