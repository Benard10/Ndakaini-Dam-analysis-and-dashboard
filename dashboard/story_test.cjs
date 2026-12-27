const outlook=require('../Data/Outputs/Layers/Dashboard/outlook.json'), forecast=require('../Data/Outputs/Layers/Dashboard/forecast.json')
const endShare=name=>outlook.find(r=>r.year===2036&&r.q===4&&r.scenario===name).capacity.toFixed(1)
const {chromium}=require('@playwright/test'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
 try{
 for(const width of [1366,390]){
 const p=await b.newPage({viewport:{width,height:width===390?844:768},reducedMotion:'reduce'})
 p.setDefaultTimeout(30000)
 p.on('pageerror',e=>{console.error(e);process.exitCode=1})
 await p.goto(require('url').pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href)
 await p.waitForTimeout(1800)
 assert(!await p.isVisible('#motion'))
 assert(await p.isVisible('#story'))
 assert.equal(await p.getAttribute('#storyMode','aria-pressed'),'true')
 assert(!await p.isVisible('#map'))
 for(let i=0;i<23;i++){
 if(i)await p.click('#later')
 await p.waitForTimeout(160)
 console.log(width,i,await p.innerText('#chapterName'))
 assert.equal(await p.locator('#story .techButton,#story footer,#story details').count(),0)
 assert.equal(await p.getAttribute('[data-part="'+(i<16?0:1)+'"]','aria-pressed'),'true')
 if(i>=7)await p.screenshot({path:'check'+width+i+'.jpg'})
 if(i<7)assert.equal(await p.locator('figure:visible img').first().evaluate(x=>x.naturalWidth>0),true)
 assert.equal(await p.locator('#steps button').nth(i).getAttribute('aria-current'),'true')
 if(i>=7){
 const chart=p.locator('figure:visible .finding')
 assert(await chart.evaluate(e=>e.scrollWidth<=e.clientWidth+1&&e.scrollHeight<=e.clientHeight+1))
 if(i===17){await p.click('[data-driver="2"]');assert((await p.innerText('#driverText')).includes('Population'))}
 if(i===22){
   assert.equal(await chart.locator('img,svg,button').count(),0)
   assert.equal(await chart.locator('.closingFindings>div').count(),3)
   const text=await p.locator('#chapters section').nth(i).innerText()
   assert(!/\bI\b|20,000|terraces|grass strips|riverbanks|Design new high-rise/.test(text))
   for(const term of ['Protect the rivers','Recommend that developers','basement tanks','schools','Homes with space','Repair leaks','Northern Collector Tunnel'])assert(text.includes(term))
 }
 if(i===21){await p.locator('#futureSplit').press('End');assert.equal(await p.getAttribute('#clipL','width'),'442')}
 if(i===20){
   const slider=p.locator('#decadeYear')
   assert((await chart.innerText()).includes(forecast.example.capacity_pct[39].toFixed(1)+'%'))
   await slider.press('Home')
   assert.equal(await p.innerText('#yearRead'),'Jan\u2013Mar 2027')
   assert((await chart.innerText()).includes(forecast.example.capacity_pct[0].toFixed(1)+'%'))
   await slider.press('End')
   assert.equal(await chart.locator('polyline').count(),1)
 }
 if(i===16){
  const lines=chart.locator('polyline')
  assert.equal(await lines.count(),2)
  assert.equal(await chart.locator('polygon').count(),0)
  const points=(await lines.nth(1).getAttribute('points')).split(' ')
  const baseline=forecast.example.capacity_pct
  assert.equal(points.length,40)
  points.forEach((point,j)=>assert(Math.abs(Number(point.split(',')[1])-(147-1.35*baseline[j]))<1e-6))
 }
 if(i===18){
  const lines=chart.locator('polyline')
  assert.equal(await lines.count(),12)
  const selected=chart.locator('[data-selected-run]')
  assert.equal(await selected.getAttribute('data-selected-run'),String(forecast.example.number))
  const points=(await selected.getAttribute('points')).split(' ')
  assert.equal(points.length,40)
  points.forEach((point,j)=>assert(Math.abs(Number(point.split(',')[1])-(147-1.35*forecast.example.capacity_pct[j]))<1e-6))
  assert((await chart.innerText()).includes('9,183'))
 }
 if(i===19){
  for(const j of [0,1,2,3,0]){
   await p.click('[data-limit="'+j+'"]')
   assert.equal(await p.getAttribute('[data-outline].selected','data-outline'),String(j))
   assert((await p.innerText('#futureReading')).includes(forecast.example.capacity_pct[j].toFixed(1)+'%'))
  }
 }
 if(i===9){
   const chartText=await chart.innerText()
   for(const value of ['37.98%','22.49%','94.14%','39.21%','69%','59.81%','84%','63.12%','46.78%','43.65%'])assert(chartText.includes(value))
   const text=await p.locator('#chapters section').nth(i).innerText()
   for(const value of ['46.78%','43.65%','94.14%','39.21%','2.18','32.74','30.56'])assert(text.includes(value))
 }
 if(i===11){
 assert.equal(await p.locator('[data-loss]').count(),16)
 assert((await chart.innerText()).includes('28.92'))
 await p.click('[data-loss="2025"]')
 assert((await chart.innerText()).includes('15.31'))
 }
 if(i===8){
 assert.equal(await p.locator('[data-year]').count(),17)
 assert((await chart.innerText()).includes('43.7'))
 await p.click('[data-year="2015"]')
 assert((await chart.innerText()).includes('July\u2013September'))
 await p.click('[data-year="2012"]')
 assert((await chart.innerText()).includes('Gap filled'))
 }
 }
 if(i===2){
  assert((await p.innerText('#forestShare')).includes('44.78 km² (62.4%)'))
  assert(!await p.isVisible('#story #hydroStats'))
 }
 if(i===4){
 const chart=p.locator('figure:visible img')
 assert(await chart.evaluate(x=>x.src.startsWith('data:image/svg+xml')&&decodeURIComponent(x.src).includes('2025.79 m  /  30.56 Million Cubic Metres  /  43.7%')))
 await chart.screenshot({path:'profile-'+width+'.png'})
 }
 if(i===3){
 const labels=p.locator('#extentLabels')
 assert((await labels.innerText()).includes('1.04 km²'))
 assert((await labels.innerText()).includes('2.45 km²'))
 for(const key of ['Home','End']){
  await p.locator('#split').press(key)
  assert(await labels.evaluate(e=>e.scrollWidth<=e.clientWidth && e.firstElementChild.getBoundingClientRect().right<=e.lastElementChild.getBoundingClientRect().left))
 }
 }
 }
 await p.click('#explore')
 await p.waitForSelector('#map canvas')
 assert.equal(await p.inputValue('#year'),'2027')
 assert.equal(await p.inputValue('#scenario'),'example')
 const checkRun=async index=>{
  const row=forecast.example.quarters[index]
  const level=row.level_m.toFixed(2)
  const share=row.capacity_pct.toFixed(1)
  const stats=await p.textContent('#stats')
  assert(stats.includes(level) && stats.includes(share))
  if(width===390) await p.click('#sectionTab')
  assert((await p.textContent('#waterReading')).includes(level))
  if(width===390) await p.click('#mapTab')
  assert(!(await p.locator('#history').innerHTML()).includes('#183c51'))
 }
 await checkRun(0)
 await p.selectOption('#year','2035')
 await p.selectOption('#quarter','Q4')
 await checkRun(35)
 await p.selectOption('#year','2036')
 await p.selectOption('#quarter','Q4')
 await checkRun(39)
 await p.selectOption('#scenario','Pressure')
 assert((await p.innerText('#stats')).includes(endShare('Pressure')))
 await p.selectOption('#scenario','Recovery')
 assert((await p.innerText('#stats')).includes(endShare('Recovery')))
 await p.screenshot({path:'future'+width+'.jpg'})
 await p.selectOption('#scenario','Baseline')
 await p.selectOption('#year','2026')
 assert(!await p.isVisible('#scenario'))
 await p.click('#next')
 assert((await p.innerText('#stats')).includes(forecast.values[1].level_m.toFixed(2)))
 await p.click('#prev')
 await p.waitForFunction(()=>document.querySelector('#map canvas').clientWidth>200)
 assert(await p.isVisible('#layersTab'))
 assert(!await p.isVisible('#basinToggle'))
 await p.click('#layersTab')
 await p.check('#outlookToggle')
 await p.waitForSelector('#outlookKey:visible')
 assert((await p.innerText('#outlookKey')).includes(forecast.values[1].level_m.toFixed(2)))
 await p.uncheck('#outlookToggle')
 assert(!await p.isVisible('#outlookKey'))
 const reserve=p.locator('#map .reserveLabel').filter({hasText:'Aberdare Forest Reserve'})
 assert(!await p.isChecked('#forestToggle'))
 assert(!await reserve.isVisible())
 await p.click('#expand')
 await p.click('#layersTab')
 await p.click('#basinToggle')
 await p.click('#layersTab')
 assert(!await p.isChecked('#forestToggle'))
 assert(!await reserve.isVisible())
 await p.check('#forestToggle')
 await reserve.waitFor({state:'visible'})
 await p.uncheck('#flowLabels')
 assert(!await reserve.isVisible())
 await p.check('#flowLabels')
 assert(await reserve.isVisible())
 await p.uncheck('#forestToggle')
 assert(!await reserve.isVisible())
 await p.click('#expand')
 await p.click('#layersTab')
 await p.click('#layersTab')
 await p.click('main > details > summary',{position:{x:12,y:6}})
 const methods=await p.innerText('main > details')
 const links=p.locator('a[href]:not([download])')
 assert(await links.count()>0)
 assert.deepEqual(await links.evaluateAll(nodes=>nodes.filter(a=>
  a.target!=='_blank'||!a.relList.contains('noopener')).map(a=>a.href)),[])
 const source=p.locator('main > details a[href]').first()
 const original=p.url()
 await p.context().route('https://**/*',route=>route.fulfill({body:'Source'}))
 const [popup]=await Promise.all([p.waitForEvent('popup'),source.click()])
 assert.equal(popup.url(),await source.getAttribute('href'))
 assert.equal(p.url(),original)
 assert.equal(await p.inputValue('#year'),'2026')
 await popup.close()
 for(const term of ['Table 2-3','MNDWI','11 of 14','Table 2-7','Ndakaini_Dam_Water_Security_2010_2036.ipynb'])assert(methods.includes(term))
 await p.click('#flowDetails summary')
 assert((await p.innerText('.quarterGrid')).includes('56.35%'))
 await p.close()
 }
 }finally{await b.close()}
})()


