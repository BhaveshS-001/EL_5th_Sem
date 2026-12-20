"""Cross-check all 22 solver runs and create the study supplement."""
from pathlib import Path
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
os.chdir(Path(__file__).resolve().parent/'out')
def table(name):
 return np.loadtxt(name+'.csv',delimiter=',',skiprows=1)
c=table('cht')
b=np.genfromtxt('boiling.csv',names=True,delimiter=',',dtype=None,encoding='utf8')
f=table('cycling')
assert c.shape==(7,14) and len(b)==48 and len(f)==45
assert np.max(abs(c[:,9:13]-c[:,3,None]))<1e-6
assert np.allclose(c[:,8],30+c[:,3]/(810*2150*.008*.004*c[:,2]))
assert max(b['closure'])<1e-6 and not b['max_void'][b['flux_W_m2']==0].any()
assert np.allclose(f[:,7].reshape(-1,5).cumsum(axis=1),f[:,6].reshape(-1,5))
for r in b[b['time_s']==.4]:
 a=table(f"boil_{r['fluid']}_{r['flux_W_m2']}_{r['n']}")
 assert np.allclose([a[:,2].mean(),a[:,2].max()],[r['mean_void'],r['max_void']])
def series(n,hot):
 return f[(f[:,0]==n)&(f[:,2]==20)&(f[:,1]>30)&((f[:,1]>90)==hot)]
def joint(hot):
 return np.loadtxt('joint_'+('95' if hot else '67')+'C.csv',delimiter=',')
for hot in (False,True):
 assert np.isclose(joint(hot)[-3:,-3:].mean(),series(12,hot)[-1,7])
sens=[]
for n in [4,8,12]:
 ref=series(n,False)[-1,7]; accelerated=series(n,True)[-1,7]
 for exponent in [1,1.5,2]:
  sens.append([n,exponent,ref,accelerated,(accelerated/ref)**exponent])
np.savetxt('strain_sensitivity.csv',sens,delimiter=',',comments='',header='mesh,assumed_exponent,baseline_increment,accelerated_increment,relative_index')
ink='#102f41';blue='#236b89';teal='#00796e';rust='#b94722'
plt.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42})
pdf=PdfPages('thermal_studies.pdf',metadata={'Title':'ThermoTwin | Thermal and fatigue studies'})
def page(i,title,sub,metrics):
 global fig
 fig=plt.figure(figsize=(12,8))
 fig.text(.065,.92,'THERMOTWIN     /     ENGINEERING STUDIES                                    SIMULATION     •     0'+str(i)+' / 03',color=teal,weight='bold')
 fig.text(.065,.84,title,fontsize=23,weight='bold')
 fig.text(.065,.792,sub,fontsize=12)
 for j,(value,label) in enumerate(metrics):
  fig.text(.065+.225*j,.70,value,color=teal,fontsize=20,weight='bold')
  fig.text(.065+.225*j,.66,label)
def finish(head,details):
 fig.text(.065,.138,head,color=teal,weight='bold',fontsize=12)
 fig.text(.065,.09,details)
 fig.canvas.draw()
 for t in fig.texts:assert t.get_window_extent().x1<fig.bbox.width,t.get_text()
 pdf.savefig(fig);plt.close(fig)
page(1,'Faster flow lowers the silicon temperature','3 W distributed in silicon   /   40 × 8 mm package   /   4 mm oil duct   /   30 °C inlet',[(f'{c[2,5]:.2f} °C','Silicon at 0.03 m/s'),(f'{c[2,8]:.2f} °C','Mixed outlet'),(f'{c[2,4]:.2f} Pa','Pressure drop'),(f'{max(c[:,13]):.1e} W','Worst balance error')])
a=fig.add_axes([.10,.28,.37,.28])
field=table('cht_field')
T=field[:,3].reshape(48,21,12)[:,:,6].T
edges=np.r_[np.linspace(-2.6,-2.1,4),np.linspace(-2.1,-2,4)[1:],np.linspace(-2,0,4)[1:],4*np.linspace(0,1,13)[1:]**2]
im=a.pcolormesh(np.linspace(0,40,49),edges,T,cmap='inferno')
for h in [-2.1,-2,0]:a.axhline(h,color='white',lw=.5)
a.set(xlabel='Flow direction (mm)',ylabel='Height (mm)',title='Near centreline  /  temperature (°C)')
fig.colorbar(im,ax=a,pad=.025)
a=fig.add_axes([.58,.28,.34,.28])
q=c[[3,2,4]]
a.plot(q[:,2],q[:,5],'o-',color=teal,lw=2)
for row in q:a.annotate(f'{row[5]:.2f}°',(row[2],row[5]),xytext=(0,9),textcoords='offset points',ha='center')
a.set(xlabel='Mean oil speed (m/s)',ylabel='Peak silicon (°C)',xticks=q[:,2],ylim=(60,76),title='Same heat input at three speeds')
a.grid(axis='y',alpha=.3)
finish('The two finest meshes differ by 0.51 °C at the silicon peak.','Steady laminar flow and ideal interfaces. The coloured layers run from silicon through solder and copper to oil.')
page(2,'The boiling peak depends on the mesh','OpenFOAM Euler–Euler wall boiling   /   separate 2 m vertical channel   /   50 kW/m²   /   0.4 s snapshot',[(f'{r:.2f}%','Peak void, '+label) for r,label in zip(b['max_void'][[31,39,47]]*100,['12 × 36','18 × 54','24 × 72'])]+[(f"{b[-1]['mean_void']*100:.3f}%",'Fine-grid average')])
a=fig.add_axes([.108,.28,.33,.28])
for n,color in zip([12,18,24],[blue,teal,rust]):
 d=b[(b['n']==n)&(b['flux_W_m2']==50000)]
 a.plot(d['time_s'],d['max_void']*100,'o-',label=f'{n} × {3*n}',color=color)
a.set(xlabel='Time (s)',ylabel='Peak gas volume fraction (%)',title='Transient mesh comparison')
a.legend(frameon=False);a.grid(axis='y',alpha=.3)
a=fig.add_axes([.565,.28,.36,.28])
im=a.imshow(table('boil_oil_50000_24')[:,2].reshape(72,24)[:,-6:]*100,origin='lower',extent=[37.5,50,0,2],aspect='auto',cmap='magma')
fig.colorbar(im,ax=a)
a.set(xlabel='Across channel (mm)',ylabel='Elevation (m)',title='Gas fraction near heated wall (%)')
finish('The unheated control produced no vapour. The heated cases have not converged.','The outlet corner contains the largest peak. Verify the boundary conditions and boiling correlations before using local values.')
ratio=sens[-3][-1]
page(3,'Thermal cycling concentrates strain at the corner','CalculiX   /   bonded 8 × 8 mm coupon   /   30 °C cold state   /   20 MPa assumed joint yield stress',[(f'{series(12,False)[-1,7]*100:.4f}%','Cycle 5 at 66.88 °C'),(f'{series(12,True)[-1,7]*100:.4f}%','Cycle 5 at 95 °C'),(f'{ratio:.1f}×','Strain increment ratio'),('45','Simulated cycles')])
a=fig.add_axes([.10,.28,.34,.28])
for hot,color in [(False,teal),(True,rust)]:
 q=series(12,hot); a.plot(q[:,3],100*q[:,7],'o-',color=color,label=f'{q[0,1]:.2f} °C')
a.legend(frameon=False)
a.set(xticks=range(1,6),xlabel='Cycle',ylabel='Plastic strain increment (%)',title='Outer 1 × 1 mm joint average')
a=fig.add_axes([.55,.28,.36,.28])
im=a.imshow(joint(True)*100,origin='lower',extent=[0,4,0,4],cmap='inferno')
fig.colorbar(im,ax=a,pad=.025)
a.set(xlabel='From centre (mm)',ylabel='From centre (mm)',title='Cycle 5 at 95 °C (%)')
finish('The corner strain is a fatigue indicator. It does not establish the number of cycles to failure.','Uniform thermal loading omits creep, dwell and cracking. The baseline strain increment changes about 20% on final refinement.')
pdf.close()
print('Checked 22 runs and 45 package cycles. Strain ratio',ratio)
