"""Read short policy passages for manual review. No data downloads."""
import urllib.request, re, html
from concurrent.futures import ThreadPoolExecutor
urls = """fred https://fred.stlouisfed.org/docs/api/terms_of_use.html
legal https://fred.stlouisfed.org/legal/
cftc https://www.cftc.gov/WebPolicy/index.htm
cftc2 https://www.cftc.gov/Transparency/opengovernment/index.htm
chicago https://www.chicagofed.org/utilities/terms-of-use
nyfed https://www.newyorkfed.org/terms
fed https://www.federalreserve.gov/disclaimer.htm
bea https://www.bea.gov/about/policies-and-information
bls https://www.bls.gov/bls/linksite.htm
eia https://www.eia.gov/about/copyrights_reuse.php
treasury https://home.treasury.gov/footer/privacy-act-and-privacy-impact-assessments/website-policies-and-notices
coin https://raw.githubusercontent.com/coinmetrics/data/master/README.md
alt https://alternative.me/crypto/fear-and-greed-index/#api
tv https://www.tradingview.com/policies/
philly https://www.philadelphiafed.org/about-us/privacy-notice
sec https://www.sec.gov/privacy
french https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
stl https://www.stlouisfed.org/legal
nyu https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html
chic2 https://www.chicagofed.org/utilities/legal-notices"""
def policy(line):
    k,u=line.split()
    try:
        with urllib.request.urlopen(u,timeout=12) as res:
            raw=res.read(1000000).decode('utf8','ignore')
        s=html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw)))
        s=' '.join(s.split())
        hits=re.findall(r'(?i).{0,55}(?:redistribut|public domain|must (?:include|provide)|copyright|commercial use|attribution|provided that|reproduce|creativecommons|widget|api key|reprint|permitted to|permission to|machine-readable|automated).{0,160}',s)
        return k+' '+s[:70]+' '+' '.join(hits[:20 if k in ("fred","legal","tv") else 6])
    except Exception as e: return k+' '+str(e)
with ThreadPoolExecutor(4) as pool:
    results=list(pool.map(policy,urls.splitlines()))
for i in range(0,len(results),2):
    print("::notice::"+' | '.join(results[i:i+2]).replace('%','%25'))
