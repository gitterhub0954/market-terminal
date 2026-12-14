"""Document discovery only. No market data downloads or captures."""
import re, io, html, time, urllib.request as ur
from urllib.parse import urljoin
from pypdf import PdfReader

import atexit
items=[]
@atexit.register
def flush():
 for i in range(0,len(items),5):print("::notice::"+"@@@".join(items[i:i+5]),flush=True)
def notice(*args):
 items.append(" ".join(map(str,args)).replace("%","%25").replace("\n"," "))
def get(k,u,p="",links="",n=6,width=195):
 try:
  time.sleep(1)
  with ur.urlopen(u,timeout=12) as res:
   body=res.read(10000000)
   url=res.url
   if body.startswith(b"%PDF"):
    t=" ".join(page.extract_text() for page in PdfReader(io.BytesIO(body)).pages)
   else:t=body.decode("utf8","ignore")
  s=" ".join(html.unescape(re.sub("<[^>]+>"," ",re.sub(r"(?is)<(script|style).*?</\1>"," ",t))).split())
  snippets=[]
  if p:
   end=0
   for m in re.finditer(p,s,re.I):
    if m.start()>=end:
     end=m.start()+width
     snippets.append(s[max(0,m.start()-65):end])
     if len(snippets)>=n:break
  refs=re.findall(r'''(?i)href=["']([^"']+)''',t)
  notice(k,url,len(s),s[:56],snippets,list(dict.fromkeys(x for x in refs if links and re.search(links,x,re.I)))[:28])
 except Exception as exc: notice(k,type(exc).__name__,getattr(exc,"code",""))
POL=r"distribut|automat|permission|reproduc|third.party|re-use|reuse|licens|commercial|data rights"
def check(line):
 k,u=line.split()
 get(k,u,POL,r"legal|polic|licen|reuse|copyright|disclaim|terms|/api/",7,175)
from concurrent.futures import ThreadPoolExecutor
pool=ThreadPoolExecutor(4)
fs=[pool.submit(check,line) for line in """BIS https://www.bis.org/terms_conditions.htm
BISdata https://data.bis.org/terms
BISdocs https://stats.bis.org/api-doc/v1/
ECB https://data.ecb.europa.eu/help/disclaimer
ECBL https://www.ecb.europa.eu/services/disclaimer/html/index.en.html
EUB https://ec.europa.eu/eurostat/help/copyright-notice
BOJ https://www.boj.or.jp/en/about/services_rel/poricies.htm
BOJterms https://www.boj.or.jp/en/about/services_rel/index.htm
WB https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets
IMF https://www.imf.org/en/about/copyright-and-terms
EC https://commission.europa.eu/legal-notice_en
Census https://www.census.gov/about/policies/citation.html
OECD https://www.oecd.org/en/about/terms-conditions.html
ATL https://www.atlantafed.org/policies
NY https://www.newyorkfed.org/privacy/termsofuse
CM https://raw.githubusercontent.com/coinmetrics/data/master/README.md
DB https://www.bundesbank.de/en/service/legal-notice
BoE https://www.bankofengland.co.uk/legal
Boc https://www.bankofcanada.ca/terms/
BocAPI https://www.bankofcanada.ca/valet/docs
Binance https://github.com/binance/binance-public-data/blob/master/LICENSE
Kraken https://www.kraken.com/legal
Nasdaq https://indexes.nasdaqomx.com/Home/TermsOfUse
CME https://www.cmegroup.com/market-data/distributor.html
Nikkei https://indexes.nikkei.co.jp/en/nkave/terms-of-use""".splitlines()]

POL=r"distribut|automat|permission|reproduc|third.party|re-use|reuse|licens|commercial|restrictions|copyright|scrap|robot|retriev|prohibit"
base="https://www.tfx.co.jp"
get("TFXnote",base+"/en/historical/","restrictions|research|free",r"guide|spec|manual|pdf",2,620)
for slug in ("cfd","fx","futures"):
 get(slug,base+"/en/historical/"+slug+"/",r"interest rate|files|historical|data format|series|reset|settlement|download|Nikkei|NASDAQ|Tokyo|daily|2010|oil","csv|xls|download|pdf|data|spec|format|click|product",9,130)
get("TFXsite",base+"/en/sitepolicy.html",POL,"terms|marketdata")
get("TFXdisc",base+"/en/disclaimer/",POL,"terms|marketdata",9,280)
get("TFXrobots",base+"/robots.txt",r"Disallow|User-agent","",2,420)
get("TFXprod",base+"/en/",r"specification|equity index","product|click|trading|spec|rule")
get("TFXmkt",base+"/en/wholesale/marketdata/",POL+"|historical","terms|historical",5)
get("FRTIB","https://www.frtib.gov/","data plan|data inventory|disclaimer|copyright","terms|data|privacy|legal|copy")
get("FRTIBpolicy","https://www.frtib.gov/privacy/",POL,"terms|data|privacy|legal|copy")
get("TAIspec","https://openapi.taifex.com.tw/v1/swagger.json","termsOfService|license|使用條款","",2,180)
get("TAIwebsite","https://www.taifex.com.tw/enl/eng1/engHome",r"disclaimer|copyright","terms|use|policy|eng[0-9]/(dis|copy|data|S.P|Nas)|legal|openData")
get("NQpolicy","https://www.nasdaqtrader.com/Trader.aspx?id=marketdatapolicies",POL,"policy|licen")

pool.shutdown()
