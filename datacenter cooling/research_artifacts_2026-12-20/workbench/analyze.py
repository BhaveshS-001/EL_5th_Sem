import pandas as pd
d=pd.read_csv('full.csv')
assert len(d)==990
for k,g in d.groupby(['fluid','control','peak_W']):
 a=g.trip_s>=0
 print(k, a.sum(),g.delay_s[a].min(),g.delay_s[~a].max(),a.is_monotonic_increasing)
