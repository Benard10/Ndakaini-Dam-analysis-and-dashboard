const {chromium}=require('@playwright/test'),{pathToFileURL}=require('url')
;(async()=>{
const b=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
const p=await b.newPage({viewport:{width:1366,height:768}})
p.on('pageerror',e=>{console.error(e);process.exitCode=1})
await p.goto(pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href)
await p.waitForTimeout(1800)
for(const [mode,dir] of [['Satellite','out'],['Terrain','in'],['Terrain + satellite','out']]){
 await p.selectOption('#base',mode)
 for(let k=0;k<6;k++){
 const button=p.locator('.maplibregl-ctrl-zoom-'+dir)
 if(await button.isDisabled())break
 await button.evaluate(el=>el.click());await p.waitForTimeout(750)
 }
 await p.waitForTimeout(600)
 console.log(mode,dir,await p.locator('#warn').innerText(),await p.locator('.maplibregl-ctrl-scale').innerText())
 await p.screenshot({path:mode.split(' ')[0]+dir+'.jpg'})
 await p.click('#home');await p.waitForTimeout(650)
}
await p.selectOption('#year','2012');await p.selectOption('#quarter','Q4')
console.log(await p.locator('#status').innerText())
await p.click('#play');await p.waitForTimeout(1000);await p.click('#play')
console.log(await p.locator('#date').innerText())
}finally{await b.close()}
})()

