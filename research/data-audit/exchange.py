from datetime import date
import csv,io,urllib.parse as up
from metrics import obtain

names={"cfd":"HistoricalCfdData","fx":"HistoricalData","futures":"HistoricalFuturesData"}
fields={"cfd":"settlement_price open high low last day_settlement_price day_before_ratio equivalent_rate divident_equivalent trading_volume open_interest","fx":"settlement_price open high low last day_settlement_price day_before_ratio swap_point trading_volume open_interest","futures":"open high low last trading_volume official_closing_price day_settlement_price open_interest_quantity exercise_price exercise_volume exercised volatility"}
def link(kind,start,end,products):
    name=names[kind]
    params={name+"[submit_type]":"csv"}
    for key,d in [("start",start),("end",end)]:
        pref=name+f"[period_{key}]"
        params[pref[:-1]+"_type]"]="date"
        for part in ("year","month","day"):params[pref+"["+part+"]"]=getattr(d,part)
    for n,vals in products.items():params[name+f"[product_type{n}][]"]=vals
    if kind=="futures":params[name+"[product_type2]"]="1"
    params[name+"[get_preference_all][]"]="all"
    params[name+"[get_preference][]"]=fields[kind].split()
    return f"https://www.tfx.co.jp/historical/{kind}/result?"+up.urlencode(params,doseq=True)

