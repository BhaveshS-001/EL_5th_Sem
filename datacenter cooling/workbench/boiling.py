"""OpenFOAM 1912 Euler-Euler benchmark and dielectric sensitivity cases."""
import numpy as np, os,re,shutil,tempfile,subprocess,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
out=root/'out'
source=Path('/opt/twin/examples/usr/share/doc/openfoam-examples/examples/multiphase/reactingTwoPhaseEulerFoam/RAS/wallBoiling')
def values(p,n):
 body=p.read_text().split('internalField')[1].split(';')[0]
 if 'nonuniform' in body:
  a=np.fromstring(body.split('(')[1].split(')')[0],sep=' ')
  assert len(a)==n
  return a
 return np.full(n,float(body.split()[-1]))
def case(spec,refined=False):
 medium,q,n=spec
 key=f'{medium}_{q}_{n}'+('_half' if refined else '')
 d=Path(tempfile.mkdtemp())/'case'
 shutil.copytree(source,d)
 def edit(file,**items):
  path=d/file
  s=path.read_text()
  for k,v in items.items():
   s,c=re.subn(r'(?m)^(\s*'+k+r'\s+)[^;]+;',lambda a:a[1]+str(v)+';',s)
   assert c,(file,k)
  path.write_text(s)
 def replace(file,a,b):
  path=d/file
  s=path.read_text()
  assert a in s
  path.write_text(s.replace(a,b))
 replace('system/blockMeshDict','(25 75 1)',f'({n} {3*n} 1)')
 edit('system/controlDict',endTime=0.4,writeInterval=0.05,maxCo=.1 if refined else .2,maxDeltaT=.001 if refined else .002)
 edit('0/T.liquid',q=f'uniform {q}')
 if medium=='oil':
  # Illustrative dielectric. Vapour properties and saturation slope are assumed.
  R=8314.46/250
  T=334.15
  ref=417500
  edit('constant/thermophysicalProperties.liquid',molWeight=250,rho=1510,rho0=1510,Cv=1183,Tref=T,Eref=ref,mu=.00058,Pr=.00058*1183/.069)
  edit('constant/thermophysicalProperties.gas',molWeight=250,Cv=950,Tref=T,Eref=ref+111600+101325/1510-R*T,mu=1.2e-5,Pr=1)
  for phase in ('liquid','gas'):
   replace('0/T.'+phase,'uniform 368','uniform 332')
  p=np.linspace(50000,250000,401)
  ts=1/(1/T-R/111600*np.log(p/101325))
  np.savetxt(d/'Tsat_water_1_2bar.csv',np.c_[p,ts],delimiter=',',header='p,Tsat',comments='')
 env=dict(os.environ,WM_PROJECT_DIR='/usr/share/openfoam',FOAM_ETC='/usr/share/openfoam/etc',PWD=str(d))
 for cmd in ['blockMesh','checkMesh','reactingTwoPhaseEulerFoam']:
  with open(d/'log','w') as log:
   r=subprocess.run([cmd],env=env,cwd=d,stdout=log,stderr=subprocess.STDOUT,timeout=480)
  log=(d/'log').read_text()
  if r.returncode or (cmd=='checkMesh' and 'Mesh OK' not in log):
   raise RuntimeError((key,d,log[-850:]))
 times=[]
 frames=[]
 for t in np.arange(1,9)/20:
  folder=d/f'{t:g}'
  count=3*n*n
  a,l,Tg,Tl,P=[values(folder/k,count) for k in ['alpha.gas','alpha.liquid','T.gas','T.liquid','p']]
  err=np.max(abs(a+l-1))
  assert a.min()>=-1e-5 and a.max()<=1.00001 and err<1e-5 and P.min()>0 and np.isfinite(Tg+Tl).all()
  if refined: frames.append(a.copy())
  times.append([medium,q,n,t,a.mean(),a.max(),Tl.max()-273.15,Tg.max()-273.15,P.min(),P.max(),err])
 y,x=np.indices((3*n,n))
 field=np.c_[(x.ravel()+.5)*50/n,(y.ravel()+.5)*2000/(3*n),a,Tl-273.15,Tg-273.15,P]
 np.savetxt(out/f'boil_{key}.csv',field,delimiter=',',header='x_mm,y_mm,vapour,liquid_C,gas_C,p_Pa',comments='')
 if refined:
  np.savetxt(out/f'frames_{key}.csv',np.array(frames).T,delimiter=',',fmt='%.10g',header=','.join(f't{i*50}_ms' for i in range(1,9)),comments='')
 print(key,times[-1],flush=True)
 return times
if __name__=='__main__':
 specs=[('water',100000,12),('oil',0,12),('oil',25000,12),('oil',50000,12),('oil',50000,18),('oil',50000,24)]
 with ThreadPoolExecutor(3) as pool:
  results=list(pool.map(case,specs))
 assert results[0][-1][5]>0 and results[3][-1][4]>results[1][-1][4]
 with open(out/'boiling.csv','w') as f:
  w=csv.writer(f)
  w.writerow('fluid,flux_W_m2,n,time_s,mean_void,max_void,liquid_max_C,gas_max_C,min_Pa,max_Pa,closure'.split(','))
  for rows in results:w.writerows(rows)
