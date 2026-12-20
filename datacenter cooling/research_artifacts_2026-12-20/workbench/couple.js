const {simulate}=require('./model')
const assert=require('node:assert/strict'),fs=require('fs')
function read(name){return fs.readFileSync('out/'+name,'utf8').trim().split(/\r?\n/)}
function save(name,header,data){fs.writeFileSync('out/'+name+'.csv',[header,...data.map(a=>a.join(','))].join('\n')+'\n')}
const powers=new Map(read('cells.rpt').slice(3).map(line=>{
 const v=line.trim().split(/\s+/)
 return [v[4],Number(v[3])]
}))
const pos=read('positions.csv').slice(1)
assert.equal(powers.size,pos.length)
const bins=Array(16).fill(0)
for(const line of pos){
 const [id,x,y]=line.split(',')
 assert(x>=0&&x<1&&y>=0&&y<1&&powers.has(id))
 bins[Math.floor(x*4)+4*Math.floor(y*4)]+=powers.get(id)
}
const total=bins.reduce((a,b)=>a+b)
assert(total>0&&bins.every(x=>x>=0))
const cases=[]
for(const fraction of [0,.25,.5,.75,1]){
 const weights=bins.map(p=>1-fraction+fraction*16*p/total)
 const {summary:s,rows}=simulate({weights})
 cases.push([fraction,s.maxJ,s.trip,s.served_pct,s.cooling])
 if(fraction===1)save('mapped_trace','seconds,hot_C,bath_C,flow_kg_s,power_W',rows.map(r=>[r.t,r.hot,r.b,r.flow,r.power]))
}
save('mapping','fraction,maxJ_C,trip_s,served_pct,cooling_kWh',cases)
save('bins','zone,watts,share',bins.map((v,i)=>[i,v,v/total]))
console.log('Mapped power',total,cases)
// Saturated inventory balance at fixed pressure. Sensible heat precedes evaporation.
const phase=[],cap=1510*.65*1183,latent=111600,limit=cap*(61-35)
for(const kw of [25,45,65]){
 let E=0,net=0
 for(let t=0;t<1800;t++){
  const load=t>=300&&t<1500?65000:40000
  const rejection=Math.min(kw*1000,Math.max(0,E+load))
  E+=load-rejection
  net+=load-rejection
  const T=35+Math.min(E,limit)/cap,m=Math.max(0,E-limit)/latent
  assert(m<1510*.65&&Math.abs((T-35)*cap+m*latent-net)<1e-6)
  phase.push([kw,t+1,T,m,rejection])
 }
}
save('phase','capacity_kW,seconds,bath_C,vapour_kg,rejection_W',phase)
