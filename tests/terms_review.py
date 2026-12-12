"""Access policies, public API documentation and official bulk-release headers."""
import re,html,urllib.request,sys,zipfile,io,time

def read(url):
    with urllib.request.urlopen(url,timeout=18) as res:
        txt=res.read(35000000)
        if txt.startswith(b'PK'):
            return "ZIP "+str(zipfile.ZipFile(io.BytesIO(txt)).namelist()[:15])
        raw=txt.decode('utf8','ignore')
        if '<html' not in raw.lower():return raw[:580]
        text=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw))).split())
        links=[s for s in re.findall('href="([^"]+)"',raw) if re.search('polic|legal|copyright|notice|citation|citing|usage|terms',s,re.I)]
        return text[:68]+' '+str(links[:15])+' '+' '.join(re.findall('(?i).{0,55}(?:public domain|redistribut|copyright|free to|licens|attribution|terms of service).{0,135}',text)[:5])
urls=['https://home.treasury.gov/resource-center/data-chart-center/interest-rates','https://home.treasury.gov/website-policies-and-notices','https://www.bea.gov/about/policies-and-information','https://www.bea.gov/help/guidelines-for-citing-bea','https://www.bea.gov/help/faq/124','https://www.bls.gov/developers/termsOfService.htm','https://api.bls.gov/publicAPI/v2/','https://www.federalreserve.gov/datadownload/Choose.aspx?rel=H15','https://oui.doleta.gov/unemploy/claims.asp','https://www.dol.gov/agencies/eta/ui-claims'] if len(sys.argv)==1 else [
'https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2026',
'https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_real_yield_curve&field_tdr_date_value=2026',
'https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=csv&label=include&layout=seriescolumn&lastobs=2',
'https://www.federalreserve.gov/datadownload/Output.aspx?rel=H10&filetype=csv&label=include&layout=seriescolumn&lastobs=2',
'https://apps.bea.gov/national/Release/TXT/Section1all_csv.zip',
'https://apps.bea.gov/national/Release/TXT/Section2all_csv.zip',
'https://oui.doleta.gov/unemploy/csv/ar539.csv',
'https://oui.doleta.gov/unemploy/claims_data.asp',
'https://api.bls.gov/publicAPI/v1/timeseries/data/LNS14000000?startyear=2025&endyear=2026']
for u in urls:
    try:s=read(u)
    except Exception as e:s=str(e)
    print('::notice::'+u+' '+s.replace('%','%25').replace('\n',' ').replace('\r',' '),flush=True)
    time.sleep(.65)
