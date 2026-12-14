from international import *
for flow in flows:
 try:
    stream=archive(flow)
    head=next(stream)
    n=head.index("Series")
    cols=[i for i in range(n) if head[i] in ("FREQ","REF_AREA","BORROWERS_CTY","EER_TYPE","EER_BASKET","UNIT_TYPE","CURRENCY","TRANSFORMATION","UNIT_MEASURE","UNIT_MULT","TC_ADJUST","TC_LENDERS","TC_BORROWERS","COMP_METHOD","DSR_BORROWERS","L_INSTR","L_POS_TYPE","LENDERS_SECTOR","BORROWERS_SECTOR","CURR_DENOM","VALUE")]
    sets={i:set() for i in cols}
    for r in stream:
        for i in cols:
            if re.fullmatch(r"[A-Za-z0-9_-]{1,14}",r[i]):
                label=r[i+1] if head[i] not in ("REF_AREA","BORROWERS_CTY","CURRENCY") or r[i] in ("US","XM","JP","3P","5J","5A","5B","5C","5D","5E","5F","5G","5H","5I","5K","5L","5R","5S","5T","5U","5W","5X","5Z","4T","4U","4V","4W","4X","4Y","4Z","1C","1N") else ""
                sets[i].add(r[i]+":"+re.sub("[^A-Za-z -]","",label)[:60])
    print("::notice::SCHEMA",flow,{head[i]:sorted(sets[i])[:130] for i in cols}.__str__()[:3500])
 except Exception as e:print("::notice::",flow,type(e).__name__)

