"""Read conditions for data rights review."""
import re, html, urllib.request
url='https://www.newyorkfed.org/privacy/termsofuse'
with urllib.request.urlopen(url,timeout=10) as res:
    raw=res.read().decode('utf8','ignore')
s=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw))).split())
print("::notice::"+s[s.find('The New York Fed grants'):][:5800])
