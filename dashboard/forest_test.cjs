const {chromium}=require('@playwright/test'),{pathToFileURL}=require('url')
;(async()=>{const b=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{const p=await b.newPage({viewport:{width:1366,height:768}})
p.on('pageerror',e=>{console.error(e.message);process.exitCode=1})
await p.goto(pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href)
await p.waitForTimeout(1800)
for(const [id,name] of [['','forest-dam'],['forestFit','forest-overview'],['basinToggle','forest-basin'],['forest','hidden']]){
if(id)await p.click('#'+id,{timeout:4000})
await p.waitForTimeout(700)
console.log(name,await p.innerText('#warn'),await p.locator('#waterReading text').evaluate(el=>el.getComputedTextLength()),await p.innerText('#forestShare'))
if(name!=='hidden')await p.screenshot({path:name+'.jpg'})
}
}finally{await b.close()}})()
