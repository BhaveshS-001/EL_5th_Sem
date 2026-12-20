const fs=require('node:fs'),assert=require('node:assert/strict')
const {simulate,faults,fluids}=require('./model')
fs.mkdirSync('out',{recursive:true})
function csv(name,rows){
  const keys=Object.keys(rows[0])
  fs.writeFileSync('out/'+name+'.csv',[keys,...rows.map(r=>keys.map(k=>r[k]))].join('\n')+'\n')
}
const scenarios=[]
for(const fluid of Object.keys(fluids)) for(const control of ['fixed','PID','preview']) for(const fault of faults){
  const {summary:s,rows}=simulate({fluid,control,fault})
  assert(s.served_pct>0 && s.served_pct<=100); assert(s.residual<1e-6 && s.it>0 && s.cooling>0)
  assert(rows.every(r=>r.flow>=0&&r.flow<=2.5&&(s.trip<0||r.t<s.trip||r.power===0)))
  if(fluid==='EC100'&&control==='PID'){
    if(fault==='healthy')assert.equal(s.trip,-1)
    if(fault==='pump')assert(s.trip>=600&&s.trip<610)
    csv(fault,rows.filter(r=>r.t%5===0||Math.abs(r.t-600)<10))
  }
  scenarios.push(s)
}
csv('scenarios',scenarios)
const convergence=['healthy','pump','exchanger'].flatMap(fault=>[1,.5,.25,.125].map(dt=>({dt,...simulate({fault,dt}).summary})))
csv('convergence',convergence)
assert(Math.abs(convergence[6].trip-convergence[7].trip)<=.5)
const replay=simulate({dt:1,fault:'pump'}).rows
csv('benchmark',replay)
assert.throws(()=>simulate({dt:0}))
assert.throws(()=>simulate({weights:[]}))
console.log('Passed 60 scenarios, energy balance, flow bounds, shutdown latch, pump timing refinement and invalid inputs')
const bin=require('./import')
const pos='instance\tx\ty\na\t0\t0\nb\t1\t1'
const w=bin(pos,'instance\twatts\na\t2\nb\t3')
assert.equal(w[0],2)
assert.equal(w[15],3)
assert.throws(()=>bin(pos,'header\nz\t2'))
assert.throws(()=>bin(pos,'header\na\t-2'))
const {stack,channel}=require('./physics')
const mesh=[8,16,32,64,128].map(n=>channel(n))
mesh.forEach(r=>assert(Math.abs(r.relative_error-1/r.n**2)<1e-10))
csv('channel',mesh)
const stress=replay.map(({t,hot,b})=>({t,...stack([hot,(hot+b)/2,b])}))
assert.equal(stack([25,25,25]).axial_MPa,0)
assert(stress.every(r=>r.imbalance_MPa<1e-9&&r.axial_MPa<0))
csv('stack',stress)
console.log('Passed placement mapping, slit-flow refinement and restrained stack equilibrium')
const vm=require('node:vm')
const elements={}
const document={getElementById(id){
  return elements[id]??={value:id==='time'?602:null,add(o){this.value??=o.value},setAttribute(k,v){this[k]=v}}
}}
const html=fs.readFileSync('index.html','utf8')
vm.runInNewContext(fs.readFileSync('model.js','utf8')+'\n'+html.split('<script>')[1].split('</script>')[0],{document,Option:class{constructor(value){this.value=value}}})
assert(elements.stats.innerHTML.includes('None'))
elements.fault.value='pump'
elements.fault.onchange()
assert(elements.stats.innerHTML.includes('602 s'))
assert.equal(elements.map.innerHTML.match(/<span/g).length,16)
console.log('Passed dashboard rendering and fault selection with simulated DOM')
const sweep=[]
for(const ua of [5200,6500,7800])for(const peak of [40000,50000,60000,65000,70000,80000]){
 const {summary}=simulate({ua,peak})
 assert(Number.isFinite(summary.maxJ))
 sweep.push({ua,...summary})
}
csv('sensitivity',sweep)
