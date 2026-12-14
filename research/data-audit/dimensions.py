from europe import *
import urllib.request as ur
from metrics import requests
for k in ["housing","jobs","hicp26","industry"]:
 try:
    info=json.loads(obtain(urls[k].split("&")[0]+"&geo=EU27_2020&lastTimePeriod=1",k))
    print("::notice::SCHEMA",k,{dim:[c for c in cat['category']['index'] if re.fullmatch("[A-Z0-9_-]+",c)][:16] for dim,cat in info["dimension"].items() if dim!="time"})
 except Exception as e:print("::notice::FAIL",k,requests.get(k),type(e).__name__)

import policies
