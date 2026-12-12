"""One-off review of documented usage constraints and field definitions, no observations."""
import html, json, os, re, time, urllib.parse, urllib.request
for url, phrase in [
 ('https://fred.stlouisfed.org/docs/api/terms_of_use.html','affixed'),
 ('https://fred.stlouisfed.org/legal/','II. Prohibited Use All'),
 ('https://www.newyorkfed.org/markets/rrp_faq','Terms of Use'),
 ('https://www.newyorkfed.org/markets/reference-rates','Terms of Use'),
 ('https://www.newyorkfed.org/terms-of-use','Terms of Use')]:
    try:
        raw=urllib.request.urlopen(url,timeout=10).read().decode('utf8','ignore')
        s=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw))).split())
        print('::notice::'+url+' '+s[max(s.find(phrase),0):][:1750]+' '+str(re.findall('href="([^"]*(?:terms|disclaimer|conditions)[^"]*)"',raw,re.I)[:5]))
    except Exception:print('::notice::unavailable '+url)
meta=[]
for sid in 'DEXUSEU DGS2 DGS10 DFII10 PCEPILFE ICSA UNRATE WALCL WTREGEN DTWEXBGS DGS30 CP DGS5 DCPN30 RIFSPPNA2P2D30NB CPATAX DRTSCILM DRBLACBS DFII5 DFF'.split():
    time.sleep(.8)
    q=urllib.parse.urlencode(dict(series_id=sid,api_key=os.environ['FRED_API_KEY'],file_type='json'))
    try:
        row=json.load(urllib.request.urlopen('https://api.stlouisfed.org/fred/series?'+q,timeout=12))['seriess'][0]
        meta.append([row[k] for k in ('id','title','units','frequency_short','observation_start')]+['copyright' in row.get('notes','').lower()])
    except Exception:meta.append([sid,'unavailable'])
for i in range(0,len(meta),5):print('::notice::'+str(meta[i:i+5]))
