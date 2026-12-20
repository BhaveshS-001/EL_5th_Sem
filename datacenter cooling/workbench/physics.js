// Fully fixed, equal-area axial elements. Displacements in mm, moduli in MPa.
function stack(temps){
  const layers=[[.5,130000,2.6e-6],[.1,30000,22e-6],[2,110000,17e-6]]
  const K=Array.from({length:4},()=>Array(4).fill(0)),F=[0,0,0,0]
  layers.forEach(([l,E,a],i)=>{
    const k=E/l,p=E*a*(temps[i]-25)
    K[i][i]+=k; K[i+1][i+1]+=k
    K[i][i+1]-=k; K[i+1][i]-=k
    F[i]-=p; F[i+1]+=p
  })
  const det=K[1][1]*K[2][2]-K[1][2]**2
  const u=[0,(F[1]*K[2][2]-F[2]*K[1][2])/det,(F[2]*K[1][1]-F[1]*K[2][1])/det,0]
  const stress=layers.map(([l,E,a],i)=>E*((u[i+1]-u[i])/l-a*(temps[i]-25)))
  return {u1_mm:u[1],u2_mm:u[2],axial_MPa:stress[0],imbalance_MPa:Math.max(...stress)-Math.min(...stress)}
}
// Fully developed slit flow, solve -mu*d2v/dy2 = pressure gradient.
function channel(n,mu=.0085,gradient=1000,gap=.004){
  const h=gap/n, rhs=h*h*gradient/mu, v=Array(n+1).fill(0),d=[0]
  for(let i=1;i<n;i++){
    d[i]=i===1?2:2-1/d[i-1]
    v[i]=i===1?rhs:rhs+v[i-1]/d[i-1]
  }
  for(let i=n-1;i>0;i--)v[i]=(v[i]+v[i+1])/d[i]
  const mean=v.reduce((a,b)=>a+b)/n, exact=gradient*gap**2/(12*mu)
  return {n,mean_m_s:mean,analytic_m_s:exact,relative_error:Math.abs(mean/exact-1)}
}
module.exports={stack,channel}
