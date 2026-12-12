"""Verify direct agency documentation and series labels. No credentials."""
import urllib.request, re, time, io, sys, html
from pypdf import PdfReader
urls=['https://apps.bea.gov/national/Release/'+p for p in ('TXT/Section1all_csv.csv','TXT/Section2all_csv.csv','PDF/Section1all.pdf','XLS/Section1all.xls','XLS/Section1all.xlsx','TXT/Section1all.csv')]+['https://apps.bea.gov/national/pdf/SNTables.pdf','https://apps.bea.gov/national/Release/TXT/NipaDataQ.txt'] if len(sys.argv)==1 else ['https://www.bea.gov/sites/default/files/methodologies/nipa-handbook-all-chapters.pdf','https://www.bea.gov/help/guidelines-for-citing-bea','https://home.treasury.gov/','https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve','https://www.bea.gov/resources/methodologies/nipa-handbook','https://www.bea.gov/itable/national-gdp-and-personal-income','https://www.bea.gov/open-data']
for url in urls:
    try:
        with urllib.request.urlopen(url,timeout=25) as res:
            raw=res.read(65000000)
            txt=raw.decode('utf8','ignore')
            if raw[:4]==b'%PDF':txt=' '.join(p.extract_text() for p in PdfReader(io.BytesIO(raw)).pages)
            if txt.startswith('%SeriesCode'): info='Series count '+str(len(txt.splitlines()))
            elif '<html' in txt.lower():
                links=[x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',txt,re.I) if re.search(r'polic|legal|copyright|notice|download|\.txt|\.zip|\.csv|\.xls|\.pdf|xml|privac',x,re.I)]
                txt=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',txt))).split())
                info=txt[:50]+' '+str(list(dict.fromkeys(links))[:15])+' '+' '.join(re.findall('(?i).{0,95}(?:public domain|redistribut|copyright|free to|licens|attribution|terms of service|without charge|reproduc|permission).{0,120}',txt)[:5])
            else: info=str(raw[:20])+' '+' '.join(re.findall('(?i).{0,105}(?:A055RC|A551RC|DPCCRG|W273RC|A053RC|A054RC|A445RC).{0,65}', ' '.join(txt.split()))[:12])
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:1900].replace('%','%25'),flush=True)
    time.sleep(.8)
