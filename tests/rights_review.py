"""Read conditions for data rights review."""
import re, html, urllib.request
for url in ['https://www.newyorkfed.org/privacy/termsofuse','https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates','https://www.newyorkfed.org/markets/desk-operations/reverse-repo','https://www.federalreserve.gov/econres/notes/feds-notes/updates-to-the-recession-risk-and-the-excess-bond-premium-20161006.html','https://www.cboe.com/terms/','https://www.ishares.com/us/terms-and-conditions','https://www.sec.gov/about/developer-resources','https://www.ice.com/terms-of-use']:
    try:
        with urllib.request.urlopen(url,timeout=10) as res:
            if res.headers.get_content_type()!='text/html':continue
            raw=res.read(1000000).decode('utf8','ignore')
        s=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw))).split())
        print('::notice::'+url+' '+s[:50]+' '+' '.join(re.findall('(?i).{0,80}(?:redistribut|permission|proprietary|copyright|reproduction|terms of use|commercial|public domain).{0,200}',s)[:10]))
    except Exception:print('::notice::unavailable '+url)
