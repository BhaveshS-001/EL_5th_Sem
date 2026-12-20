# Run inside KLayout using -b -r layout.py
import pya
from pathlib import Path
base=Path('/opt/twin')
tech=pya.Technology()
tech.load(str(base/'tech.lyt'))
opts=tech.load_layout_options
opts.lefdef_config.lef_files=[str(base/('NangateOpenCellLibrary.'+k+'.lef')) for k in ('tech','macro')]
layout=pya.Layout()
layout.read('out/mac.def',opts)
top=layout.cell('mac')
assert top is not None
library=pya.Layout()
library.read(str(base/'cells.gds'))
count=0
for cell in list(layout.each_cell()):
    src=library.cell(cell.name)
    if src is not None:
        cell.clear()
        cell.copy_tree(src)
        count+=1
assert count>0
assert all(not inst.cell.is_empty() for inst in top.each_inst())
top.write('out/mac.gds')
v=pya.Layout()
v.read('out/mac.gds')
assert v.top_cell().name=='mac'
print('GDS library cells merged',count,'bounds',v.top_cell().dbbox())
