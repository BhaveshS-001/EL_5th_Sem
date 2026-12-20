from pathlib import Path
import csv, math
base=Path(__file__).parent
def rows(name):
 with open(base/name,encoding='utf8') as f:return list(csv.DictReader(f))
a=0
trace=rows('out/signal_check.csv')
assert len(trace)==2048
for k,row in enumerate(trace):
 x,y=(255,255) if k<300 else ((17*k+1)%256,(93*k+3)%256)
 a=0 if k in (511,1023) else (a+x*y)%2**24
 assert a==int(row['actual'])==int(row['expected'])
print('2048 MAC samples match')
bins=rows('out/bins.csv')
assert len(bins)==16 and len(rows('out/positions.csv'))==502
assert abs(sum(float(r['watts']) for r in bins)-.00029821698)<1e-12
assert abs(sum(float(r['share']) for r in bins)-1)<1e-9
assert len(rows('out/pinmap.csv'))==48
print('Power, placement count and connector count verified')
d=rows('full.csv')
assert len(d)==990
assert len(rows('out/scenarios.csv'))==60 and len(rows('out/sensitivity.csv'))==18
for i in range(0,990,33):
 g=d[i:i+33]
 assert [float(r['delay_s']) for r in g]==[j/8 for j in range(33)]
 a=[float(r['trip_s'])>=0 for r in g]
 assert a==sorted(a)
print('30 monotone delay sweeps')
e=[abs(float(r['actual_C'])-float(r['predicted_C'])) for r in rows('out/surrogate.csv')]
print('Surrogate samples, MAE, RMSE and maximum error',len(e),sum(e)/len(e),math.sqrt(sum(x*x for x in e)/len(e)),max(e))
c=rows('out/cycling.csv')
f=[float(r['increment']) for r in c if r['n']=='12' and r['cycle']=='5']
print('Cycle 5 ratio',f[-1]/f[0])
assert len(c)==45 and len(rows('out/cht.csv'))==7 and len(rows('out/boiling.csv'))==48
print('Solver table sizes checked')
