const {chromium}=require('@playwright/test'),{pathToFileURL}=require('url')
;(async()=>{
const b=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
const p=await b.newPage({viewport:{width:1366,height:768}})
p.on('pageerror',e=>console.log(e.message.slice(0,120)))
await p.goto(pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href)
await p.waitForTimeout(2100)
for(let [width,height] of [[1366,768],[1280,650],[1536,864],[1920,1080],[1024,768],[390,844],[375,667],[844,390]]){
await p.setViewportSize({width,height});await p.waitForTimeout(280)
const test=async()=>console.log(width,height,await p.evaluate(()=>[document.documentElement.scrollWidth-innerWidth,document.documentElement.scrollHeight-innerHeight,document.getElementById('map').clientWidth,...['map','profile','history'].map(id=>document.getElementById(id).clientHeight),...[...document.querySelectorAll('.panel,.stat')].filter(el=>el.scrollHeight>el.clientHeight+1||el.scrollWidth>el.clientWidth+1).map(el=>el.className)]))
await test()
if(width===1366||width===1280||width===375)await p.screenshot({path:width+'.jpg'})
if(width===1366){await p.click('#expand');await p.waitForTimeout(550);await test();await p.keyboard.press('Escape');await p.waitForTimeout(400);await test()}
if(width<901){await p.click('#sectionTab');await test();await p.click('#mapTab')}
}
}finally{await b.close()}
})()
