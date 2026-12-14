from probe import fetch,base
import re, json, html
for key in ("cfd","fx","futures"):
 try:
    t=fetch(base+"/en/historical/"+key+"/").decode()
    tags=re.findall(r'<(?:input|form|select|button)\b[^>]*>',t)
    shown={}
    for tag in tags:
        d=dict(re.findall(r'(\w+)="([^"]*)"',tag))
        if d.get("id")=="historical_form":shown["form"]=[d.get("method"),d.get("action")]
        name=html.unescape(d.get("name",""))
        if not re.fullmatch(r'[\w\[\]-]{1,120}',name) or re.search("token|csrf",name,re.I):continue
        v=html.unescape(d.get("value",""))
        if "product" in name:
            if key=="fx" and v not in ("EUR/USD","USD/JPY","USD/JPY-Large"):continue
            if key=="cfd" and not re.search("N|Q|NAS|JPY",v):continue
        if d.get("type")=="hidden" and not re.search("period|type|submit",name,re.I):continue
        if not re.fullmatch(r"[\w./ -]{0,62}",v):v="other"
        shown.setdefault(re.sub(r"\[\d+\]","[]",name),[]).append(v)
    print("::notice::FORM",key,json.dumps(shown,ensure_ascii=False)[:3900])
    # Product labels and publicly declared form limits.
    t=" ".join(html.unescape(re.sub(r"<[^>]*>"," ",re.sub(r"(?is)<(script|style).*?</\1>"," ",t))).split())
    print("::notice::LIMIT",key,[m.group() for m in re.finditer(r"(?i).{0,30}(?:up to|maximum|limited to|Nikkei|NASDAQ|at once|restriction|more than|download period|one time|per request|selectable|at a time).{0,63}",t)][:9])
 except Exception as e: print("::notice::",key,type(e).__name__)

