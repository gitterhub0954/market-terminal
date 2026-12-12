"""Read short policy passages for manual review. No data downloads."""
import urllib.request, re, html
from concurrent.futures import ThreadPoolExecutor
urls = """fred https://fred.stlouisfed.org/docs/api/terms_of_use.html
legal https://fred.stlouisfed.org/legal/
cftc https://publicreporting.cftc.gov/api/views/gpe5-46if.json
gov https://www.law.cornell.edu/uscode/text/17/105
fed https://www.federalreserve.gov/disclaimer.htm
ny https://www.newyorkfed.org/terms-of-use
chicago https://www.chicagofed.org/utilities/legal-notices
alt https://alternative.me/crypto/fear-and-greed-index/#api
nyu https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html
coin https://raw.githubusercontent.com/coinmetrics/data/master/README.md
bea https://www.bea.gov/help/faq/139
cftcgov https://catalog.data.gov/dataset/traders-in-financial-futures-futures-only
nyrepo https://www.newyorkfed.org/markets/reference-rates/terms-of-use
tv https://www.tradingview.com/widget/
fed2 https://www.federalreserve.gov/econres/notes/feds-notes/updates-to-the-recession-risk-and-the-excess-bond-premium-20161006.html
dol https://www.dol.gov/general/aboutdol/copyright
soda https://dev.socrata.com/docs/app-tokens.html
nyterms https://www.newyorkfed.org/terms.html"""
def policy(line):
    k,u=line.split()
    try:
        with urllib.request.urlopen(u,timeout=12) as res:
            raw=res.read(1000000).decode('utf8','ignore')
        s=html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw)))
        s=' '.join(s.split())
        if k=='fred':return s[s.find('restrictions imposed'):s.find('Support The')][:4100]
        if k=='legal':return s[s.find('II. Prohibited Use All'):][:2200]
        if k=='alt':return s[s.rfind('Rules:'):][:650] or ' '.join(re.findall('(?i).{0,80}attribution.{0,220}',s))
        if k=='chicago':return s[s.find('Most materials created'):][:1850]
        hits=re.findall(r'(?i).{0,75}(?:licens|public domain|may (?:not|be)|permission|copyright|data provider|redistribut|free to|citing|attribution|limit|prohibited|usage rules|reproduce).{0,150}',s)
        return k+' '+s[:100]+' '+' '.join(hits[:7])
    except Exception as e: return k+' '+str(e)
with ThreadPoolExecutor(4) as pool:
    results=list(pool.map(policy,urls.splitlines()))
for i in range(0,len(results),2):
    print("::notice::"+' | '.join(results[i:i+2]).replace('%','%25'))
