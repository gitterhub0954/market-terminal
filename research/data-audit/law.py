"""Read only policy pages, extract legal wording stripped of all numbers."""
import re,html,time,json
import urllib.request as ur
from concurrent.futures import ThreadPoolExecutor
urls={
"bis":("https://www.bis.org/about/terms-conditions",r"statistical data|statistics published|data portal|BIS statistics|limited extract|derivative|website content|automated"),
"boj":("https://www.boj.or.jp/en/about/copyright.htm",r"permission|statistics may|commercial purposes|third parties"),
"ecb":("https://www.ecb.europa.eu/services/disclaimer/html/index.en.html",r"make free use|incorporated|modified by|exception|statistical|data portal|licensing"),
"imf":("https://www.imf.org/en/about/copyright-and-terms",r"IMF data|statistical data|data portal|automated|application programming|restrictions on"),
"can":("https://www.bankofcanada.ca/terms/",r"Financial Markets|Third Party|restrictions|Data Service|permission to reproduce|prohibited"),
"eu":("https://ec.europa.eu/eurostat/help/copyright-notice",r"statistical data|exception|restrictions|permitted|harmonised|third party|reproduction"),
"ec":("https://commission.europa.eu/legal-notice_en",r"unless otherwise|licence|third party"),
"ecbportal":("https://data.ecb.europa.eu/legal-notice",r"reproduction|data portal|copyright"),
"oecd":("https://www.oecd.org/en/about/legal/terms-conditions.html",r"data|API|licence"),
"bisportal":("https://data.bis.org/terms-and-conditions",r"licence|third party|statistics|redistribution"),
"wb":("https://www.worldbank.org/en/about/legal/terms-and-conditions",r"copyright|data|third party"),
"esri":("https://www.esri.cao.go.jp/en/sna/sonota/riyou/riyou.html",r"permission|license"),
"istat":("https://www.istat.it/en/legal-notice/",r"copyright|licence"),
"defi":("https://defillama.com/terms",r"commercial|distribution|API|attribution"),
"bd":("https://www.bundesbank.de/en/service/terms-of-use",r"statistics|license"),
}
def notice(pair):
 k,(url,p)=pair
 try:
  time.sleep(1)
  with ur.urlopen(url,timeout=14) as r:
   if not re.search("(copyright|terms|legal|disclaimer|riyou)",r.url):return k,"redirect"
   t=r.read(4000000).decode("utf8","ignore")
  s=" ".join(re.sub(r"[^a-zA-Z ,().'-]"," ",html.unescape(re.sub("<[^>]+>"," ",re.sub(r"(?is)<(script|style).*?</\1>"," ",t)))).split())
  found=[]
  end=0
  for m in re.finditer(p,s,re.I):
   if m.start()>=end:
    end=m.start()+210
    found.append(s[max(0,m.start()-54):end])
    if len(found)==6:break
  return k,found
 except Exception as e:return k,getattr(e,"code",type(e).__name__)
with ThreadPoolExecutor(4) as pool:
 items=list(pool.map(notice,urls.items()))
 for i in range(0,len(items),2):print("::notice::LAW "+json.dumps(dict(items[i:i+2])))

