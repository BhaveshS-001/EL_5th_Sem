// Geometry in metres, Z up. Both CAD and the offline viewer use these parts.
function facility(){
 const parts=[]
 function box(name,color,x,y,z,w,d,h,unit=-1){
   parts.push({name,color,x,y,z,w,d,h,unit})
 }
 const dark='#263f54',light='#d0dfe4',base='#567084',cold='#00bfc5',warm='#ed8153'
 box('slab','#b8c9cd',0,0,-.16,12,8,.16)
 for(const y of [1.6,5.7]){
  const i=y<4?0:3
  box('bund',base,1,y-.26,.001,6.9,1.22,.065)
  for(let j=0;j<3;j++){
   const x=1.25+2.35*j,k=i+j
   box('plinth',dark,x,y,.066,1.4,.7,.12,k)
   box('bottom',light,x,y,.186,1.4,.7,.035,k)
   for(const b of [0,.665])box('wall',light,x,y+b,.221,1.4,.035,.815,k)
   for(const a of [0,1.365])box('end',base,x+a,y+.035,.221,.035,.63,.815,k)
   for(let n=0;n<12;n++){
    box('blade','#124e55',x+.095+n*.108,y+.08,.26,.035,.54,.735,k)
    box('grip','#94babe',x+.09+n*.108,y+.19,.995,.045,.32,.065,k)
   }
   box('beacon',cold,x+.12,y-.018,.79,1.16,.018,.072,k)
   box('bath','#18bbb5',x+.035,y+.035,.23,1.33,.63,.69,k)
  }
  const offset=y<4?-.62:1.32
  for(let j=0;j<2;j++){
   const c=j?warm:cold,z=.38+.36*j,py=y+offset
   box('main',c,1.7,py,z,8.6,.075,.075)
   for(let a=0;a<3;a++)box('branch',c,1.7+a*2.35+.35*j,Math.min(py,y+.35),z,.075,Math.abs(offset-.35)+.04,.075,a+i)
   box('return',c,10.22,Math.min(py,4),z,.08,Math.abs(py-4)+.04,.075)
  }
 }
 box('CDU',dark,9.8,3.15,0,1.45,1.7,1.93)
 for(let i=0;i<13;i++)box('vent',base,9.75,3.28,.73+i*.078,.05,1.42,.035)
 for(let i=0;i<2;i++){
  box('pump',i?warm:cold,8.94,3.25+.83*i,0,.86,.61,.58,i)
  box('motor',light,9.05,3.35+.83*i,.58,.64,.41,.26)
 }
 for(const y of [2.97,4.94])box('aisle','#f7d887',.4,y,.003,8.04,.04,.006)
 for(let j=0;j<3;j++){
  box('rack',dark,8.4+j*1.04,7.2,0,.84,.65,2.2)
  for(let n=0;n<11;n++)box('panel',base,8.45+j*1.04,7.18,.12+.18*n,.74,.025,.14)
 }
 return parts
}
if(typeof module!=='undefined'){
 const fs=require('fs'),assert=require('assert/strict')
 const {simulate}=require('./model')
 const p=facility()
 for(const a of p)assert(a.x>=0&&a.x+a.w<=12&&a.y>=0&&a.y+a.d<=8&&Math.min(a.w,a.d,a.h)>0)
 assert.equal(p.filter(a=>a.name==='blade').length,72)
 const s=['// Metres converted to millimetres. Rectangular pipe envelopes.','scale(1000) union(){']
 for(const a of p.filter(a=>a.name!=='bath'))s.push('  color("'+a.color+'") translate(['+[a.x,a.y,a.z]+']) cube(['+[a.w,a.d,a.h]+']); // '+a.name)
 fs.writeFileSync('facility.scad',s.join('\n')+'\n}\n')
 const rows=['delay_s,step_s,peak_C,trip_s,served_pct']
 for(const dt of [.5,.125])for(const standby of [0,.5,1,1.5,2,3,5,600]){
  const r=simulate({dt,fault:'pump',standby}).summary
  if(standby===0)assert.equal(r.trip,-1)
  if(standby===600)assert(r.trip>600)
  rows.push([standby,dt,r.maxJ,r.trip,r.served_pct].join(','))
 }
 fs.writeFileSync('out/standby.csv',rows.join('\n')+'\n')
}
