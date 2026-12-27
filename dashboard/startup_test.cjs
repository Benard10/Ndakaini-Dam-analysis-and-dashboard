const {chromium}=require('@playwright/test'),{pathToFileURL}=require('url')
;(async()=>{const b=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
const p=await b.newPage({viewport:{width:1366,height:768}})
const errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.goto(pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href)
for(const mode of ['launch','refresh']){
 if(mode==='refresh')await p.reload()
 await p.waitForTimeout(1700)
 if(await p.inputValue('#base')!=='Satellite'||await p.innerText('#warn'))throw Error(mode)
 console.log(mode,await p.innerText('#source'))
 await p.selectOption('#base','Terrain')
 await p.waitForTimeout(600)
 if(!/GEM-15/.test(await p.innerText('#source')))throw Error('terrain')
}
if(errors.length)throw Error(errors.join())
}finally{await b.close()}})()
