const {simulate}=require('./model')
console.log('fluid,control,peak_W,delay_s,trip_s,max_C,served_pct')
for(const fluid of ['EC100','MineralOil'])
for(const control of ['fixed','PID','preview'])
for(const peak of [50000,60000,65000,70000,80000])
for(let k=0;k<=32;k++){
 const standby=k/8
 const s=simulate({fluid,control,peak,dt:.125,standby,fault:'pump'}).summary
 console.log([fluid,control,peak,standby,s.trip,s.maxJ,s.served_pct].join(','))
}
