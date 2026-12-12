from urllib.request import urlopen
import re,sys,html,time,json,io
from pypdf import PdfReader
groups=[['https://www.dol.gov/ui/data.pdf','https://oui.doleta.gov/unemploy/claims_arch.asp'],['https://www.fdic.gov/data.json','https://www.dol.gov/data.json'],['https://www.financialresearch.gov/data/interagency-data-inventory/','https://www.financialresearch.gov/financial-stress-index/','https://home.treasury.gov/data']]
for url in groups[int(sys.argv[1])]:
    try:
        with urlopen(url,timeout=22) as res:
            raw=res.read(35000000)
            s=raw.decode('utf8','ignore')
            if 'data.json' in url:
                items=json.loads(s)['dataset']
                info=str([(x['title'],[(d.get('license'),d.get('accessURL','')) for d in x.get('distribution') or []][:2]) for x in items if 'fdic' in url or re.search('BLS|Labor Statistics|Weekly Claims',str(x))])[:4900]
            elif 'pdf' in url:
                book=PdfReader(io.BytesIO(raw))
                info=' '.join(book.pages[0].extract_text().split())[:1100]
                for i,p in enumerate(book.pages):
                    t=' '.join(p.extract_text().split())
                    if 'WEEK ENDING' in t.upper():print('::notice::page '+str(i)+' '+t[:1250])
            else:
                links=list(dict.fromkeys(x for x in re.findall(r'(?:href|action)=["\x27]([^"\x27]*)',s,re.I) if re.search(r'data.json|\.pdf|\.csv|\.xls|\.json|notes|working-paper|metadata|api-spec|fsi|data-inventory',x,re.I)))
                info=str(links[:24])
    except Exception as e: info=str(e)
    print('::notice::'+url+' '+info[:5000].replace('%','%25').replace('\n',' '),flush=True)
    time.sleep(1.05)
