const faults = ['healthy','pump','partial','blockage','exchanger','drift','frozen','hot','outage','combined']
const fluids = {EC100:[810,2150,650],MineralOil:[850,1950,480]}
function simulate({fault='healthy',control='PID',fluid='EC100',dt=.5,standby=Infinity,peak=65000,
  weights=Array.from({length:16},(_,i)=>i===5?1.6:.96),ua=6500}={}) {
  if(!(standby>=0)||!faults.includes(fault)||!['PID','fixed','preview'].includes(control)||!fluids[fluid]||
     weights.length!==16||!weights.every(x=>Number.isFinite(x)&&x>=0)||!weights.some(Boolean)||
     ![1,.5,.25,.125].includes(dt)||!(peak>=40000&&peak<=80000)||!Number.isFinite(ua)||!(ua>0)||!Number.isFinite(peak)) throw Error('Invalid scenario')
  const [rho,cp,h]=fluids[fluid], cb=rho*.65*cp
  let served=0,requested=0; let j=weights.map(()=>40),b=35,x=30,integral=0,last=35,d=0,trip=-1,
      maxJ=40,maxB=b,cooling=0,it=0,residual=0,warning=0,stress=0
  const rows=[]
  for(let k=0;k<1800/dt;k++){
    const t=k*dt,f=t>=600&&t<1200&&!(fault==='pump'&&t>=600+standby)?fault:'healthy'
    const ambient=f==='hot'?40:25
    const demand=t>=300&&t<1500?peak:40000
    const sensor=f==='drift'||f==='combined'?b-(t-600)/60:f==='frozen'?last:b
    d+=dt*.05*((sensor-last)/dt-d)
    last=sensor
    const e=sensor-40
    const base=control==='preview'?((t>=240&&t<1440?peak:40000)/(12*cp)):1.65
    const raw=base+.28*e+integral+8.5*d
    const pump=control==='fixed'?1.65:Math.min(2.5,Math.max(.2,raw))
    integral+=dt*(.0018*e+.05*(pump-raw))
    const flow=['pump','outage','combined'].includes(f)?0:f==='partial'?pump*.4:f==='blockage'?pump*.25:pump
    const hot=Math.max(...j)
    if(trip<0&&(hot>=82||b>=52)) trip=t
    const load=trip>=0||f==='outage'?0:demand*(hot>=75?.8:1)
    served+=load*dt; requested+=demand*dt; const g=1/(.00025+1/(12*h*Math.max(.08,flow**.8)))
    const sink=['exchanger','outage'].includes(f)?0:ua*(x-ambient)
    const transfer=flow*cp*(b-x)
    const loss=14.3*(b-ambient)
    const overhead=f==='outage'?0:350+450*flow**3+.018*Math.max(0,sink)
    let heat=0,power=0
    const total=weights.reduce((a,v)=>a+v,0)
    const watts=j.map((v,i)=>load*weights[i]/total*(.95+.05*Math.exp(.015*(v-40))))
    const next=j.map((v,i)=>{
      const q=g*(v-b)/16
      power+=watts[i]
      heat+=q
      return v+dt*(watts[i]-q)*16/18000
    })
    const bn=b+dt*(heat-transfer-loss)/cb,xn=x+dt*(transfer-sink)/85000
    const stored=next.reduce((a,v,i)=>a+(v-j[i])*1125,0)+cb*(bn-b)+85000*(xn-x)
    residual=Math.max(residual,Math.abs(stored-dt*(power-sink-loss)))
    const mpa=130000*2.6e-6*Math.max(...j.map(v=>Math.abs(v-25)))/.72
    if(Number.isInteger(t)) rows.push({t,hot,b,x,flow,power,overhead,mpa,ambient,g,...Object.fromEntries(j.map((v,i)=>['T'+i,v])),...Object.fromEntries(watts.map((v,i)=>['W'+i,v]))})
    stress=Math.max(stress,mpa)
    warning+=hot>=75?dt:0
    maxJ=Math.max(maxJ,hot,...next)
    maxB=Math.max(maxB,bn)
    cooling+=overhead*dt/36e5
    it+=power*dt/36e5
    j=next;b=bn;x=xn
  }
  return {rows,summary:{fault,control,fluid,peak,maxJ,maxB,trip,warning,stress,cooling,it,residual,served_pct:100*served/requested}}
}
if(typeof module!=='undefined') module.exports={simulate,faults,fluids}
