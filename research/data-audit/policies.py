from concurrent.futures import ThreadPoolExecutor
import re,html,time,urllib.request as ur
policies={
"bis1":"https://www.bis.org/statistics/about.htm","bis2":"https://data.bis.org/about","bis3":"https://www.bis.org/statistics/about_bis_stats.htm","bis4":"https://www.bis.org/about/terms-conditions",
"world":"https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets","world2":"https://datacatalog.worldbank.org/public-licenses",
"can":"https://www.bankofcanada.ca/valet/docs","OECD":"https://www.oecd.org/en/about/terms-conditions.html",
"cme":"https://www.cmegroup.com/market-data/distributor/market-data-licensing.html","binance":"https://www.binance.com/en/terms","coinbase":"https://www.coinbase.com/legal/market_data", "kraken":"https://www.kraken.com/legal","glass":"https://glassnode.com/terms-and-conditions","coin":"https://community-api.coinmetrics.io/",
"eia":"https://www.eia.gov/about/copyrights_reuse.php","ons":"https://www.ons.gov.uk/methodology/copyright","jpx":"https://www.jpx.co.jp/english/term-of-use/","nasdaq":"https://www.nasdaq.com/legal","atlfed":"https://www.atlantafed.org/utility/terms-of-use","spdr":"https://www.ssga.com/us/en/intermediary/terms-of-use","nyse":"https://www.nyse.com/market-data/real-time/agreements"}
def check(item):
    k,u=item
    try:
        time.sleep(1.3)
        with ur.urlopen(u,timeout=13) as r:
            h=r.read(3800000).decode('utf8','ignore')
        s=(html.unescape(re.sub("<[^>]+>"," ",re.sub(r"(?is)<(script|style).*?</\1>"," ",h)))).lower().split()
        text=" ".join(s)
        marks=[x for x in ["creative commons","reproduce","reproduction","redistribute","redistribution","commercial","bulk","written permission","prior written","data providers","rights reserved","market data","third party","third-party","about bis statistics","authorisation","personal use","terms of use","license","licence","noncommercial","cc by","prohibited","attribution","copyright","api key"] if x in text]
        if k.startswith("bis"):
            links=re.findall(r'href="([/a-zA-Z_.-]*(?:terms|about_bis|copyright|about-stat)[/a-zA-Z_.-]*)"',h)
            marks+=sorted(set(links))[:12]
            if "statistics" in text :
                for m in re.finditer("copyright|terms and conditions|reproduce|permission|commercial",text):
                    frag=re.sub("[^a-z .,-]"," ",text[max(m.start()-42,0):m.end()+185])
                    if "statistic" in frag:marks.append(frag)
                    if len(marks)>19:break
        return k,marks
    except Exception as e:return k,getattr(e,"code",type(e).__name__)
policies={k:v for k,v in policies.items() if k in ["spdr","jpx","eia","binance","can","bis4"]}
policies.update(bisstats="https://www.bis.org/statistics/index.htm",bisstats2="https://data.bis.org/terms",bisstats3="https://www.bis.org/statistics/about")
with ThreadPoolExecutor(4) as pool:
    items=list(pool.map(check,policies.items()))
    for i in range(0,len(items),3):print("::notice::Rights",items[i:i+3])

