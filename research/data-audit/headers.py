from exchange import *
from metrics import obtain
import urllib.request as ur
from collections import Counter
for k,url in [("bis","https://www.bis.org/statistics/index.htm"),("tfx","https://www.clickkabu365.jp/en/market.html")]:
    try:
        with ur.urlopen(url,timeout=12) as res:t=res.read(3500000).decode('utf8','ignore')
        if k=="bis":
            p=t.split("<h2>About BIS statistics</h2>")[-1].split("<h2>")[0]
            print("::notice::",re.sub("[^A-Za-z ,.-]"," "," ".join(re.sub("<[^>]+>"," ",p).split()))[:2350])
        if False:
            plain=" ".join(re.sub(r"<[^>]*>"," ",t).split())
            print("::notice::",re.sub("[^A-Za-z ,.-]"," ",plain[plain.lower().find("reproduc")-150:][:1450]))
        if k=="tfx":print("::notice::",sorted(set(re.findall(r'href="([/a-zA-Z0-9_.-]+[.]html)"',t)))[:70])
    except Exception as e:print("::notice::",type(e).__name__)

