"""CalculiX quarter-package cyclic plasticity, mm, MPa, degrees Celsius."""
import numpy as np
from pathlib import Path
import os,shutil,csv,tempfile,subprocess,re
from concurrent.futures import ThreadPoolExecutor
out=Path(__file__).resolve().parent/'out'
def deck(n,high,yield_stress,cycles,field=None):
 # Uniform runs use a quarter coupon. Mapped runs retain the full axial length.
 length=4 if field is None else 8
 z=[0,1,2,2.05,2.1,2.35,2.6]
 def node(i,j,k):return 1+i+(n+1)*(j+k*(n+1))
 a=['*NODE,NSET=ALL']
 for k,h in enumerate(z):
  for j in range(n+1):
   for i in range(n+1):a.append(f'{node(i,j,k)},{length*i/n},{4*j/n},{h}')
 for idx,(name,E,nu,cte) in enumerate([('CU',110000,.34,17e-6),('JOINT',30000,.35,22e-6),('SI',130000,.28,2.6e-6)]):
  a.append('*ELEMENT,TYPE=C3D8,ELSET='+name)
  for k in range(2*idx,2*idx+2):
   for j in range(n):
    for i in range(n):
     nn=[node(i+x,j+y,h) for h in [k,k+1] for x,y in [(0,0),(1,0),(1,1),(0,1)]]
     a.append(','.join(map(str,[1+i+n*(j+n*k)]+nn)))
  a+=['*MATERIAL,NAME='+name,'*ELASTIC',f'{E},{nu}','*EXPANSION,ZERO=30.',str(cte)]
  if name=='JOINT':a+=['*PLASTIC,HARDENING=KINEMATIC',f'{yield_stress},0.',f'{yield_stress+10},0.1']
  a+=['*SOLID SECTION,ELSET='+name+',MATERIAL='+name]
 a+=['*INITIAL CONDITIONS,TYPE=TEMPERATURE','ALL,30.','*BOUNDARY','1,3,3']
 for k in range(len(z)):
  for i in range(n+1):
   if field is None:a.append(f'{node(0,i,k)},1,1')
   a.append(f'{node(i,0,k)},2,2')
 if field is not None:
  # Symmetry at y=0. Remove axial translation and rotation about y.
  a.extend(['1,1,1',f'{node(n,0,0)},3,3'])
  assert field.shape==(len(z),n+1,n+1)
  mapped='\n'.join(f'{i},{v:.8f}' for i,v in enumerate(field.ravel(),1))
 for T in [high,30.]*cycles:
  a+=['*STEP,INC=200','*STATIC','0.25,1.,1e-6,0.25','*TEMPERATURE',mapped if field is not None and T==high else f'ALL,{T:.8f}','*EL PRINT,ELSET=JOINT,FREQUENCY=9999','S,PEEQ','*END STEP']
 return '\n'.join(a)+'\n'
def run(args,field=None):
 n,high,ys=args
 cycles=5
 d=Path(tempfile.mkdtemp())
 (d/'pkg.inp').write_text(deck(n,high,ys,cycles,field))
 env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
 ccx=shutil.which('ccx')
 if not ccx:
  ccx='/opt/ttccx/usr/bin/ccx'
  env['LD_LIBRARY_PATH']='/opt/ttccx/usr/lib/x86_64-linux-gnu'
 job=subprocess.run([ccx,'pkg'],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=240)
 if job.returncode or 'Job finished' not in job.stdout:
  raise RuntimeError((d,job.stdout[-1300:]))
 text=(d/'pkg.dat').read_text()
 blocks=re.split(r'\n\s*\n',text.strip())
 fields={3:[],8:[]}
 for block in blocks:
  if not block.split()[0].isdigit():continue
  rows=np.fromstring(block,sep=' ').reshape(16*n*n,-1)
  fields[rows.shape[1]].append(rows)
 assert len(fields[3])==len(fields[8])==cycles*2,(d,text[:600],len(fields[3]),len(fields[8]))
 stress=np.array(fields[8])[:,:,2:]
 ep=np.array(fields[3])[:,:,2]
 assert np.isfinite(stress).all() and np.isfinite(ep).all()
 assert np.min(np.diff(ep,axis=0))>=-1e-7
 # Average the outermost 1 x 1 mm footprint, rather than using one singular edge point.
 ids=fields[3][0][:,0].astype(int)-1
 threshold=.75 if field is None else .875
 mask=(ids%n>=threshold*n)&((ids//n)%n>=.75*n)
 assert mask.sum()==(n*n if field is None else n*n//2)
 s=stress
 vm=np.sqrt(((s[:,:,0]-s[:,:,1])**2+(s[:,:,1]-s[:,:,2])**2+(s[:,:,2]-s[:,:,0])**2)/2+3*(s[:,:,3:]**2).sum(axis=2))
 rows=[]
 for k in range(cycles):
  end=2*k+1
  delta=ep[end]-(ep[end-2] if k else 0)
  rows.append([n,high,ys,k+1,vm[end-1,mask].mean(),vm[end,mask].mean(),ep[end,mask].mean(),delta[mask].mean(),delta.max()])
 if n==12 and field is None:
  cells=delta.reshape(2,n,n,8).mean(axis=(0,3))
  np.savetxt(out/f'joint_{round(high)}C.csv',cells,delimiter=',')
 print(rows[-1],flush=True)
 return rows
if __name__=='__main__':
 temp=np.loadtxt(out/'cht.csv',skiprows=1,delimiter=',')[2,5]
 cases=[(4,30.,20),(4,temp,20),(8,temp,20),(4,95.,20),(8,95.,20),(8,95.,15),(8,95.,25),(12,temp,20),(12,95.,20)]
 with ThreadPoolExecutor(2) as pool:res=list(pool.map(run,cases))
 assert abs(res[0][-1][6])<1e-10 and res[4][-1][6]>0
 with open(out/'cycling.csv','w') as f:
  w=csv.writer(f)
  w.writerow('n,high_C,yield_MPa,cycle,hot_vm_MPa,cold_vm_MPa,corner_peeq,increment,max_increment'.split(','))
  for rows in res:w.writerows(rows)
