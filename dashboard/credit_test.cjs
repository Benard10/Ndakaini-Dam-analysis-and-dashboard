const {chromium}=require('@playwright/test'),assert=require('node:assert/strict')
;(async()=>{
const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
const p=await b.newPage()
await p.goto(require('url').pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href,{timeout:60000})
await p.click('#analysisMode')
await p.waitForSelector('summary .ofmCredit')
for(const width of [1365,390]){
 await p.setViewportSize({width,height:width===390?844:600})
 const a=await p.locator('main > details > summary').boundingBox(),c=await p.locator('.ofmCredit').boundingBox()
 console.log(width,a,c)
 assert(Math.abs(a.x+a.width-c.x-c.width)<2 && c.y>=a.y-1 && c.y+c.height<=a.y+a.height+1)
 await p.locator('main > details > summary').click({position:{x:20,y:6}})
 assert(await p.isVisible('main > details[open] p:first-of-type'))
 const sources=p.locator('#mapSources')
 assert.equal(await sources.locator('dt').count(),6)
 assert.equal(await sources.locator('a[href*="openstreetmap.org/copyright"]').count(),1)
 assert(await sources.evaluate(el=>el.scrollWidth<=el.clientWidth+1))
 await p.keyboard.press('Escape')
}
await p.click('#layersTab');await p.click('#expand')
assert(await p.isVisible('#map .ofmCredit'))
await p.keyboard.press('Escape')
assert(await p.isVisible('summary .ofmCredit'))
}finally{await b.close()}
})()

