// Change only the floor on forced-convection scaling in the original model.
const fs=require('node:fs'),vm=require('node:vm')
const source=fs.readFileSync('model.js','utf8')
const token='Math.max(.08,flow**.8)'
if(source.split(token).length!==2)throw Error('Unexpected model version')
console.log('floor,step_s,trip_delay_s,peak_C,served_pct')
for(const floor of [.04,.08,.12,.16]){
 const scope={module:{exports:{}}}
 vm.runInNewContext(source.replace(token,'Math.max('+floor+',flow**.8)'),scope)
 for(const dt of [.5,.125]){
 const s=scope.module.exports.simulate({dt,fault:'pump'}).summary
 console.log([floor,dt,s.trip<0?'none':s.trip-600,s.maxJ,s.served_pct].join(','))
 }
}
