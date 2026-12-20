"""Create the reference design booklet after report.py and the browser test."""
import report as r
from report import page,kpis,end,note,axis,txt,data,plt,np,green,orange,ink,muted,PdfPages
import re,trimesh
from pathlib import Path
from matplotlib.patches import Rectangle
r.pdf=PdfPages('engineering.pdf',metadata={'Title':'ThermoTwin | Design drawings and verification'})
def title(n,section,t,s):
 page(n,section,t,s)
 r.fig.texts[1].set_text(f'{n:02}    /    05')
def image(name,bounds):
 a=r.fig.add_axes(bounds);a.imshow(plt.imread(name));a.axis('off')
def notes(items,x=.55):
 for i,(h,body) in enumerate(items):
  y=.73-i*.161
  txt(x,y,h,13,green,True)
  txt(x,y-.04,body,10,muted,linespacing=1.5)
mesh=trimesh.load('facility.stl')
print('CAD bounds',mesh.bounds,'watertight',mesh.is_watertight)
assert np.allclose(mesh.bounds,[[0,0,-160],[12000,8000,2200]],atol=.05)
title(1,'Facility plan','Leave room to isolate a failed tank','Concept layout in metres   /   12 × 8 m slab   /   six 1.40 × 0.70 m tanks   /   72 blade positions')
ax=r.fig.add_axes([.078,.245,.49,.48])
ax.set(xlim=(0,12),ylim=(0,8),aspect='equal',xlabel='Length (m)',ylabel='Width (m)')
def box(x,y,w,h,c,label=''):
 ax.add_patch(Rectangle((x,y),w,h,color=c))
 if label:ax.text(x+w/2,y+h/2,label,color='white',ha='center',va='center',fontsize=9)
box(0,0,12,8,'#e4edf0')
for j,y in enumerate([1.6,5.7]):
 box(1,y-.26,6.9,1.22,'#aec2cb')
 for i in range(3):box(1.25+i*2.35,y,1.4,.7,green,f'T{1+i+3*j}')
for i in range(3):box(8.4+i*1.04,7.2,.84,.65,ink,'IT')
box(9.8,3.15,1.45,1.7,ink,'CDU')
for i in range(2):box(8.94,3.25+.83*i,.86,.61,orange,'AB'[i])
ax.text(4.4,4,'SERVICE AISLE',ha='center',weight='bold',color=muted)
for y in [2.97,4.94]:ax.plot([.4,8.44],[y,y],color='#d59e3b')
for y in [.98,7.02]:ax.plot([1.7,10.26,10.26],[y,y,4],color=green,lw=2)
notes([('01   Access','Keep the centre aisle clear for lifting.\nCheck door and hoist clearances before\nplacing equipment.'),('02   Containment','Size each tray for the credible spill.\nAdd leak sensors, shutoff valves and\nindependent tank isolation.'),('03   Redundancy','Test pump B on a separate supply.\nCheck common headers and the single\ncooling distribution unit for shared faults.')],.603)
note('The drawing reserves space for equipment. It does not establish code compliance.','Pipe paths are envelopes. Verify floor loads, fire protection, working space, egress and hydraulic sizing with site engineers.')
end()
title(2,'Response study','Standby delay changes the outcome','Pump A stops at 600 s. Pump B restores the commanded flow in one step after the specified delay.')
ss=data('standby')
ax=axis(.116,.315,.37,.36)
for dt,c in [(.5,green),(.125,orange)]:
 a=ss[(ss[:,1]==dt)&(ss[:,0]<=3)]
 ax.plot(a[:,0],a[:,2],'o-',c=c,label=f'{dt} s step')
ax.axhline(82,c=ink,ls=':',lw=1.5)
ax.set(xlabel='Restoration delay (s)',ylabel='Peak junction (°C)')
ax.legend(frameon=False,loc='lower right')
notes([('Before failure','The 65 kW burst starts at 300 s.\nIndependent junction and bath limits can\nlatch the IT load off.'),('After a 1 s delay','Both step sizes avoid the trip. The finer\nrun peaks at 78.85 °C. Actual pump ramp\nand valve opening times are unknown.'),('After a 2 s delay','Both runs trip. A latched trip requires a\nseparate recovery decision. Restoring\nflow alone does not restart the load.')])
note('Use the simulator to compare response options, then validate on an instrumented test loop.','Sweep detection, switching and flow ramp times together. The studied delay is not a deployment requirement.')
end()
title(3,'Carrier drawing','A passive breakout for the MAC interface','KiCad 9    /    70 × 80 mm    /    2 copper layers    /    2.54 mm pitch    /    30.48 mm socket spacing')
image('carrier.png',[.055,.208,.47,.57])
notes([('Socket and probes','J1 and J2 accept a hypothetical module.\nJ3 mirrors J1. J4 mirrors J2. Square pads\nidentify pin 1. See pinmap.csv.'),('Signal contract','CLK and synchronous RESET, 8-bit A and B,\n24-bit Q mapped to acc[23:0]. VIO is\npassed through, with no regulation.'),('Verification','96 pad assignments checked after reload.\nKiCad found no error-level violations or\nunconnected pads. No hardware test.')])
note('The routed core has no pad ring or package. This carrier cannot accept bare silicon.','Before fabrication, specify the module, I/O levels, connector fits, decoupling and return plane. No PCB speed rating is implied.')
end()
title(4,'OpenROAD','Floorplan and power distribution','Nangate45   /   40% target core utilization   /   5 µm core margin   /   49.63 µm square die')
d=Path('mac.def').read_text()
cells=re.findall(r'- (_\d+_) (\w+) \+ PLACED \( (\d+) (\d+) \)',d)
assert len(cells)==len(r.vr)
ax=r.fig.add_axes([.081,.245,.40,.5])
ax.set(xlim=(0,49.63),ylim=(0,49.63),aspect='equal',xlabel='X (µm)',ylabel='Y (µm)')
ax.add_patch(Rectangle((0,0),49.63,49.63,color='#e9f0f3'))
for _,name,x,y in cells:
 ax.scatter(int(x)/2000,int(y)/2000,marker='s',color=orange if 'DFF' in name else green,s=9)
ax.set_title('Cell origins   /   orange = flip-flop')
ax=r.fig.add_axes([.53,.245,.385,.5])
im=ax.scatter(r.vr[:,0],r.vr[:,1],c=(1.1-r.vr[:,2])*1e6,s=13,cmap='viridis')
ax.set(aspect='equal',xlabel='X (µm)',ylabel='Y (µm)',title='VDD terminal drop (µV)')
r.fig.colorbar(im,ax=ax,shrink=.82)
note('The detailed router finished with zero reported violations. Static grid drop peaks near 0.226 mV.','The maps show terminal and origin coordinates. Use mac.gds for shapes and mac.def for physical design exchange.')
end()
title(5,'Icarus and OpenSTA','Signal agreement and clock timing','2048 cycles   /   signed-off manufacturing timing is outside this single-corner study')
m=data('signal_check')
assert len(m)==2048 and np.all(m[:,5]==m[:,6])
for i,(_,t,reset,a,b,q,_) in enumerate(m):
 assert q==(0 if reset else ((m[i-1,5] if i else 0)+a*b)%2**24)
def slack(k):
 return float(re.search(r'([-0-9.]+)\s+slack \(MET\)',Path(k+'.rpt').read_text())[1])
kpis([(f'{slack("setup"):.3f} ns','Setup slack'),(f'{slack("hold"):.3f} ns','Hold slack'),('10 ns','Clock period'),('0','Sample mismatches')])
for j,(lo,hi,t) in enumerate([(250,269,'24-bit wraparound'),(504,524,'Synchronous reset')]):
 ax=axis(.117+.446*j,.315,.35,.24);a=m[lo:hi]
 ax.step(a[:,0],a[:,5]/1e6,where='post',lw=2,color=green)
 ax.scatter(a[:,0],a[:,6]/1e6,s=14,color=orange,zorder=5)
 ax.set(xlabel='Cycle',ylabel='Accumulator (millions)',title=t)
note('Icarus checks logic and stimulus timing. OpenSTA checks path delays using an ideal clock and estimated routing RC.','Dots show expected samples. There is no SDF simulation, board signal-integrity analysis, clock tree or multi-corner sign-off.')
end()
r.pdf.close()
