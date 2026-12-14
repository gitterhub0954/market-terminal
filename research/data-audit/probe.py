"""Check policy markers and known header labels. Never emit response text."""
from urllib import request as ur
from urllib.error import HTTPError
import time, csv, io, re, html, json
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import warnings
warnings.filterwarnings("ignore")
class Stop(ur.HTTPRedirectHandler):
    def redirect_request(self,*args):raise PermissionError
def fetch(url):
    time.sleep(1.05)
    with ur.build_opener(Stop).open(url, timeout=16) as r:
        return r.read(6000000)
def check(pair):
    key,url=pair
    try:
        raw=fetch(url)
        content=raw.decode("utf8","ignore")
        text=" ".join(html.unescape(re.sub("<[^>]+>"," ",re.sub(r"(?is)<(script|style).*?</\1>"," ",content))).split()).lower()
        if key.startswith("schema"):
            lines=list(csv.reader(io.StringIO(raw.decode("cp932","ignore"))))
            # Only column metadata. Non-header cells mapped to fixed type codes.
            header="open|high|low|close|closing|open interest|volume|settle|date|trading|currency|index|price|rate|margin|contract|interest|month|strike|swap|dividend|product|symbol|day|bid|offer|last|change|futures|始値|高値|安値|終値|建玉|取引|売買|清算|金利|配当|銘柄|帳入|出来高|通貨|限月|スワップ"
            def token(s):
                if not s:return "_"
                if re.fullmatch(r"[+0-9,.\s-]+",s):return "#"
                return "+".join(dict.fromkeys(re.findall(header,s.lower()))) or "s"
            rows=list(dict.fromkeys(" ".join(map(token,r[:40])) for r in lines))
            return key,len(lines),rows[:6],[word for word in symbols if word in text.upper() or word in raw.decode("cp932","ignore").upper()]
        tags=[x for x in phrases if x in text]
        if key.startswith("TFX"):
            tags+=list(dict.fromkeys(re.findall(r'(?:action|src|href)="([/\w.:-]+(?:\.js|\.cgi|\.php|\.zip|\.csv|\.xls))"',content,re.I)))[:42]
            tags+=[x for x in symbols if x in text.upper()]
        return key,200,tags
    except Exception as e:return key,getattr(e,"code",type(e).__name__)
symbols="NKY|NIKKEI|日経|NASDAQ|ナスダック|NDX|SPX|S&P|GOLD|SILVER|OIL|金ETF|銀ETF|原油|ETF|TONA|TIBOR|EUROYEN|JPY|USD|EUR|AUD|GBP|CAD|MXN|DOW|DAX|FTSE|RUSSELL|日経225|NYダウ|金利|プラチナ".split("|")
phrases="""no restrictions|restrictions or fees|does not impose|held by the tokyo financial exchange|permission|copyright|not be reproduced|third party|third parties|third-party|commercial|free use|freely used|source is acknowledged|shall be cited|modifications|changed|reuse|re-use|public domain|license|licence|non-commercial|automated|systematic|rights reserved|without charge|derivative works|processing|aggregate|redistribute|distribute|disseminate|open data|open license|attribution|statistics|share price|csv|access to data|publicly available|intellectual property|prior written|fees|free of charge|personal use|cc by|creative commons|data portal|download|not apply|restrictions|users may|financial markets|data api|contracts|monthly|annual|2010|reset|dividend|financing|settlement|interest amount|expiry|rollover|trading hours|option|adjustment|margin|historical data|swap points|no warranty|no guarantee|prices|permissible use|open interest|paid services|data providers|written permission|commercial or non-commercial|next business day|trading volume|allow:/""".split("|")
def batch(urls):
    with ThreadPoolExecutor(4) as pool:
        out=list(pool.map(check,urls.items()))
    for i in range(0,len(out),4):print("::notice::DOC "+json.dumps(out[i:i+4]))
base="https://www.tfx.co.jp"
if __name__=="__main__":
    batch(dict(TFXdb=base+"/en/historical/",TFXpolicy=base+"/en/disclaimer/",TFXbot=base+"/robots.txt",TFXmarket=base+"/en/wholesale/marketdata/",TFXcfd=base+"/en/historical/cfd/",TFXfx=base+"/en/historical/fx/",TFXf=base+"/en/historical/futures/",
    TFXspec="https://www.clickkabu365.jp/en/market.html",TFXfxspec="https://www.click365.jp/en/market.html",TFXtona=base+"/en/wholesale/products/tona.html",
    ECB="https://www.ecb.europa.eu/services/disclaimer/html/index.en.html",
    ECBdata="https://data.ecb.europa.eu/help/data-portal-api",
    EC="https://commission.europa.eu/legal-notice_en",
    Eurostat="https://ec.europa.eu/eurostat/help/copyright-notice",
    BIS="https://www.bis.org/about/terms-conditions",BISstats="https://www.bis.org/statistics/terms.htm",
    Census="https://www.census.gov/about/policies/citation.html", ATL="https://www.atlantafed.org/policies",
    BoJ="https://www.boj.or.jp/en/about/services_rel/terms.htm",BoJpolicy="https://www.boj.or.jp/en/about/copyright.htm",
    FRTIB="https://www.frtib.gov/data/",NY="https://www.newyorkfed.org/privacy/termsofuse",
    Canada="https://www.bankofcanada.ca/terms/",CM="https://raw.githubusercontent.com/coinmetrics/data/master/README.md",
    IMF="https://www.imf.org/en/about/copyright-and-terms",
    WB="https://datacatalog.worldbank.org/public-licenses",OGL="https://data.gov.tw/en/open-government-data-license"))
    # Only the exchange's own daily reports covered by TFX DB. No tick feeds.
    for name,file in [("cfd","/kawase/document/PRT-010-CSV-015-20261211.CSV"),("fx","/kawase/document/PRT-010-CSV-003-20261211.CSV"),("f","/publication/document/daily_statis_20261211.csv")]:
        print("::notice::DOC "+json.dumps([check(("schema"+name,base+file))]))

