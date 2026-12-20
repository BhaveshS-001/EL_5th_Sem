"""Two-layer passive laboratory breakout. Dimensions in mm."""
import pcbnew as p
from pathlib import Path
import csv
B=p.BOARD()
mm=p.FromMM
def xy(x,y):return p.VECTOR2I(mm(x),mm(y))
def line(a,b):
 s=p.PCB_SHAPE(B);s.SetShape(p.SHAPE_T_SEGMENT);s.SetLayer(p.Edge_Cuts)
 s.SetStart(xy(*a));s.SetEnd(xy(*b));s.SetWidth(mm(.1));B.Add(s)
def label(x,y,value,size=.85):
 s=p.PCB_TEXT(B);s.SetText(value);s.SetTextSize(xy(size,size));s.SetTextThickness(mm(.14))
 s.SetPosition(xy(x,y));s.SetLayer(p.F_SilkS);B.Add(s)
def header(ref,x,y):
 h=p.FOOTPRINT(B);h.SetReference(ref);h.SetValue('1x24_P2.54')
 h.SetPosition(xy(x,y));h.Reference().SetVisible(False);h.Value().SetVisible(False)
 h.SetFPID(p.LIB_ID('Twin','Header_1x24'));B.Add(h)
 return h
nets={}
def pin(h,num,x,y,name):
 if name not in nets:
  net=p.NETINFO_ITEM(B,name); B.Add(net);nets[name]=net
 pad=p.PAD(h);pad.SetNumber(str(num));pad.SetAttribute(p.PAD_ATTRIB_PTH)
 pad.SetShape(p.PAD_SHAPE_RECT if num==1 else p.PAD_SHAPE_CIRCLE)
 pad.SetSize(xy(1.75,1.75));pad.SetDrillSize(xy(1,1));pad.SetLayerSet(p.PAD.PTHMask())
 pad.SetPosition(xy(x,y));pad.SetNet(nets[name]);h.Add(pad)
def route(a,b,name,layer=p.F_Cu):
 t=p.PCB_TRACK(B);t.SetStart(xy(*a));t.SetEnd(xy(*b));t.SetWidth(mm(.48 if name in ['GND','VIO'] else .25))
 t.SetNet(nets[name]);t.SetLayer(layer);B.Add(t)
corners=[(100,60),(170,60),(170,140),(100,140)]
for i in range(4):line(corners[i-1],corners[i])
signals=['CLK','RESET']+['A'+str(i) for i in range(8)]+['B'+str(i) for i in range(8)]+['Q'+str(i) for i in range(24)]
assert len(set(signals))==42
maprows=[]
for side,(x,z) in enumerate([(119.76,105),(150.24,165)]):
 a,b=('J1','J3') if not side else ('J2','J4')
 module=header(a,x,70.79);test=header(b,z,70.79)
 label(x,67,a);label(z,67,b)
 names=signals[21*side:21*(side+1)]
 names=['GND']+names[:10]+['VIO' if not side else 'GND']+names[10:]+['GND']
 for i,name in enumerate(names):
  y=70.79+2.54*i
  pin(module,i+1,x,y,name);pin(test,i+1,z,y,name)
  route((x,y),(z,y),name)
  label((x+z)/2,y,name)
  maprows.append([a,i+1,b,i+1,name])
 # Run the ground bus outside header holes.
 bus=102 if not side else 168
 for i in ([0,23] if not side else [0,11,23]):
  y=70.79+i*2.54
  route((z,y),(bus,y),'GND',p.B_Cu)
 route((bus,70.79),(bus,129.21),'GND',p.B_Cu)
route((102,70.79),(102,64),'GND',p.B_Cu)
route((102,64),(168,64),'GND',p.B_Cu)
route((168,64),(168,70.79),'GND',p.B_Cu)
label(135,64,'THERMOTWIN   /   MAC-24    REV A',1.24)
label(135,95,'MODULE',1.4);label(135,99,'30.48 mm',1);label(135,103,'J1  +  J2',1)
label(135,134,'PASSIVE TEST CARRIER   /   1 = TOP',1)
label(135,137,'VIO BY MODULE SPEC ONLY',.9)
p.SaveBoard('carrier.kicad_pcb',B)
with open('out/pinmap.csv','w') as f:
 w=csv.writer(f);w.writerow(['socket','pin','probe','probe_pin','net']);w.writerows(maprows)
R=p.LoadBoard('carrier.kicad_pcb')
for a,i,b,j,name in maprows:
 for ref,num in ((a,i),(b,j)):
  assert R.FindFootprintByReference(ref).FindPadByNumber(str(num)).GetNetname()==name
print('Verified 96 pad assignments')
