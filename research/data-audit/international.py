from metrics import obtain,results,requests,metric
import zipfile,csv,io,re
from europe import stamp
flows="DSR GLI TC CBTA EER CBPOL SPP".split()
def url(flow):
    return "https://data.bis.org/static/bulk/WS_"+flow+"_csv_col.zip"

def archive(flow):
    data=obtain(url(flow),"WS_"+flow)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        files=[f for f in z.infolist() if f.filename.endswith(".csv")]
        if len(files)!=1 or files[0].file_size>190000000:raise ValueError
        with z.open(files[0]) as stream:
            yield from csv.reader(io.TextIOWrapper(stream,encoding="utf-8-sig"))

