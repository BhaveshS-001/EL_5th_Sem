"""Check exported fields independently and publish the comparison and transient."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image
out=Path(__file__).resolve().parent/'out'
def load(name):
 return np.loadtxt(out/(name+'.csv'),delimiter=',',skiprows=1)
def records(name):
 with open(out/(name+'.csv')) as f:return list(csv.DictReader(f))
frames=load('frames_oil_50000_24_half')
checks=load('boiling_refinement')
base=np.array([[float(r[k]) for k in ('time_s','mean_void','max_void')] for r in records('boiling') if r['n']=='24'])
assert frames.shape==(1728,8) and checks.shape==(16,11)
assert np.allclose(frames.max(axis=0),checks[:8,5])
assert np.allclose(frames.mean(axis=0),checks[:8,4])
for stem,row in [('24_half',7),('30',15)]:
 gas=load('boil_oil_50000_'+stem)[:,2]
 assert np.allclose([gas.mean(),gas.max()],checks[row,4:6])
assert np.max(checks[:,-1])<1e-6
mapped=records('mapped_cycling')
nodes=load('nodal_temperature').reshape(3,7,9,9,4)
assert len(mapped)==20 and np.all(np.isfinite(nodes))
delta=np.array([float(r['increment']) for r in mapped]).reshape(4,5)
total=np.array([float(r['corner_peeq']) for r in mapped]).reshape(4,5)
assert np.allclose(np.cumsum(delta,axis=1),total)
for i,T in enumerate(nodes[:,:,:,:,3]):
 assert np.allclose([T.min(),T.max()],[float(mapped[5*i][k]) for k in ('min_hot_C','max_hot_C')])
ratio=delta[2,-1]/delta[0,-1]
ink='#122e43'; teal='#00786b'; rust='#b74421'; blue='#2668a0'
plt.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42})
def new(title,sub):
 fig=plt.figure(figsize=(12,7))
 fig.text(.065,.92,'THERMOTWIN     /     THERMAL STUDIES     /     FOLLOW-UP',color=teal,weight='bold')
 fig.text(.065,.825,title,weight='bold',fontsize=22)
 fig.text(.065,.765,sub,fontsize=11)
 return fig
def end(fig,line,detail):
 fig.text(.065,.13,line,color=teal,fontsize=12,weight='bold')
 fig.text(.065,.077,detail)
 fig.canvas.draw()
 assert all(t.get_window_extent().x1<fig.bbox.width for t in fig.texts)
 pdf.savefig(fig);plt.close(fig)
with PdfPages(out/'refinement.pdf') as pdf:
 fig=new('Outlet-side cycling accumulates more plastic strain','Three virtual coupons use the 3 W duct solution. The fourth coupon receives the uniform peak temperature.')
 a=fig.add_axes([.10,.30,.355,.36])
 for i,(label,c) in enumerate(zip(['Inlet','Middle','Outlet'],[blue,teal,rust])):
  a.plot(nodes[i,6,0,:,0],nodes[i,6,0,:,3],'o-',color=c,label=label,markersize=4)
 a.set(xlabel='Axial position (mm)',ylabel='Silicon temperature (°C)',title='Mapped hot state at the centreline')
 a.legend(frameon=False)
 a=fig.add_axes([.57,.30,.365,.36])
 a.barh(range(4),delta[:,-1]*100,color=[blue,teal,rust,'#8497a7'],height=.55)
 a.set(yticks=range(4),yticklabels=['Inlet','Middle','Outlet','Uniform'],xlabel='Equivalent plastic strain increment (%)',title='Corner average during cycle five',xlim=(0,.08))
 a.invert_yaxis()
 for i,v in enumerate(delta[:,-1]*100):a.text(v+.001,i,f'{v:.4f}',va='center')
 end(fig,f'At the downstream corner, the outlet coupon increment is {(ratio-1)*100:.1f}% higher than the inlet coupon increment.','Same half-coupon mesh and 20 MPa joint yield in each case. These increments cannot predict time to failure without material data.')
 fig=new('Boiling remains sensitive to numerical settings','OpenFOAM   /   50 kW/m²   /   variable time steps   /   identical wall conditions   /   separate two-phase duct')
 for i,title in enumerate(['Channel average','Highest cell']):
  a=fig.add_axes([.10+i*.46,.30,.36,.36])
  for val,c,label in [(base,blue,'24 × 72'),(checks[8:,3:6],teal,'30 × 90'),(checks[:8,3:6],rust,'24 × 72, tighter time limits')]:
   a.plot(val[:,0],val[:,i+1]*100,'o-',label=label,c=c,ms=4)
  a.set(xlabel='Time (s)',ylabel='Vapour volume fraction (%)',title=title)
  a.legend(frameon=False,fontsize=9)
 end(fig,'The peak at 0.4 s rises from 50.26% to 52.83% with a finer grid and to 53.08% with tighter time limits.','The mean changes by more than 20% in both comparisons. The 0.4 s window covers only part of a nominal 2 s transit.')
images=[]
for k in range(8):
 fig=plt.figure(figsize=(9,5),dpi=115,facecolor=ink)
 fig.text(.065,.905,'THERMOTWIN    /    OPENFOAM     •     WALL BOILING',color='#6fe4cb',weight='bold')
 fig.text(.065,.80,'Vapour near the heated wall',color='white',fontsize=20,weight='bold')
 fig.text(.81,.80,f'{checks[k,3]:.2f} s',color='white',fontsize=19)
 a=fig.add_axes([.12,.22,.39,.48])
 im=a.imshow(frames[:,k].reshape(72,24)[:,-6:]*100,origin='lower',extent=[37.5,50,0,2],aspect='auto',cmap='magma',vmin=0,vmax=55)
 a.set_xlabel('Across duct (mm)',color='white');a.set_ylabel('Elevation (m)',color='white')
 a.tick_params(colors='white')
 bar=fig.colorbar(im,ax=a,pad=.02);bar.ax.tick_params(colors='white');bar.set_label('Gas (%)',color='white')
 for i,(v,label) in enumerate([(checks[k,5],'Peak cell'),(checks[k,4],'Full-duct mean')]):
  fig.text(.66,.61-.22*i,f'{100*v:.3f}%',weight='bold',color='white',fontsize=22)
  fig.text(.66,.55-.22*i,label,color='#96bfd5',fontsize=12)
 fig.text(.065,.04,'Eight solver snapshots   /   24 × 72 grid   /   rightmost quarter shown   /   mesh-sensitive simulation',color='#bdd5e0')
 fig.canvas.draw()
 images.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba()).copy()).convert('RGB'))
 plt.close(fig)
images[0].save(out/'wall_boiling.gif',save_all=True,append_images=images[1:],duration=[550]*7+[1700],loop=0)
assert Image.open(out/'wall_boiling.gif').n_frames==8
print('Passed all trace checks. Outlet/inlet ratio',ratio)
