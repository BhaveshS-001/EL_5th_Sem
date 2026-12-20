const fs=require('node:fs')
const {simulate}=require('./model')
function bin(placement,power){
  const cells=new Map(placement.trim().split(/\r?\n/).slice(1).map(line=>{
    const [id,x,y]=line.split('\t')
    if(!id||!x||!y||![x,y].every(a=>a>=0&&a<=1))throw Error(line)
    return [id,Math.min(3,Math.floor(4*x))+4*Math.min(3,Math.floor(4*y))]
  }))
  const w=Array(16).fill(0),seen=new Set()
  for(const line of power.trim().split(/\r?\n/).slice(1)){
    const [id,p]=line.split('\t')
    if(!cells.has(id)||seen.has(id)||!p||!(+p>=0&&Number.isFinite(+p)))throw Error(line)
    seen.add(id)
    w[cells.get(id)]+=Number(p)
  }
  return w
}
if(require.main===module){
  const weights=bin(...process.argv.slice(2,4).map(f=>fs.readFileSync(f,'utf8')))
  const {summary}=simulate({weights})
  console.log(JSON.stringify({watts:weights,summary},null,2))
}
module.exports=bin
