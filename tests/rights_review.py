"""New York Fed official Markets API documentation."""
import json,urllib.request
for path in ('markets','markets/docs','markets/markets-api.json','markets/api/markets-api.json','markets/docs/swagger.json','markets/api/swagger.json','markets/swagger.json'):
    try:
        raw=urllib.request.urlopen('https://markets.newyorkfed.org/'+path,timeout=10).read()
        if raw[:1]==b'{':
            data=json.loads(raw)
            print('::notice::'+path+' '+str([k for k in data.get("paths",{}) if 'repo' in k or 'effr' in k])[:1200])
            break
        import re
        print('::notice::'+path+' '+str(re.findall(r'.{0,30}(?:\.js|\.yaml|\.json).{0,20}',raw.decode('utf8','ignore'))[-10:]))
    except Exception as e:print('::notice::'+path+' '+str(e))
