import urllib.request as ur,re,html
for page in ["https://data.bis.org/help/legal","https://www.clickkabu365.jp/en/start/start02.html"]:
    try:
        h=ur.urlopen(page,timeout=12).read(4000000).decode('utf8','ignore')
        s=" ".join(html.unescape(re.sub("<[^>]+>"," ",re.sub(r"(?is)<(script|style).*?</\1>"," ",h))).split())
        if "bis.org" in page:
            print("::notice::",s[s.find("For the avoidance"):s.find("The BIS reserves the right to monitor")][:3350].replace("%"," percent"))
        else:
            print("::notice::",sorted(set(re.findall(r"\b\d\d?:\d\d\b",s)))[:45],[x for x in ["JST","Daylight","US summer","Last Trading","Nikkei","NASDAQ","U.S."] if x in s])
    except Exception:pass

