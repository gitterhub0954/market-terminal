"""Document discovery only. No market data downloads or captures."""
import re, io, html, time, urllib.request as ur
from urllib.parse import urljoin
from pypdf import PdfReader

def notice(*args):
 print("::notice::"+" ".join(map(str,args)).replace("%","%25").replace("\n"," "),flush=True)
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
get("TFX","https://www.tfx.co.jp/en/historical/",r"redistribut|permission|prohibit|copyright|use of|licens|commercial|resale","historical|copyright|policy|terms|disclaim|legal|use|data")
get("CFD","https://www.tfx.co.jp/en/historical/cfd/",r"redistribut|permission|prohibit|copyright|use of|licens|commercial|resale","spec|notice|historical|copyright|policy|terms|disclaim|legal")
get("TSP","https://www.frtib.gov/pdf/data/Open_Data_Plan_v4.0.pdf",r"licens|fund price|share price|public domain|restriction|copyright|reuse|unrestricted|redistribution",n=10)
get("TSPterms","https://www.tsp.gov/","",r"legal|polic|terms|copyright|open.data|disclaim")
get("TAI","https://data.gov.tw/en/datasets/11319",r"Licens|provider|Taiwan Futures|permission|redistribut|restriction|open data","taifex|license")
get("Tlic","https://data.gov.tw/en/license",r"licens|right|third party|exclude|redistribute|non.exclusive|attribution",n=9)
get("API","https://openapi.taifex.com.tw/",r"terms|licens|版權|使用規範","use|license|legal|terms|policy")
get("TAIterms","https://www.taifex.com.tw/enl/eng1/index",r"copyright|disclaimer","legal|disclaim|use|privac|copyright|policy|marketdata")
get("nikkei","https://indexes.nikkei.co.jp/en/nkave/terms",r"redistribut|licen|commercial|permission|reproduction","terms|licen")
get("nasdaq","https://www.nasdaq.com/terms-of-use",r"distribut|automat|permission|reproduc|index data")

