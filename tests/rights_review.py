"""Confirm the schema and date limits of the official NY Fed APIs."""
import json,urllib.request,time
from sources import NY, NY_PATHS, allowed
assert all(allowed('ny',a) for a in ('fetch','process','publish'))
for path in NY_PATHS:
    time.sleep(1)
    try:
        data=json.load(urllib.request.urlopen(NY+path+'?startDate=2026-11-02&endDate=2026-11-04',timeout=15))
        print('::notice::'+path+' '+str(list(data))+' '+str(next(iter(data.values()))[0])[:950])
    except Exception as e: print('::notice::'+path+' '+str(e))
from urllib.error import HTTPError
import re
for path in ('static/docs/markets-api.html','api/rp/reverserepo/all/results/search.json?startDate=2026-11-02&endDate=2026-11-04'):
    try:
        s=urllib.request.urlopen('https://markets.newyorkfed.org/'+path).read().decode()
        print('::notice::'+str(re.findall(r'.{0,80}(?:\.js|\.yaml|\.json|rp/).{0,60}',s)[-10:]))
    except HTTPError as e: print('::notice::'+str(e.read(550)))
