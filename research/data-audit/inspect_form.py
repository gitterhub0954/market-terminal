from exchange import *
from metrics import requests
import re
for kind,products in [("cfd",{2:["NKY/JPY","Q25/JPY"]}),("fx",{1:"USD/JPY",2:"EUR/USD"}),("futures",{1:"無担保コールオーバーナイト３ヵ月金利先物"})]:
 try:
    data=obtain(link(kind,date(2025,1,6),date(2025,1,9),products),kind)
    try:t=data.decode('utf8')
    except UnicodeError:t=data.decode('cp932','ignore')
    if "<html" in t.lower():print("::notice::HTML",kind,[x for x in ["error","download","csv","submit_type","result"] if x in t.lower()]);continue
    def shape(s):
        if not s:return "_"
        if re.fullmatch(r"20\d\d[/-]?\d\d[/-]?\d\d",s):return "date"
        if re.fullmatch(r"[\s.,+\d:/-]+",s):return "#"
        if re.fullmatch(r"[a-zA-Z\u3000-\u9fff（）() /_＋－]+",s):return s[:32]
        return "?"
    print("::notice::schema",kind,[[shape(s) for s in r][:42] for r in list(csv.reader(io.StringIO(t)))[:4]])
 except Exception:pass
print("::notice::",requests)
for name,url in [("bis","https://www.bis.org/about/terms-conditions"),("ecb","https://www.ecb.europa.eu/services/disclaimer/html/index.en.html"),("form","https://www.tfx.co.jp/en/historical/cfd/")]:
 try:
    t=obtain(url,name).decode("utf8","ignore")
    if name=="form":print("::notice::",re.findall(r'.{0,35}(?:submit_type|SubmitType|csv_download_submit).{0,80}',t)[:8])
    elif name=="bis":print("::notice::",re.findall(r'<a[^>]*href="([^"]*)"[^>]*>.{0,40}About BIS statistics',t,re.I))
    else:
        s=" ".join(re.sub("<[^>]+>"," ",t).split())
        a=s.find("make free use")
        print("::notice::",re.sub(r"[\d]","",s[a:a+1920]))
 except Exception:pass

