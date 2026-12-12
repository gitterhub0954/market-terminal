"""Verify direct NIPA quarterly identities without logging observations."""
import urllib.request, csv, io
with urllib.request.urlopen('https://apps.bea.gov/national/Release/TXT/NipaDataQ.txt',timeout=40) as res:
    rows = list(r for r in csv.reader(io.TextIOWrapper(res)) if len(r)==3 and r[1]=='2025Q1')
m={k:float(v.replace(',','')) for k,_,v in rows if v.replace(',','').replace('.','').replace('-','').isdigit()}
for a in ('A055RC','A551RC'):
    print('::notice::'+a+' + corporate income taxes matches '+str([k for k in m if abs(m[k]-m[a]-m['A054RC'])<=1]))
    print('::notice::'+a+' - net dividends matches '+str([k for k in m if abs(m[k]-m[a]+m['A056RC'])<=1]))
