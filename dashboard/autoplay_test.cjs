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
 await p.waitForFunction(()=>Number(document.querySelector('#range').value)<30)
 await advance()
 await p.click('#layersTab');await p.click('#expand');await advance()
 await p.selectOption('#speed','0');await hold()
 await p.selectOption('#speed','400');await advance()
 await p.keyboard.press('Escape');await p.click('#storyMode');await hold()
 await p.click('#analysisMode');await advance()
 console.log('Automatic wrap, expanded playback, speed controls and Story suspension passed')
 }finally{await b.close()}
})()
