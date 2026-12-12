from build import ny_series
rows=ny_series('rrp')
print('::notice::ON RRP '+str(len(rows))+' '+str(rows[-1]))
