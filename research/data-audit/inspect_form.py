import urllib.request as ur
from exchange import *
from metrics import requests
import re
for kind,products in [("cfd",{2:["Q25/JPY","N25/JPY","G25/JPY"]}),("fx",{1:"USD/JPY",2:"EUR/USD"}),("futures",{1:"無担保コールオーバーナイト３ヵ月金利先物"})]:
 try:
    data=obtain(link(kind,date(2025,1,6),date(2025,1,8),products),kind)
    try:t=data.decode('utf8')
    except UnicodeError:t=data.decode('cp932','ignore')
    if "<html" in t.lower():print("::notice::HTML",kind,[x for x in ["error","download","csv","submit_type","result"] if x in t.lower()]);continue
    def shape(s):
        if not s:return "_"
        if re.fullmatch(r"20\d\d[/-]?\d\d[/-]?\d\d",s):return "date"
        if re.fullmatch(r"[\s.,+\d:/-]+",s):return "#"
        if re.fullmatch(r"[a-zA-Z\u3000-\u9fff（）() /_＋－]+",s):return s[:32]
        return "?"
    rows=list(csv.reader(io.StringIO(t)))
    print("::notice::products",kind,sorted({tuple(re.sub(r"[^a-zA-Z0-9 年月日ぁ-龥/()（）-]","",s)[:75] for s in r[:2]) for r in rows[3+(kind=="futures"):] if len(r)>10})[:24])
 except Exception:pass
print("::notice::",requests)
for name,url in [("bis","https://www.bis.org/about/terms-conditions"),("ecb","https://www.ecb.europa.eu/services/disclaimer/html/index.en.html"),("form","https://www.tfx.co.jp/en/historical/fx/")]:
 try:
    t=ur.urlopen(url,timeout=12).read().decode("utf8","ignore")
    if name=="form":print("::notice::fxsymbols",re.findall(r'name="HistoricalData\[product_type(\d)\]\[\]"[^>]*value="([A-Z]{3}/[A-Z]{3})"',t))
    elif name=="bis":print("::notice::",re.findall(r".{0,180}About BIS statistics.{0,30}",t,re.I))
    else:
        s=" ".join(re.sub("<[^>]+>"," ",t).split())
        a=s.find("make free use")
        print("::notice::",re.sub(r"[\d]","",s[a:a+1920]))
 except Exception:pass

