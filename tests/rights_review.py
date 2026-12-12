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
