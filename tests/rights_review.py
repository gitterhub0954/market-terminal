"""NY Fed published OpenAPI specification."""
from urllib.request import urlopen
from urllib.parse import urljoin
import re
url='https://markets.newyorkfed.org/static/docs/markets-api.html'
txt=urlopen(url).read().decode()
print('::notice::'+txt[-1300:].replace('\n',' ').replace('\r',''))
for path in re.findall(r'url:\s*["\x27]([^"\x27]*)',txt):
    url2=urljoin(url,path)
    if not url2.startswith("https://markets.newyorkfed.org/"):continue
    s=urlopen(url2).read().decode()
    print('::notice::'+str(re.findall(r'.{0,30}/rp/.{0,100}',s)[:20]))
    i=s.find('/rp/')
    print('::notice::'+s[i:i+1900].replace('\n',' '))
