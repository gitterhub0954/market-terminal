"""Column and contract identification only. Suppress every numeric observation."""
import csv, io, re, json, html
from probe import fetch,base
from pypdf import PdfReader

def emit(k,out): print("::notice::MAP "+k+" "+json.dumps(out,ensure_ascii=False))
def examine(k,path,pdf):
    text=fetch(base+path).decode("cp932")
    rows=list(csv.reader(io.StringIO(text)))
    # Only product identifiers, no price fields.
    def code(t):return t if re.fullmatch(r"[a-zA-Z][A-Za-z0-9 /_().-]{2,36}",t) and not re.search(r"\d{4,}",t) else "_"
    def kind(x):
        if not x:return "null"
        if re.fullmatch("[12]\\d{7}",x):return "ymd?"
        if re.fullmatch("[0-9]{2}:[0-9:]+",x):return "time"
        if re.fullmatch("[-0-9,.]+",x):return "num"
        return "str"
    docs=PdfReader(io.BytesIO(fetch(base+pdf)))
    pages=[page.extract_text(extraction_mode="layout") for page in docs.pages[:1]]
    headings=[re.sub("[^A-Za-z一-龠ぁ-んァ-ン・/ ()年]","",line) for line in pages[0].splitlines()]
    names=sorted({code(r[3 if k!="ir" else 8]) for r in rows if len(r)>10})
    out=dict(legend=names[:45],header=[s[:220] for s in headings if len(s.strip())>10][:9],
       layout=list(dict.fromkeys(" ".join(map(kind,r)) for r in rows))[:4])
    # Match PDF positions to CSV columns by equality in memory.
    def normal(s):return re.sub(r"\.0+$","",s.replace(",","").strip())
    hits={}
    for line in pages[0].splitlines():
        toks=[normal(v) for v in re.findall(r"(?<![A-Za-z])[-+]?\d[\d,]*(?:\.\d+)?",line)]
        for r in rows:
            vals=list(map(normal,r))
            indices=[vals.index(v) if v in vals and vals.count(v)==1 and len(v)>1 else None for v in toks]
            if sum(x is not None for x in indices)>=4:
                key=','.join('-' if x is None else str(x) for x in indices)
                hits[key]=hits.get(key,0)+1
    out['crosswalk']=sorted(hits,key=hits.get,reverse=True)[:6]
    emit(k,out)
def paths(slug):
    data=fetch(base+"/en/historical/"+slug+"/").decode()
    tags=list(dict.fromkeys(re.findall(r"(?:[a-zA-Z/_.-]+)(?:CSV|csv|zip|\.xls|\.php|\.cgi|PDF)[\w./-]*",data)))
    links=[x for x in tags if not re.search(r'\d{5,}',x)]
    ids=re.findall(r'<(?:select|form|input)\s[^>]*?(?:id|name)="([\w_-]+)"',data)
    emit(slug,[links[:40],list(dict.fromkeys(ids))[:45]])
for slug in ("cfd","fx","futures"):
 try: paths(slug)
 except Exception as e: emit(slug,type(e).__name__)
for name,temp in (("fx","/kawase/document/PRT-010-{}-003-20261211.{}"),("cfd","/kawase/document/PRT-010-{}-015-20261211.{}"),("ir","/publication/document/daily_statis_20261211{}.{}")):
 try:examine(name,temp.format("CSV","CSV") if name!="ir" else temp.format("","csv"), temp.format("PDF","PDF") if name!="ir" else temp.format("_hp","pdf"))
 except Exception as e: emit(name,[type(e).__name__,getattr(e,"code",None)])

