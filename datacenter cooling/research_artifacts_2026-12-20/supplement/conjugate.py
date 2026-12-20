"""Steady 3D finite volumes. Fully developed laminar duct and heated package."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from pathlib import Path
import csv
out=Path(__file__).resolve().parent/'out'
def solve(n,speed,power,save=False):
 # x axial, y through thickness, z transverse. SI throughout.
 nx,nz=8*n,2*n
 dx,dz=.04/nx,.008/nz
 m=n//2
 solids=np.repeat([.0005,.0001,.002],m)/m
 fluid=.004*np.diff(np.linspace(0,1,2*n+1)**2)
 dy=np.r_[solids,fluid]
 ny=len(dy)
 k=np.r_[np.repeat([130.,50.,390.],m),np.full(2*n,.138)]
 y=np.cumsum(dy)-dy/2-.0026
 def matrix(shape,edges,diag):
  I,J,V=[],[],[]
  for i,j,g in edges:
   g=np.broadcast_to(g,i.shape)
   for a,b,v in ((i,i,g),(j,j,g),(i,j,-g),(j,i,-g)):
    I.append(a.ravel());J.append(b.ravel());V.append(v.ravel())
  a=np.arange(np.prod(shape))
  I.append(a);J.append(a);V.append(diag.ravel())
  return coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(len(a),len(a))).tocsr()
 # Momentum equation -mu Laplacian u = pressure gradient, no slip on all walls.
 p=np.arange(len(fluid)*nz).reshape(-1,nz)
 wall=np.zeros_like(p,dtype=float)
 wall[[0,-1]]+=2*dz/ fluid[[0,-1],None]
 wall[:,[0,-1]]+=2*fluid[:,None]/dz
 A=matrix(p.shape,[(p[:-1],p[1:],2*dz/(fluid[:-1]+fluid[1:])[:,None]),(p[:,:-1],p[:,1:],fluid[:,None]/dz)],wall)
 area=fluid[:,None]*dz*np.ones_like(p)
 unit=spsolve(.0085*A,area.ravel()).reshape(p.shape)
 gradient=speed*area.sum()/(area*unit).sum()
 u=unit*gradient
 assert abs((u*area).sum()/area.sum()-speed)<1e-12
 # Harmonic face conductance ensures exactly opposite interface heat rates.
 ids=np.arange(nx*ny*nz).reshape(nx,ny,nz)
 face=dx*dz*2/((dy/k)[:-1]+(dy/k)[1:])
 edges=[(ids[:-1],ids[1:],(k*dy*dz/dx)[None,:,None]),
        (ids[:,:-1],ids[:,1:],face[None,:,None]),
        (ids[:,:,:-1],ids[:,:,1:],(k*dy*dx/dz)[None,:,None])]
 mc=810*2150*u*area
 diag=np.zeros(ids.shape)
 diag[:,3*m:]=mc
 M=matrix(ids.shape,edges,diag)
 # Upwind advection with 30 C inlet reference and zero outlet diffusion.
 i=ids[1:,3*m:].ravel()
 M+=coo_matrix((-np.tile(mc.ravel(),nx-1),(i,ids[:-1,3*m:].ravel())),shape=M.shape).tocsr()
 b=np.zeros_like(diag)
 b[:,:m]=power/(nx*m*nz)
 T=spsolve(M,b.ravel()).reshape(ids.shape)
 assert np.isfinite(T).all() and T.min()>-1e-7
 heat=(mc*T[-1,3*m:]).sum()
 flux=np.array([face[j]*(T[:,j]-T[:,j+1]).sum() for j in (m-1,2*m-1,3*m-1)])
 err=np.max(abs(np.r_[heat,flux]-power))
 assert err<1e-6
 if save:
  x,Y,z=np.meshgrid((np.arange(nx)+.5)*dx,y,(np.arange(nz)+.5)*dz,indexing='ij')
  np.savetxt(out/'cht_field.csv',np.c_[1000*x.ravel(),1000*Y.ravel(),1000*z.ravel(),T.ravel()+30,diag.ravel()/(810*2150*dz*np.broadcast_to(dy[None,:,None],ids.shape).ravel())],delimiter=',',header='x_mm,y_mm,z_mm,T_C,velocity_m_s',comments='')
 result=[n,ids.size,speed,power,gradient*.04,30+T[:,:m].max(),30+T[:,m:2*m].max(),30+T[:,2*m:3*m].max(),30+heat/mc.sum(),heat,*flux,err]
 print(np.round(result,7),flush=True)
 return result
if __name__=='__main__':
 cases=[(2,.03,3),(4,.03,3),(6,.03,3),(6,.02,3),(6,.04,3),(6,.03,0),(6,.03,1.5)]
 rows=[solve(*c,save=i==2) for i,c in enumerate(cases)]
 assert rows[3][5]>rows[2][5]>rows[4][5] and rows[5][5]==30
 assert abs(rows[6][5]*2-30-rows[2][5])<1e-6
 with open(out/'cht.csv','w') as f:
  w=csv.writer(f)
  w.writerow('n,cells,speed_m_s,input_W,dp_Pa,Si_C,solder_C,Cu_C,outlet_C,outlet_W,Si_solder_W,solder_Cu_W,Cu_oil_W,error_W'.split(','))
  w.writerows(rows)
