const {chromium}=require('@playwright/test'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
 try{
 const p=await b.newPage({viewport:{width:1366,height:768},reducedMotion:'no-preference'})
 p.on('pageerror',e=>{console.error(e.message);process.exitCode=1})
 await p.goto(require('url').pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href,{timeout:60000})
 const quarter=()=>p.inputValue('#range')
 const advance=async()=>p.waitForFunction(old=>document.querySelector('#range').value!==old,await quarter(),{timeout:8000})
 const hold=async()=>{const q=await quarter();await p.waitForTimeout(1300);assert.equal(await quarter(),q)}
 assert.equal(await p.locator('#play,#runMap').count(),0)
 await hold()
 await p.click('#analysisMode')
 assert.equal(await p.inputValue('#speed'),'1600')
 await p.locator('#range').fill('107')
 await p.waitForFunction(()=>Number(document.querySelector('#range').value)<30)
 await advance()
 await p.click('#layersTab');await p.click('#expand');await advance()
 await p.selectOption('#speed','0');await hold()
 await p.selectOption('#speed','400');await advance()
 await p.keyboard.press('Escape');await p.click('#storyMode');await hold()
 await p.click('#analysisMode');await advance()
 console.log('Automatic wrap, expanded playback, speed controls and Story suspension passed')
 await p.close()

 // Mobile starts on the map with no profile reading in the DOM.
 const mobile=await b.newPage({
  viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'no-preference'
 })
 const errors=[]
 mobile.on('pageerror',error=>errors.push(error.message))
 await mobile.goto(require('url').pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href)
 await mobile.tap('#analysisMode')
 await mobile.waitForSelector('#map canvas')
 await mobile.waitForSelector('#outlookKey',{state:'attached'})
 assert.equal(await mobile.locator('#waterReading').count(),0)
 const first=Number(await mobile.inputValue('#range'))
 await mobile.waitForFunction(
  start=>Number(document.querySelector('#range').value)>=start+2,
  first,{timeout:10000}
 )
 await mobile.tap('#sectionTab')
 await mobile.waitForSelector('#waterReading')
 assert.deepEqual(errors,[])
 console.log('Mobile playback before the profile is drawn passed')
 await mobile.close()
 }finally{await b.close()}
})()
