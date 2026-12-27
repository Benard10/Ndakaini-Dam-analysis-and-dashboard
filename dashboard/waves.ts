import type {Map as GLMap} from 'maplibre-gl'
type Surface={type:string,coordinates:unknown}
export function reservoirWaves(map:GLMap,enabled:HTMLInputElement,water:HTMLInputElement){
 const canvas=document.createElement('canvas')
 canvas.id='ripples'
 canvas.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none'
 canvas.setAttribute('aria-hidden','true')
 map.getContainer().append(canvas)
 const ctx=canvas.getContext('2d')!
 const motion=matchMedia('(prefers-reduced-motion: reduce)')
 enabled.checked=!motion.matches
 let surface:Surface|undefined,mask=new Path2D(),w=0,h=0,x0=0,y0=0,x1=0,y1=0
 let frame=0,last=0,clock=0,origin={x:0,y:0}
 // Repeatable positions keep wave crests fixed to the map during navigation.
 let seed=19
 const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
 const crests=Array.from({length:165},()=>({x:rand()*320,y:rand()*240,
  length:10+rand()*39,phase:rand()*6.28,rate:.75+rand()*.65,strength:.12+rand()*.39}))
 function draw(){
  ctx.clearRect(x0-2,y0-2,x1-x0+4,y1-y0+4)
  ctx.save();ctx.clip(mask,'evenodd')
  const scale=Math.max(.48,Math.min(1.6,2**((map.getZoom()-13.5)*.45)))
  ctx.translate(origin.x,origin.y);ctx.scale(scale,scale)
  const left=(x0-origin.x)/scale,right=(x1-origin.x)/scale
  const top=(y0-origin.y)/scale,bottom=(y1-origin.y)/scale
  ctx.lineCap='round'
  for(let ix=Math.floor((left-60)/320);ix<=Math.floor((right+60)/320);ix++)
   for(let iy=Math.floor((top-16)/240);iy<=Math.floor((bottom+16)/240);iy++)
    for(const c of crests){
     const t=clock*c.rate+c.phase
     const x=ix*320+c.x+6*Math.sin(t*.7),y=iy*240+c.y+3*Math.sin(t)
     if(x<left-55||x>right+4||y<top-10||y>bottom+10)continue
     const glow=(.5+.5*Math.sin(t+x*.018))**2
     const len=c.length*(.48+.52*glow)
     ctx.beginPath();ctx.moveTo(x,y)
     for(let j=1;j<=10;j++){
      const u=j/10
      ctx.lineTo(x+u*len,y-u*len*.11+1.45*(Math.sin(u*7+t)-Math.sin(t))+.55*Math.sin(13*u-t)*Math.sin(Math.PI*u))
     }
     ctx.lineWidth=2.6;ctx.strokeStyle='rgba(0,53,94,.13)';ctx.stroke()
     ctx.lineWidth=.8+.65*glow;ctx.strokeStyle='rgba(190,248,255,'+(.045+c.strength*glow)+')';ctx.stroke()
    }
  ctx.restore()
 }
 function tick(now:number){
  if(now-last>=15){clock=now*.0015;last=now;draw()}
  frame=requestAnimationFrame(tick)
 }
 function project(){
  cancelAnimationFrame(frame)
  w=map.getContainer().clientWidth;h=map.getContainer().clientHeight
  const ratio=Math.min(devicePixelRatio,2)
  if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){
   canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio)
   ctx.setTransform(ratio,0,0,ratio,0,0)
  }
  ctx.clearRect(0,0,w,h)
  enabled.disabled=!water.checked
  if(!surface||!enabled.checked||!water.checked||document.hidden||!w||!h||map.getZoom()<9.4)return
  origin=map.project([36.835,-.817])
  mask=new Path2D();x0=w;y0=h;x1=0;y1=0
  const polys=(surface.type==='Polygon'?[surface.coordinates]:surface.coordinates) as [number,number][][][]
  for(const poly of polys)for(const ring of poly){
   ring.forEach((ll,j)=>{
    const {x,y}=map.project(ll)
    if(j)mask.lineTo(x,y);else mask.moveTo(x,y)
    x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)
   })
   mask.closePath()
  }
  x0=Math.max(0,x0);x1=Math.min(w,x1);y0=Math.max(0,y0);y1=Math.min(h,y1)
  if(x1<=x0||y1<=y0)return
  clock=performance.now()*.0015;draw();last=performance.now();frame=requestAnimationFrame(tick)
 }
 enabled.onchange=project
 water.addEventListener('change',project)
 document.addEventListener('visibilitychange',project)
 map.on('move',project);map.on('resize',project);map.on('load',project)
 map.on('remove',()=>{cancelAnimationFrame(frame);document.removeEventListener('visibilitychange',project)})
 return (shape:Surface)=>{surface=shape;project()}
}
