import urllib.request,re,html
from build import ny_series
for url in ('https://docs.coinmetrics.io/coinmetrics/packages/coin-metrics-community-data','https://docs.coinmetrics.io/packages/coin-metrics-community-data'):
    try:
        raw=urllib.request.urlopen(url,timeout=10).read().decode('utf8','ignore')
        s=' '.join(html.unescape(re.sub('<[^>]*>',' ',re.sub('(?is)<(script|style).*?</\\1>','',raw))).split())
        print('::notice::'+url+' '+s[:50]+' '+' '.join(re.findall('(?i).{0,80}(?:creative commons|cc by|non-commercial|license|per 6 seconds).{0,170}',s)[:7]))
    except Exception as e: print('::notice::'+url+' '+str(e))
rows=ny_series('rrp')
print('::notice::ON RRP '+str(len(rows))+' '+str(rows[-1]))
