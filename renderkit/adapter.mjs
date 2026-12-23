import {createCanvas,GlobalFonts,Path2D} from '@napi-rs/canvas'
import {createInterface} from 'node:readline'
import {readFileSync} from 'node:fs'
globalThis.Path2D=Path2D; const style=process.argv[2],base='../vendor/faceless-shorts/styles/'+style+'/example/'
const path=s=>new URL(base+s,import.meta.url)
GlobalFonts.registerFromPath(path('fonts/Inter-Black.otf').pathname.replace(/^\/(.:)/,'$1'),'Inter')
const lib=await import(path('src/core/lib.js'))
let K
if(style==='tall-tale'){
  const js=readFileSync(path('src/core/toon.js'),'utf8').replace("'three'",JSON.stringify(path('vendor/three.module.js').href))
  K=await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'))
}else K=await import(path('src/core/'+(style==='deep-dive'?'look2d':'kit')+'.js'))
const c=createCanvas(720,1280),g=c.getContext('2d')
lib.setCtx(g)
const input=createInterface({input:process.stdin,crlfDelay:Infinity})
for await(const row of input){
 const {i,u,t,line,mode}=JSON.parse(row)
 g.resetTransform();g.clearRect(0,0,720,1280);g.save();g.scale(2/3,2/3)
 const bob=Math.sin(t*4),s=1+.07*u
 g.translate(540,900);g.scale(s,s);g.translate(-540,-900)
 if(style==='inside-out'){
   if(mode==='room')K.room();else K.xray(t)
   if(mode==='heart')K.heart(540,850,2,.5+.5*Math.sin(8*t))
   else if(mode==='stomach')K.stomach(540,870,1.5,bob*.05)
   else K.man({x:540,y:876+bob*7,s:1.26,xray:mode!=='room',eyes:i%2?'wide':'normal',mouth:'smile'})
 }else if(style==='stick-story'){
   const night=/night|dark|power|blackout/i.test(line)
   K[['livingRoom','hallway','kitchen'].includes(mode)?mode:'livingRoom']({night})
   K.person({x:350+330*u,y:1490,h:745,walk:t*6,mood:i%2?'shock':'calm',look:[bob,.15],glow:night})
   K.stepCard(i+1,line.split(/\s+/).slice(0,3).join(' ').toUpperCase().slice(0,18),540,323,.91)
 }else if(style==='paper-atlas'){
   if(mode==='harbor')K.harbor(t,250+500*u)
   else K.map({route:u,highlight:i%3,labels:[['A',420,640],['B',720,1040]]})
   const yr=line.match(/\b[12]\d{3}\b/)?.[0]
   K.ribbon(yr||'CHAPTER '+(i+1),540,263,.83,75)
 }else if(style==='night-file'){
   K[mode]({light:.92+.07*bob})
   if(mode==='caseWall')K.caseFile(540,900,1.05,'FILE '+String(i+1).padStart(2,'0'),u)
   if(mode==='corridor')K.clock(540,690,.65,11,Math.floor(57+u*2))
 }else if(style==='tall-tale'){
   g.translate(245+100*Math.sin(t*.84),410);g.scale(.89,.89)
   K.drawToon(g,{body:'#e46842',hat:'beanie',pattern:'stripes',extra:['freckles']},{mood:['shock','happy','sly'][i%3],look:[bob,0],talk:Math.abs(Math.sin(t*11)),legs:'walk',phase:t*7,armR:[86+bob*19,46]})
 }else if(style==='deep-dive'){
   K.caption([{txt:mode.toUpperCase(),hi:true}],540,318,.45)
 }
 g.restore()
 const bytes=c.data()
 if(!process.stdout.write(bytes))await new Promise(ok=>process.stdout.once('drain',ok))
}

