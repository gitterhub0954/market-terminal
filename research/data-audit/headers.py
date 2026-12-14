from exchange import *
from metrics import obtain
import urllib.request as ur
from collections import Counter
for year in [2022,2026]:
    try:
        raw=obtain(link("futures",date(year,1,4),date(year,1,5),{i:[v for k,v in rates.items() if k.startswith("Euroyen")== (i==3)] for i in [1,3]}),"futures")
        rows=list(csv.reader(io.StringIO(raw.decode("cp932"))))
        names=Counter((len(r),tuple(w for w in ["three","euroyen","tona","option","put","call","block","month","euro","利","プット","コール","オプション","ブロック","ユーロ"] if w in ' '.join(r[:2]).lower()),len(r[0]),r[0] in rates.values()) for r in rows[4:] if len(r)>3)
        print("::notice:: TYPES",year,list(names.items())[:18])
    except Exception as e:print("::notice::",type(e).__name__)
for k,url in [("bis","https://www.bis.org/statistics/index.htm"),("tfx","https://www.clickkabu365.jp/en/market.html"),("eia","https://www.eia.gov/about/copyrights_reuse.php")]:
    try:
        with ur.urlopen(url,timeout=12) as res:t=res.read(3500000).decode('utf8','ignore')
        if k=="bis":print("::notice::",re.findall(r'.{0,240}About BIS statistics.{0,150}',t,re.I)[:3])
        if k=="eia":
            plain=" ".join(re.sub(r"<[^>]*>"," ",t).split())
            print("::notice::",re.sub("[^A-Za-z ,.-]"," ",plain[plain.lower().find("reproduc")-150:][:1450]))
        if k=="tfx":print("::notice::",sorted(set(re.findall(r'href="([/a-zA-Z_.-]*(?:product|spec|rule|guide|trade|market|reset|time)[/a-zA-Z_.-]*)"',t)))[:32])
    except Exception as e:print("::notice::",type(e).__name__)

