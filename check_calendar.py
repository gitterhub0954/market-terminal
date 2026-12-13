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
 t=get('NY','www.newyorkfed.org/research/calendars/nationalecon_cal','text') or ''
 for word in ('Employment Situation','December','FOMC','Eastern','December 2026'):
  i=t.find(word)
  emit('NY'+word, ' '.join(t[i-640:i+220].split()) if i>=0 else '-')
 emit('NYtimes', [l.strip()[:190] for l in t.splitlines() if re.search(r'(?i)2027|all times|FOMC|\.ics|2026|ts-accordion-heading',l)][:30])
 t=plain(get('NYrules','www.newyorkfed.org/privacy/termsofuse','text') or '')
 i=t.find('non-exclusive license')
 emit('NYcond',t[i+1100:i+3650])
if sys.argv[1]=='2':
 for k,url in [('eupage','ec.europa.eu/eurostat/news/release-calendar'),('euinfo','ec.europa.eu/eurostat/publications/link-to-release-calendar')]:
  t=get(k,url,'text') or ''
  emit(k,plain(t)[-2000:])
  emit(k+'l',[l.strip()[:350] for l in t.splitlines() if re.search(r'(?i)\.ics|/ical|icalendar|/api/|\.csv|\.xlsx|\.xml|getCalendar|/calendar|<iframe|rss|\.json',l) and 'Analytics' not in l][-16:])
 t=get('BEA','www.bea.gov/news/schedule/ics/online-calendar-subscription.ics','text') or ''
 emit('BEAuntil',re.findall(r'DTSTART.*',t)[-7:])
 emit('BEAevents',[e[:360] for e in t.split('BEGIN:VEVENT') if re.search(r'202612\d\dT|202701\d\dT',e) and 'SUMMARY:' in e][-6:])
if sys.argv[1]=='3':
 t=get('ecb','www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html','text') or ''
 emit('ecb',plain(t[t.find('<main'):])[:1550])
 t=get('bea','www.bea.gov/news/schedule','text') or ''
 emit('beaDates',plain(t)[-2600:])
 ss("beaRights","www.bea.gov/help/faq/139",r'public domain|copyright|permission|citation|reproduce')
 t=get('fedgov','www.whitehouse.gov/omb/information-regulatory-affairs/statistical-programs-standards/','text') or ''
 emit('pfei',[l[:480] for l in t.splitlines() if re.search('PFEI|Principal Federal Economic Indicators',l)][:4])
 get('apple','www.apple.com/legal/internet-services/terms/site.html')

