const {chromium}=require('@playwright/test'),fs=require('fs'),es=require('esbuild')
;(async()=>{
const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
const p=await b.newPage({viewport:{width:1520,height:1060},deviceScaleFactor:2,reducedMotion:'reduce'})
const extra=`
window.captureScene=(name)=>{
 if(map.getLayer('localForest')){map.removeLayer('localForest');map.removeSource('localForest')}
 $('base').value='Plain'
 basinMode=name==='basin'||name==='forest'
 $('catchmentPolygon').checked=basinMode
 $('forestToggle').checked=basinMode
 document.body.classList.toggle('basinMode',basinMode)
 $('streams').checked=$('line').checked=!['low','high'].includes(name)
 layers();fitView();render(name==='low'?31:name==='high'?57:67)
 if(basinMode){
 map.jumpTo({center:basinCenter,zoom:Math.log2(815/20100*78265)})
 }
 if(basinMode){
 map.setPaintProperty('inlets','line-width',3)
 map.setPaintProperty('forestEdge','line-width',3.5)
 map.setPaintProperty('divide','line-width',3.5)
 }
 if(name==='forest'){
 // Preserve the terrain camera and swap only the background and overlays.
 for(const id of ['land','aerial','basin','divide'])map.setLayoutProperty(id,'visibility','none')
 map.on('sourcedata',e=>{if(e.sourceId==='localForest'&&e.isSourceLoaded)window.localReady=true})
 map.addSource('localForest',{type:'image',url:'https://capture.invalid/local.png',coordinates:[[36.61,-.65],[36.95,-.65],[36.95,-.85],[36.61,-.85]]})
 map.addLayer({id:'localForest',type:'raster',source:'localForest',paint:{'raster-fade-duration':0}},'forestFill')
 }
}
`
const js=es.buildSync({stdin:{contents:"import './main';\n"+fs.readFileSync('app.ts','utf8')+extra,loader:'ts',resolveDir:process.cwd()},bundle:true,write:false,minify:true,target:'es2022'}).outputFiles[0].text
const html=fs.readFileSync('index.html','utf8').replace('/*THEME*/',()=>fs.readFileSync('theme.css','utf8')).replace('/*LIB*/',()=>fs.readFileSync('node_modules/maplibre-gl/dist/maplibre-gl.css','utf8')).replace('/*APP*/',()=>js.replace(/<\/script/gi,'<\\/script'))
await p.route('https://capture.invalid/',r=>r.fulfill({contentType:'text/html',body:html}))
await p.route('https://tiles.openfreemap.org/**',r=>r.abort())
await p.route('https://capture.invalid/local.png',r=>r.fulfill({contentType:'image/png',path:'../Data/Inputs/Imagery/catchment-display.png'}))
await p.goto('https://capture.invalid/')
await p.click('#analysisMode')
await p.addStyleTag({content:'#layersTab,.mapkey,.maplibregl-control-container,.ofmCredit{visibility:hidden!important}'})
await p.waitForTimeout(3000)
await p.addStyleTag({content:'body.basinMode .mapcard{position:fixed;inset:0 auto auto 0;display:block!important;width:1482px;height:817px;z-index:12}body.basinMode #map{width:1480px;height:815px}.basinMode .reserveLabel{font-size:24px;padding:8px 14px}.basinMode .flowNames g>*{transform:scale(1.5)}'})
for(const name of ['dam','forest','basin','low','high']){
 if(process.argv.length>2&&!process.argv.slice(2).includes(name))continue
 await p.evaluate(n=>window.captureScene(n),name)
 if(name==='forest')await p.waitForFunction(()=>document.querySelector('#map')&&window.localReady,null,{timeout:60000})
 await p.waitForTimeout(3500)
 const box=await p.locator('#map').boundingBox()
 const clip={x:Math.round(box.x),y:Math.round(box.y),width:Math.round(box.width),height:Math.round(box.height)}
 await p.screenshot({clip,path:'story-'+name+'.jpg',quality:96,timeout:45000})
 console.log(name)
}
}finally{await b.close()}
})()
