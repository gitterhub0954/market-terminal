from urllib.request import urlopen
import json
from sources import NY, NY_PATHS, authorize
s=urlopen("https://markets.newyorkfed.org/static/docs/markets-api.yml").read().decode()
i=s.find('/rp/results/search.')
print('::notice::'+s[i:i+2000].replace('\n',' '))
url=NY+NY_PATHS[1]+'?startDate=2026-11-02&endDate=2026-11-04'
authorize(url)
data=json.load(urlopen(url))
print('::notice::'+str(data)[:2900])
