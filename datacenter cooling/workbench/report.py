"""Build a self-contained results review from the raw solver exports."""
import csv,os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
os.chdir(Path(__file__).resolve().parent/'out')
def data(file):
 return np.loadtxt(file+'.csv',delimiter=',',skiprows=1,ndmin=2)
s=list(csv.DictReader(open('scenarios.csv')))
assert len(s)==60 and len(set((r['fluid'],r['fault'],r['control']) for r in s))==60
def row(f,c='PID',l='EC100'):
 return next(r for r in s if r['fault']==f and r['control']==c and r['fluid']==l)
ink='#122C41'; muted='#426178'; green='#027B72'; orange='#B34C23'; pale='#E8F3F3'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'text.color':ink,'pdf.fonttype':42})
pdf=PdfPages('ThermoTwin.pdf',metadata={'Title':'ThermoTwin | Engineering review'})
def txt(x,y,t,size=11,color=ink,bold=False,**kw):
 fig.text(x,y,t,fontsize=size,color=color,weight='bold' if bold else 'normal',va='top',**kw)
def page(num,section,title,subtitle):
 global fig
 fig=plt.figure(figsize=(12,8))
 txt(.065,.946,'THERMOTWIN     /     '+section.upper(),11,green,True)
 txt(.935,.946,f'{num:02}    /    07',10,muted,ha='right')
 txt(.065,.886,title,24,ink,True)
 txt(.065,.819,subtitle,12,muted)
 txt(.065,.05,'ENGINEERING STUDY     /     SIMULATION ONLY',9,green,True)
 txt(.935,.05,'Reference models    •    No hardware measurements',9,muted,ha='right')
def end():
 fig.canvas.draw()
 for item in fig.texts:
  box=item.get_window_extent()
  assert box.x0>=0 and box.x1<=fig.bbox.width+1,item.get_text()
 pdf.savefig(fig)
 plt.close(fig)
def note(a,b):
 fig.add_artist(Rectangle((.065,.092),.87,.106,transform=fig.transFigure,color=pale,zorder=-1))
 txt(.08,.176,a,11,green,True)
 txt(.08,.137,b,10)
def axis(x,y,w,h):
 ax=fig.add_axes([x,y,w,h]);ax.grid(axis='y',color='#dae5eb');ax.set_axisbelow(True)
 return ax
def kpis(items):
 for i,(v,k) in enumerate(items):
  x=.065+i*.222
  txt(x,.74,v,21,green,True);txt(x,.685,k,10,muted)
base=row('healthy')
pump=row('pump')
page(1,'Rack response','A pump stop leaves little time to respond','EC100  /  PID control  /  40 kW base demand with a 65 kW burst from minute 5 to minute 25')
kpis([(f"{float(base['maxJ']):.2f} °C",'Healthy peak junction'),(f"{float(base['served_pct']):.1f}%",'Healthy demand served'),(f"{float(pump['trip'])-600:.1f} s",'Fault to shutdown'),(f"{float(pump['served_pct']):.1f}%",'Pump fault demand served')])
ax=axis(.112,.305,.80,.30)
for f,c,label in [('healthy',green,'Healthy'),('pump',orange,'Pump stopped')]:
 a=data(f);ax.plot(a[:,0]/60,a[:,1],color=c,lw=2,label=label)
ax.axhline(82,color=ink,ls=':',label='82 °C trip')
ax.axvspan(10,20,color=orange,alpha=.07)
ax.set(xlim=(0,30),xlabel='Elapsed time (minutes)',ylabel='Junction temperature (°C)')
ax.legend(loc='lower center',ncol=3,frameon=False)
note('The shaded interval marks pump loss. Shutdown stays latched after circulation returns.','Refining the step from 0.5 to 0.125 s moves shutdown from 2.00 to 1.875 s after the fault. This is a model estimate.')
end()
page(2,'Stress matrix','Cooling energy alone can hide a shutdown','Cells show the share of requested load served before leakage adjustments. A dot marks a latched trip.')
faults=list(dict.fromkeys(r['fault'] for r in s))
groups=[(l,c) for l in ('EC100','MineralOil') for c in ('fixed','PID','preview')]
m=[[row(f,c,l) for l,c in groups] for f in faults]
ax=fig.add_axes([.244,.25,.675,.45])
ax.imshow([[float(r['served_pct']) for r in rr] for rr in m],cmap='Blues',vmin=0,vmax=110,aspect='auto')
ax.set_yticks(range(10),['Healthy','Pump stop','Partial flow','Blockage','Exchanger loss','Sensor drift','Frozen sensor','Hot ambient','Power outage','Combined'])
ax.set_xticks(range(6),['Fixed','PID','Preview']*2);ax.xaxis.tick_top()
for i,rr in enumerate(m):
 for j,r in enumerate(rr):
  v=float(r['served_pct'])
  ax.text(j,i,f'{v:.1f}%'+('  •' if float(r['trip'])>=0 else ''),ha='center',va='center',color='white' if v>58 else ink)
ax.axvline(2.5,color='white',lw=3)
txt(.412,.763,'EC100',11,green,True,ha='center');txt(.748,.763,'MINERAL OIL',11,green,True,ha='center')
note('Healthy EC100 runs show the trade-off between cooling consumption and throttling.','Fixed flow serves 87.5% at 1.58 kWh of cooling. PID serves 92.9% at 3.40 kWh. Preview assumes the workload is known.')
end()
page(3,'Digital design','A routed MAC provides a spatial power pattern','Nangate45 reference cells  /  100 MHz clock  /  20% input activity  /  static 1.1 V power grid')
bins=data('bins')
vr=np.loadtxt('voltage.rpt',skiprows=1,delimiter=',',usecols=(3,4,5))
assert len(vr)==len(open('positions.csv').readlines())-1
kpis([(str(len(vr)),'Placed instances'),(f'{bins[:,1].sum()*1e6:.1f} µW','Estimated cell power'),(f'{(1.1-vr[:,2].min())*1e3:.3f} mV','Worst instance drop'),('1,024','RTL test cycles')])
ax=fig.add_axes([.10,.26,.31,.32])
a=bins[:,2].reshape(4,4)*100
ax.imshow(a,origin='lower',cmap='YlGnBu')
for y,x in np.ndindex(a.shape):
 ax.text(x,y,f'{a[y,x]:.1f}%',ha='center',va='center',color='white' if a[y,x]>a.max()*.58 else ink)
ax.set(xticks=[],yticks=[],title='Share of power by core region')
ax=axis(.525,.307,.38,.26);mp=data('mapping')
ax.plot(mp[:,0]*100,mp[:,3],'o-',color=green,lw=2)
ax.set(xlabel='Contribution of chip pattern (%)',ylabel='Demand served (%)',ylim=(-5,105))
note('Copying the chip pattern directly onto the rack concentrates heat and trips the model after 12 seconds.','This test blends uniform and chip-derived weights at fixed rack demand. It cannot establish the heat distribution of a real rack.')
end()
page(4,'OpenFOAM','The outlet stabilizes before the hottest cell','40 × 4 × 8 mm channel  /  30 °C inlet  /  70 °C heated wall  /  two seconds of scalar transport')
cf=data('cfd');fluid=data('fluid');ml=data('surrogate')
err=ml[:,4]-ml[:,5]
kpis([(f'{cf[2,3]:.2f} Pa','Pressure loss at 0.03 m/s'),(f'{cf[2,4]:.2f} °C','Flow-weighted outlet'),(f'{cf[2,5]:.2f} °C','Peak fluid cell'),(f'{np.mean(err**2)**.5:.3f} °C','Held-out spatial RMSE')])
ax=fig.add_axes([.09,.32,.392,.246])
im=ax.imshow(fluid[:,4].reshape(16,8,32)[8],origin='lower',extent=[0,40,0,4],aspect='auto',cmap='inferno')
ax.set(xlabel='Length (mm)',ylabel='Gap (mm)',title='Temperature near mid-width (°C)')
fig.colorbar(im,ax=ax,pad=.02)
ax=axis(.58,.32,.32,.246)
for col,c,label in [(4,green,'Outlet'),(5,orange,'Peak cell')]:
 ax.plot(cf[:3,0],cf[:3,col],'-o',color=c,label=label)
ax.set(xlabel='Cells across the gap',ylabel='Temperature (°C)',xticks=[4,6,8]);ax.legend(frameon=False)
note('The final refinement changes outlet temperature by 0.022 °C and peak cell temperature by 5.93 °C.','The tree model interpolates between 0.02 and 0.04 m/s on the same grid. No extrapolation or tank-scale accuracy was tested.')
end()
page(5,'Component checks','Electrical, mechanical and phase-change limits','Independent test cases illustrate distinct physical assumptions. These outputs do not form a single coupled device model.')
rail=data('rail');stress=data('silicon');phase=data('phase')
kpis([(f'{rail[:,1].min():.4f} V','ngspice minimum'),(f'{stress[0,2]:.3f} MPa','Silicon in-plane stress'),('61 °C','Assumed saturation'),('3','Rejection capacities')])
ax=axis(.118,.31,.34,.26)
ax.plot(rail[:,0]*1e6,rail[:,1],color=green)
ax.set(xlabel='Time (µs)',ylabel='Die voltage (V)',title='Separate 1 V rail with 2–8 A pulses')
ax=axis(.565,.31,.34,.26)
for k,c in zip([25,45,65],[orange,green,ink]):
 q=phase[phase[:,0]==k];ax.plot(q[:,1]/60,q[:,3],color=c,label=f'{k} kW')
ax.set(xlabel='Time (minutes)',ylabel='Vapour equivalent (kg)',title='Unrejected latent energy / latent heat')
ax.legend(frameon=False)
note('CalculiX reproduces the restrained cube solution at 75 °C. Actual package stress depends on joints and supports.','The latent-energy calculation assumes fixed pressure and unlimited vapour space. It cannot predict tank pressure or dry-out.')
end()
page(6,'Evidence and limits','What the checks establish','Results are reproducible numerical experiments. No measured immersion-rack telemetry was available for calibration.')
checks=[
('Thermal replay','1,800 samples with supplied power, conductance and flow',
'   /   '.join(f'{k}  {data(k+"_validation")[0,-1]:.2g} °C' for k in ('R','Scilab','Octave'))+' maximum absolute differences.'),
('Conservation','60 scenarios across ten fault states, three control modes and two coolants',
f"Maximum step imbalance {max(float(r['residual']) for r in s):.2g} J. Served demand is a load proxy, not measured computation."),
('Circuit','Yosys synthesis, OpenROAD placement and routing, PDNSim and KLayout readback',
'Assumed activity and ideal clock. A readable GDS does not establish timing, manufacturing DRC or LVS sign-off.'),
('Fluid model','OpenFOAM laminar velocity followed by passive heat transport',
'Fixed properties, prescribed wall temperature and a frozen velocity field. No conjugate tank model or boiling CFD.'),
('Evidence gap','Experimental calibration needs synchronized electrical, thermal and flow records',
'Record time, load, ambient, inlet, outlet, bath, junction, flow and pump power. Reserve independent runs for validation.')]
for i,(k,v,detail) in enumerate(checks):
 y=.728-.122*i
 txt(.065,y,k,11,green,True);txt(.249,y,v,10,ink,True);txt(.249,y-.034,detail,9,muted)
note('The full CSV tables accompany this report on the results branch.','The MATLAB-compatible file ran under GNU Octave. Native MATLAB and hardware validation remain outstanding.')
end()
tank=data('tank')
page(7,'Tank envelope','The empty tank needs further mesh refinement','1.40 × 0.70 × 0.85 m  /  1.65 kg/s  /  uniform end-face inlet  /  70 °C lower wall  /  1,800 s')
kpis([(f'{tank[0,4]-30:.3f} °C','Coarse outlet rise'),(f'{tank[1,4]-30:.3f} °C','Fine outlet rise'),(f'{tank[1,5]:.2f} °C','Fine peak cell'),(f'{tank[1,2]:.3f}','Peak Courant number')])
for x,n in [(.11,4),(.56,8)]:
 ax=fig.add_axes([x,.32,.34,.25])
 im=ax.imshow(data(f'tank_{n}')[:,4].reshape(2*n,n,4*n)[n]-30,origin='lower',extent=[0,1400,0,850],aspect='auto',vmin=0,vmax=.75,cmap='magma')
 ax.set(xlabel='Length (mm)',ylabel='Height (mm)',title=f'{8*n**3:,} cells  /  rise above inlet (°C)')
 fig.colorbar(im,ax=ax)
note('The magnitude of the rise changes substantially across meshes. Do not size a cooler from these values.','This empty volume excludes blades, ports, recirculation hardware and buoyancy. The separate CAD concept includes blades.')
end()
pdf.close()
