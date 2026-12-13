import build, economic_calendar as cal
from datetime import UTC,datetime
now=datetime.now(UTC).replace(microsecond=0)
def fetch(u):
    try: return build.fetch(u)
    except Exception as e:
        print("::notice::Fetch",u.split('?')[0],type(e).__name__,getattr(e,'code',None))
        raise
result=cal.collect(fetch,now)
cal.validate(result,now)
for k,x in result.items():print("::notice::",k,x)
