#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
octave --quiet --no-gui validate_matlab.m
tmp=$(mktemp -d)
cd "$tmp"
cp "$root"/{mac.v,test_mac.v,silicon.inp,rail.cir} .
iverilog -g2012 -o mac mac.v test_mac.v
vvp mac | grep -E '^(cycle|[0-9]+,)' > "$root/out/mac.csv"
test "$(wc -l < "$root/out/mac.csv")" = 1025
yosys -q -p 'read_verilog mac.v; synth -top mac; check -assert; write_json mac.json'
ngspice -b rail.cir > rail.log
if command -v ccx >/dev/null; then
  ccx silicon > ccx.log
else
  LD_LIBRARY_PATH=/opt/ttccx/usr/lib/x86_64-linux-gnu /opt/ttccx/usr/bin/ccx silicon > ccx.log
fi
python3 - "$root/out" <<'PY'
import sys,json,numpy as np
from collections import Counter
from pathlib import Path
out=Path(sys.argv[1])
cells=Counter(c['type'] for c in json.load(open('mac.json'))['modules']['mac']['cells'].values())
(out/'synthesis.csv').write_text('gate,count\n'+''.join(f'{k},{v}\n' for k,v in sorted(cells.items())))
a=np.loadtxt('rail.dat',skiprows=1)
assert len(a)>1000 and abs(a[0,1]-.99)<1e-5 and a[:,1].min()<.96
np.savetxt(out/'rail.csv',a,delimiter=',',header='seconds,die_V,source_A',comments='')
s=np.array([[float(x) for x in l.split()] for l in open('silicon.dat') if l.strip() and l.split()[0].isdigit()])
assert len(s)==8 and np.allclose(s[:,2:4],-130000*2.6e-6*50/.72,atol=.0001) and abs(s[:,4:]).max()<1e-6
np.savetxt(out/'silicon.csv',s,delimiter=',',header='element,point,xx_MPa,yy_MPa,zz_MPa,xy_MPa,xz_MPa,yz_MPa',comments='')
print('rail min',a[:,1].min(),'stress',s[0,2],'gates',sum(cells.values()))
PY

