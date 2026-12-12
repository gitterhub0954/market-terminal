import json, re, html
from datetime import timedelta
from build import TODAY, fetch, registry, urllib
from collections import Counter
end=TODAY
for i in range(6):
    start=end-timedelta(days=364)
    params=dict(startDate=start,endDate=end,operationTypes='Reverse Repo',term='overnight')
    data=json.loads(fetch(registry.NY+registry.NY_PATHS[1]+'?'+urllib.parse.urlencode(params)))['repo']['operations']
    count=Counter(x['operationDate'] for x in data)
    print('::notice::'+str(Counter((x['operationType'],x['term'],x['auctionStatus'],x['operationMethod']) for x in data))+str([(x['operationDate'],x['note']) for x in data if count[x['operationDate']]>1])[:500])
    end=start-timedelta(days=1)
for url in ('https://docs.coinmetrics.io/getting-started','https://docs.coinmetrics.io/getting-started/community-data','https://coinmetrics.io/community-network-data/','https://coinmetrics.io/terms-of-use/'):
    try:
        raw=urllib.request.urlopen(url,timeout=10).read().decode('utf8','ignore')
        s=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw))).split())
        print('::notice::'+url+' '+s[:50]+' '+' '.join(re.findall('(?i).{0,80}(?:creative commons|cc by|community data|non-commercial|license).{0,170}',s)[:7]))
    except Exception as e: print('::notice::'+url+' '+str(e))
