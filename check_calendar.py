from urllib.request import urlopen
import html,re
def emit(key,v):
 print("::notice::",key,str(v).replace("\n"," ").replace("%","%25")[:3000],flush=True)

def get(key,url,mode="terms"):
 try:
  with urlopen("https://"+url,timeout=12) as res:
   t=res.read(3500000).decode("utf8","replace")
   if mode=="robots":
    emit(key,[l for l in t.splitlines() if re.search(r"(?i)(calendar|schedule|release|ical|/press|/news|disallow: */\s*$|user-agent: *\*)",l)][:25])
    return
   if mode=="terms":
    t=re.sub(r"<(script|style)\b.*?</\1>","",t,flags=re.I|re.S)
    blocks=re.split(r"</(?:p|li|h[1-6]|div)>",t)
    ss=[' '.join(html.unescape(re.sub("<[^>]+>"," ",v)).split()) for v in blocks]
    emit(key,[v[:620] for v in ss if re.search("public domain|reproduc|re-use|reuse|republication|redistribut|copyright|third part|automated|permission|licen[cs]e|attribution",v,re.I)][:14])
   return t
 except Exception as e:emit(key,str(e))

import sys
def links(key,url):
 t=get(key,url,'links')
 if t:
  emit(key,[a for a in re.findall(r'(?:href|src)="([^"]+)"',t) if re.search('ical|calendar|schedule|.ics|terms|copyright|policy|policies|open-data|privacy',a,re.I)][:28])
def plain(t):
 return ' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub(r"<(script|style)\b.*?</\1>","",t,flags=re.I|re.S))).split())
if sys.argv[1]=='1':
 t=plain(get('ecb','www.ecb.europa.eu/services/disclaimer/html/index.en.html','text') or '')
 i=t.find('Copyright ©')
 emit('ecb',t[i:i+1500])
 links('ecbcal','www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html')
 links('beacal','www.bea.gov/news/schedule')
 get('beapolicy','www.bea.gov/about/policies-and-information')
 get('beaOpen','www.bea.gov/open-data')
 t=plain(get('cite','www.bea.gov/help/guidelines-for-citing-bea','text') or '')
 emit('BEA',t[-2200:])
if sys.argv[1]=='2':
 get('eu','ec.europa.eu/eurostat/web/main/about-us/policies/copyright')
 get('eurobot','ec.europa.eu/robots.txt','robots')
 links('eucal','ec.europa.eu/eurostat/web/main/news/release-calendar')
 get('census','www.census.gov/about/policies/copyright.html')
 get('censusbot','www.census.gov/robots.txt','robots')
 links('censusCal','www.census.gov/economic-indicators/')
 get('SEC','www.sec.gov/about/developer-resources')
if sys.argv[1]=='3':
 get('ny','www.newyorkfed.org/privacy/termsofuse')
 get('nyRobot','www.newyorkfed.org/robots.txt','robots')
 links('nycal','www.newyorkfed.org/research/calendars/nationalecon_cal')
 get('dol','www.dol.gov/general/aboutdol/copyright')
 links('dolCal','www.dol.gov/newsroom/economicdata')
 get('nasdaq','www.nasdaq.com/legal')
 get('ec','commission.europa.eu/legal-notice_en')

