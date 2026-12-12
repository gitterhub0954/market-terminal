from build import ny_series, coin_data
import traceback
for fn in [lambda:ny_series('rrp'),lambda:coin_data()['btc']]:
    try:
        rows=fn()
        print('::notice::'+str(len(rows))+' '+str(rows[-1]['date']))
    except Exception as e:
        print('::warning::'+str(e)+' '+str(traceback.extract_tb(e.__traceback__)[-3:]))
