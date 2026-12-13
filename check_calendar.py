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
 t=ss("ECBcal","www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html",r'14:15|monetary policy meeting|\.ics|2026|2027')
 i=t.find('monetary policy meeting')
 emit('ECBform',t[i-290:i+260])
 ss("ECBpress","www.ecb.europa.eu/press/govcdec/mopo/html/index.en.html",r"14:15|14.15 CET|\.ics")
 ss("ECBweekly","www.ecb.europa.eu/press/calendars/weekly/html/index.en.html",r"14:15|\.ics|monetary policy decisions")
 ss("BEAics","www.bea.gov/news/schedule/ics/online-calendar-subscription.ics",r"^DTSTART|^SUMMARY|^TZID|^BEGIN:VCALENDAR")
 ss("BEAopen","www.bea.gov/open-data",r'public domain|unrestricted|data.gov|license|freely available|terms of use|no cost|copyright')
if sys.argv[1]=='2':
 get("EUrules","ec.europa.eu/eurostat/help/copyright-notice")
 ss("EUcal","ec.europa.eu/eurostat/news/release-calendar",r"\.ics|icalendar|calendar-feed|/calendar/|releasecalendar|dissemination/calendar")
 ss('EUinfo','ec.europa.eu/eurostat/publications/link-to-release-calendar',r'ics\b|icalendar|api/dissemination|\.csv')
 t=plain(get('nyrules','www.newyorkfed.org/privacy/termsofuse','text') or '')
 i=t.find('non-exclusive license')
 emit('nyRules',t[i:i+2640])
 i=t.rfind('Third Party Content')
 emit('nyThird',t[i:i+1000])
if sys.argv[1]=='3':
 t=ss("NYcal","www.newyorkfed.org/research/calendars/nationalecon_cal",r"\.ics|iCalendar|\.csv|\.xls|\.json|FOMC|\bCPI\b|Employment Situation|calendar data")
 emit('nyend',plain(t)[-2400:])
 ss("DOL","www.dol.gov/newsroom/economicdata",r"calendar|\.ics|claims|schedule")
 get("euroRules","ec.europa.eu/eurostat/en/help/copyright-notice")

