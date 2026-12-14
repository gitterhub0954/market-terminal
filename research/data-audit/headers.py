import re,urllib.request as ur, urllib.parse as up, time, html
def page(url):
    time.sleep(1.05)
    with ur.urlopen(url,timeout=14) as r:
        return r.read(3900000).decode('utf8','ignore')
try:
    u="https://www.bis.org/statistics/index.htm"
    t=page(u)
    m=re.search(r'<a[^>]*href="([^"]*)"[^>]*>[^<]{0,40}Terms of permitted use',t,re.I)
    print("::notice::",re.findall(r'.{0,180}Terms of permitted use.{0,150}',t,re.I)[:2])
    if m:
        u=up.urljoin(u,m[1])
        if up.urlparse(u).hostname in ("www.bis.org","data.bis.org"):
            h=page(u)
            if h.startswith("%PDF"):
                import io
                from pypdf import PdfReader
                doc=PdfReader(io.BytesIO(ur.urlopen(u,timeout=12).read()))
                h=" ".join(p.extract_text() for p in doc.pages[:3])
            plain=" ".join(html.unescape(re.sub("<[^>]+>"," ",re.sub(r"(?is)<(script|style).*?</\1>"," ",h))).split())
            for i in [0,-1]:
                a=plain.lower().find("terms of permitted") if not i else max(0,len(plain)-2300)
                print("::notice::",re.sub("[^A-Za-z ,.-]"," ",plain[max(a,0):][:2500]))
except Exception as e:print("::notice::",type(e).__name__)
for p in ["tr","service/service01","service/service03","start/start02","start/start03","start/start04","start/start05"]:
    try:
        h=page("https://www.clickkabu365.jp/en/"+p+".html")
        s=" ".join(re.sub("<[^>]+>"," ",h).lower().split())
        print("::notice::",p,[x for x in ["nikkei","nasdaq","reset","10 yen","100 yen","× 10","× 100","trading hours","dividend","interest","last trading","friday","monday","december","japan standard","summer time","contract size","multiplier","final settlement","contract unit","rollover","trading unit","jst"] if x in s])
    except Exception:pass

