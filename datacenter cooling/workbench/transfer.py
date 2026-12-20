"""One-way temperature mapping onto three sections of an 8 mm square test coupon."""
from cycling import run,out,ThreadPoolExecutor,csv,np
from scipy.interpolate import RegularGridInterpolator
n=8
raw=np.loadtxt(out/'cht_field.csv',delimiter=',',skiprows=1)
solid=raw[raw[:,1]<0]
axes=[np.unique(solid[:,i]) for i in range(3)]
values=solid[:,3].reshape(tuple(map(len,axes)))
interp=RegularGridInterpolator(axes,values)
assert np.allclose(interp(solid[:,:3]),solid[:,3])
assert np.allclose(values,values[:,:,::-1])
def field(start):
 # CalculiX z points from oil side toward silicon. FVM y points the opposite way.
 z,y,x=np.meshgrid([0.,1.,2.,2.05,2.1,2.35,2.6],np.linspace(0,4,n+1),np.linspace(start,start+8,n+1),indexing='ij')
 loc=np.stack((x,-z,4+y),axis=-1)
 bounded=np.clip(loc,[a.min() for a in axes],[a.max() for a in axes])
 temp=interp(bounded)
 assert temp.min()>=values.min()-1e-8 and temp.max()<=values.max()+1e-8
 return temp,np.c_[x.ravel(),y.ravel(),z.ravel(),temp.ravel()]
if __name__=='__main__':
 samples=[field(a) for a in [0,16,32]]
 np.savetxt(out/'nodal_temperature.csv',np.vstack([s[1] for s in samples]),delimiter=',',header='axial_mm,from_centre_mm,from_copper_face_mm,T_C',comments='')
 tests=[(name,s[0]) for name,s in zip(['inlet','middle','outlet'],samples)]
 tests.append(('uniform',np.full_like(samples[0][0],values.max())))
 with ThreadPoolExecutor(2) as pool:
  jobs=[pool.submit(run,(n,T.max(),20),T) for name,T in tests]
  results=[job.result() for job in jobs]
 assert all(len(rows)==5 for rows in results)
 with open(out/'mapped_cycling.csv','w') as f:
  w=csv.writer(f)
  w.writerow('section,min_hot_C,max_hot_C,cycle,hot_vm_MPa,cold_vm_MPa,corner_peeq,increment,max_increment'.split(','))
  for (name,T),rows in zip(tests,results):
   for r in rows:w.writerow([name,T.min(),T.max(),*r[3:]])
