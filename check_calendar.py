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

def ss(k,url,pattern):
 t=get(k,url,'text') or ''
 emit(k,[l.strip()[:360] for l in t.splitlines() if re.search(pattern,l,re.I)][:16])
 return t





if sys.argv[1]=='1':
 t=get('eu','ec.europa.eu/eurostat/news/euro-indicators','text') or ''
 i=t.find('Euro indicators release calendar')
 emit('link',t[i-550:i+640])
 emit('euClock',[s.strip()[:360] for s in t.splitlines() if re.search('11:00|11h00|11.00 CET|11 am|11 a\\.m\\.|release calendar',s,re.I)][-10:])
 t=get('euclock','ec.europa.eu/eurostat/web/main/news/euro-indicators/release-calendar','text') or ''
 emit('time',re.findall(r'.{0,110}(?:11:00|11\.00|11 am|11 a\.m\.|Euro indicators release calendar|publication time|11h00).{0,130}',plain(t),re.I)[:5])
if sys.argv[1]=='2':
 t=get("ECBweekly","www.ecb.europa.eu/press/calendars/weekly/html/index.en.html","text") or ''
 i=t.find("Publication of monetary policy decisions")
 emit('ECBweek',plain(t[i-490:i+400]))
if sys.argv[1]=='3':
 t=get('ny','www.newyorkfed.org/research/calendars/i-dec26.html','text') or ''
 emit('NYcheck',re.findall(r'<td[^>]*>\s*<div>(\d\d).*?<\/div>\s*</td>',t,re.S)[:40])

