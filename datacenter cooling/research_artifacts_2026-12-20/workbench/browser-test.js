// Test with Edge's private stdio pipe and a temporary user profile.
const {spawn}=require('node:child_process'),fs=require('node:fs'),os=require('node:os'),path=require('node:path')
const {pathToFileURL}=require('node:url'),assert=require('node:assert/strict')
const browser=spawn(process.env.BROWSER_EXE||'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
 ['--headless=new','--no-first-run','--disable-background-networking','--remote-debugging-pipe','--enable-unsafe-swiftshader','--use-angle=swiftshader','--user-data-dir='+fs.mkdtempSync(path.join(os.tmpdir(),'twin-ui-'))],{stdio:['ignore','ignore','ignore','pipe','pipe'],windowsHide:true})
let id=0,buffer='',sessionId
const pending=new Map()
function cmd(method,params={}){
 return new Promise((resolve,reject)=>{
 pending.set(++id,{resolve,reject})
 browser.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0')
 })
}
browser.stdio[4].setEncoding('utf8')
browser.stdio[4].on('data',b=>{
 const parts=(buffer+b).split('\0');buffer=parts.pop()
 for(const p of parts){
  const r=JSON.parse(p)
  if(r.method==='Runtime.exceptionThrown')console.error(r.params.exceptionDetails.exception?.description)
  if(!pending.has(r.id))continue
  const q=pending.get(r.id);pending.delete(r.id)
  if(r.error)q.reject(Error(r.error.message));else q.resolve(r.result)
 }
})
const wait=n=>new Promise(r=>setTimeout(r,n))
async function evaluate(expression){
 const r=await cmd('Runtime.evaluate',{expression,returnByValue:true})
 if(r.exceptionDetails)throw Error(r.exceptionDetails.exception.description)
 return r.result.value
}
async function test(){
 const {targetId}=await cmd('Target.createTarget',{url:'about:blank'})
 sessionId=(await cmd('Target.attachToTarget',{targetId,flatten:true})).sessionId
 await cmd('Runtime.enable')
 await cmd('Emulation.setDeviceMetricsOverride',{width:1440,height:1024,deviceScaleFactor:1,mobile:false})
 await cmd('Page.navigate',{url:pathToFileURL(path.resolve('studio.html')).href})
 await wait(3000)
 assert(await evaluate('renderer.info.render.calls>100'))
 fs.writeFileSync('out/hall.png',Buffer.from((await cmd('Page.captureScreenshot')).data,'base64'))
 for(const [mode,status] of [['pump','Latched off'],['standby','Running'],['healthy','Running']]){
  const text=await evaluate("document.getElementById('scenario').value='"+mode+"';load();t=605;paint();document.getElementById('metrics').innerText")
  console.log(mode,text)
  if(mode==='pump')assert(text.includes(status));else assert(!text.includes('Latched off')&&!text.includes('No flow'))
 }
 await evaluate("document.getElementById('plan').click();document.getElementById('run').click()")
 await wait(650)
 assert(await evaluate('t>605'))
 await evaluate("document.getElementById('run').click()")
 fs.writeFileSync('out/plan.png',Buffer.from((await cmd('Page.captureScreenshot')).data,'base64'))
}
const timeout=setTimeout(()=>{browser.kill();process.exit(1)},45000)
test().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{sessionId=undefined;await cmd('Browser.close');clearTimeout(timeout)})
