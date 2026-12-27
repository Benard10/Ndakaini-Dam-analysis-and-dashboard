const {chromium}=require('@playwright/test'),assert=require('node:assert/strict')
;(async()=>{
const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
const p=await b.newPage({viewport:{width:1366,height:768}})
let tiles=0
p.on('pageerror',e=>{console.log(e.message);process.exitCode=1})
p.on('response',r=>{if(r.url().includes('openfreemap')&&r.ok()){if(!tiles||r.url().includes('fonts'))console.log(r.url());tiles++}})
p.on('requestfailed',r=>{if(r.url().includes('openfreemap')&&!tiles)console.log(r.failure())})
await p.goto(require('url').pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href)
await p.click('#analysisMode')
await p.waitForSelector('.ofmCredit')
await p.waitForTimeout(5000)
console.log('responses',tiles,await p.innerText('#warn'))
await p.selectOption('#base','Plain')
assert(!await p.isVisible('.ofmCredit'))
await p.selectOption('#base','Satellite')
await p.click('#basinToggle')
assert(!await p.isVisible('.ofmCredit'))
await p.click('#basinToggle')
assert(await p.isVisible('.ofmCredit'))
}finally{await b.close()}
})()
