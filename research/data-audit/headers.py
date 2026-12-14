from international import *
for flow in flows:
 try:
    stream=archive(flow)
    head=next(stream)
    # Dimension names and enumerated codes only. No observation columns or values.
    n=next(i for i,s in enumerate(head) if re.match(r"\d{4}",s))
    codes=[set() for _ in range(n)]
    for row in stream:
        for i,v in enumerate(row[:n]):
            if ":" in v and re.fullmatch(r"[A-Za-z0-9_-]{1,14}",v.split(":")[0]):codes[i].add(v.split(":")[0])
    print("::notice::SCHEMA",flow,n,[(h,sorted(c)[:12]) for h,c in zip(head[:n],codes)][:32])
 except Exception as e:
    print("::notice::",flow,requests.get("WS_"+flow),type(e).__name__)
    if getattr(e,'code',None) in (403,429):break

