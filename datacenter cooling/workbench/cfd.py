"""3D oil test section, icoFoam followed by frozen-flow scalar transport."""
import subprocess as sp
import tempfile,os,re
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parent/'out'
os.environ['FOAM_ETC']='/usr/share/openfoam/etc'
os.environ['WM_PROJECT_DIR']='/usr/share/openfoam'
def write(name,body,kind='dictionary'):
 p=Path(name)
 p.parent.mkdir(exist_ok=True)
 p.write_text('FoamFile\n{\n version 2.0;\n format ascii;\n class '+kind+';\n object '+p.name+';\n}\n'+body+'\n')
def run(cmd):
 r=sp.run([cmd],stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
 if r.returncode:
  raise RuntimeError(r.stdout[-1100:])
 return r.stdout
def field(path):
 s=Path(path).read_text().split('internalField')[1].split(';')[0]
 return np.fromstring(s[s.index('('):].replace('(',' ').replace(')',' '),sep=' ')
def case(n,u,tank=False):
 os.chdir(tempfile.mkdtemp()); os.environ["PWD"]=os.getcwd()
 write('system/blockMeshDict',"""scale 0.001;
 vertices ((0 0 0)(40 0 0)(40 4 0)(0 4 0)(0 0 8)(40 0 8)(40 4 8)(0 4 8));
 blocks (hex (0 1 2 3 4 5 6 7) (%d %d %d) simpleGrading (1 1 1));
 boundary (
 inlet {type patch; faces ((0 4 7 3));}
 outlet {type patch; faces ((1 2 6 5));}
 heater {type wall; faces ((0 1 5 4));}
 sides {type wall; faces ((3 7 6 2)(0 3 2 1)(4 5 6 7));}
 );"""%(4*n,n,2*n))
 if tank:
  # Empty rectangular tank envelope, all flow enters and exits opposing end faces.
  mesh=Path('system/blockMeshDict')
  vertices,blocks=mesh.read_text().split('blocks',1)
  mesh.write_text(vertices.replace('(40 ', '(1400 ').replace(' 4 ', ' 850 ').replace(' 8)', ' 700)')+'blocks'+blocks)
 write('system/fvSchemes',"""ddtSchemes {default Euler;}
 gradSchemes {default Gauss linear;}
 divSchemes {default none; div(phi,U) Gauss linear; div(phi,T) bounded Gauss upwind;}
 laplacianSchemes {default Gauss linear corrected;}
 interpolationSchemes {default linear;}
 snGradSchemes {default corrected;}
 fluxRequired {default no; p;}""")
 write('system/fvSolution',"""solvers {
 p {solver PCG; preconditioner DIC; tolerance 1e-08; relTol 0.01;}
 pFinal { $p; relTol 0; }
 "(U|T)" {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-09; relTol 0;}
 }
 PISO {nCorrectors 2; nNonOrthogonalCorrectors 0;}
 SIMPLE {nNonOrthogonalCorrectors 0;}""")
 write('constant/transportProperties','nu [0 2 -1 0 0 0 0] 1.049382716e-5;\nDT [0 2 -1 0 0 0 0] 7.924203e-8;')
 for name,dim,initial,bc in [
  ('U','0 1 -1 0 0 0 0',f'({u} 0 0)',[f'({u} 0 0)',None,'(0 0 0)','(0 0 0)']),
  ('p','0 2 -2 0 0 0 0','0',[None,'0',None,None]),
  ('T','0 0 0 1 0 0 0','303.15',['303.15',None,'343.15',None])]:
  body=f'dimensions [{dim}];\ninternalField uniform {initial};\nboundaryField\n{{\n'
  for patch,value in zip(['inlet','outlet','heater','sides'],bc):
   body+=patch+' {type '+('zeroGradient;' if value is None else 'fixedValue; value uniform '+value+';')+'}\n'
  write('0/'+name,body+'}','volVectorField' if name=='U' else 'volScalarField')
 final=Path('1800' if tank else '2')
 for solver in ['icoFoam','scalarTransportFoam']:
  write('system/controlDict',f"""application {solver};
 startFrom startTime; startTime 0; stopAt endTime; endTime 2;
 deltaT 0.005; writeControl timeStep; writeInterval 400;
 writeFormat ascii; writePrecision 10; runTimeModifiable false;""")
  if tank:
   ctrl=Path('system/controlDict')
   ctrl.write_text(ctrl.read_text().replace('endTime 2;', 'endTime 1800;').replace('deltaT 0.005;', 'deltaT 1;').replace('writeInterval 400;', 'writeInterval 1800;'))
  if solver=='icoFoam':
   run('blockMesh')
   assert 'Mesh OK' in run('checkMesh')
  else:
   if (final/'phi').exists(): Path('0/phi').write_bytes((final/'phi').read_bytes())
   Path('0/U').write_bytes((final/'U').read_bytes())
  log=run(solver)
  if solver=='icoFoam':
   co=max(map(float,re.findall('Courant Number mean: .*? max: ([0-9.e+-]+)',log)))
   assert co<1,co
 shape=(2*n,n,4*n)
 v=field(final/'U').reshape(*shape,3)[:,:,:,0]
 t=field(final/'T').reshape(shape)-273.15
 p=field(final/'p').reshape(shape)*810
 temp=np.average(t[:,:,-1],weights=v[:,:,-1])
 dp=p[:,:,0].mean()-p[:,:,-1].mean()
 print(dp,t.min(),t.max(),temp,v[:,:,-1].mean(),flush=True); assert dp>0 and t.min()>29.999 and t.max()<70 and temp>30 and abs(v[:,:,-1].mean()/u-1)<.01
 if tank:
  z,y,x=np.indices(shape)
  np.savetxt(out/f'tank_{n}.csv',np.column_stack([a.flatten() for a in [(x+.5)*1400/(4*n),(y+.5)*850/n,(z+.5)*700/(2*n),v,t,p]]),delimiter=',',header='x_mm,y_mm,z_mm,Ux_m_s,T_C,p_Pa',comments='')
 elif n==8:
  z,y,x=np.indices(shape)
  np.savetxt(out/('fluid.csv' if u==.03 else f'fluid_{int(u*100)}.csv'),np.column_stack([a.flatten() for a in [(x+.5)*10/n,(y+.5)*4/n,(z+.5)*4/n,v,t,p]]),delimiter=',',header='x_mm,y_mm,z_mm,Ux_m_s,T_C,p_Pa',comments='')
 return n,u,co,dp,temp,t.max()
if __import__('sys').argv[1:]==['--tank']:
 speed=1.65/(810*.85*.70)
 tank_cases=[case(n,speed,True) for n in [4,8]]
 np.savetxt(out/'tank.csv',tank_cases,delimiter=',',header='height_cells,inlet_m_s,max_Courant,dp_Pa,out_C,peak_C',comments='')
 print(tank_cases)
 raise SystemExit
data=[]
for n,u in [(4,.03),(6,.03),(8,.03),(8,.02),(8,.04)]:
 data.append(case(n,u))
 print(data[-1],flush=True)
np.savetxt(out/'cfd.csv',data,delimiter=',',header='gap_cells,inlet_m_s,max_Courant,dp_Pa,out_C,peak_C',comments='')
from sklearn.ensemble import ExtraTreesRegressor
def dataset(i):
 a=np.loadtxt(out/('fluid.csv' if i==3 else f'fluid_{i}.csv'),delimiter=',',skiprows=1)
 return np.column_stack([a[:,:3],np.full(len(a),i/100)]),a[:,4]
train=[dataset(i) for i in [2,4]]
X,y=dataset(3)
reg=ExtraTreesRegressor(n_estimators=64,random_state=42).fit(np.vstack([r[0] for r in train]),np.concatenate([r[1] for r in train]))
pred=reg.predict(X)
assert np.isfinite(pred).all()
np.savetxt(out/'surrogate.csv',np.column_stack([X,y,pred]),delimiter=',',header='x_mm,y_mm,z_mm,u_m_s,actual_C,predicted_C',comments='')
print('Spatial interpolation RMSE', np.mean((y-pred)**2)**.5)
