const {chromium}=require('@playwright/test'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
 try{
  const p=await b.newPage({viewport:{width:1366,height:768}})
  await p.goto(require('url').pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href)
  await p.waitForTimeout(2200)
  await p.evaluate(()=>{
   window.framesY=[]
   new MutationObserver(ms=>{for(const m of ms)if(m.attributeName==='cy')framesY.push(m.target.getAttribute('cy'))}).observe(document.querySelector('#profile'),{attributes:true,subtree:true})
   document.querySelector('#analysisMode').click()
  })
  await p.waitForFunction(()=>framesY.length>=3,null,{timeout:8000})
  const result=await p.evaluate(()=>{
   const speed=document.querySelector('#speed');speed.value='0';speed.dispatchEvent(new Event('change'))
   const y=()=>document.querySelector('#profile circle').getAttribute('cy')
   const paused=y()
   document.querySelector('#range').dispatchEvent(new Event('input'))
   return [new Set(framesY).size,paused,y()]
  })
  assert.equal(result[1],result[2]);assert(result[0]>=3)
  await p.emulateMedia({reducedMotion:'reduce'})
  await p.evaluate(()=>{framesY.length=0;document.querySelector('#next').click()})
  await p.waitForTimeout(450)
  assert.equal(await p.evaluate(()=>framesY.length),0)
  console.log('Intermediate positions, paused Y and exact Y',result,'Reduced motion passed')
 }finally{await b.close()}
})()
