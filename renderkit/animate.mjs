import puppeteer from 'puppeteer-core'
import fs from 'node:fs'
import {stripTypeScriptTypes} from 'node:module'
import {fileURLToPath} from 'node:url'
import path from 'node:path'
const out=path.resolve(process.argv[2]),preview=process.argv.includes('--preview')
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const chrome=[process.env.STUDIO_CHROME,'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p=>p&&fs.existsSync(p))
const browser=await puppeteer.launch({headless:true,executablePath:chrome,args:['--disable-background-networking','--disable-sync','--disable-extensions','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
try{
 const p=await browser.newPage()
 p.on('pageerror',e=>console.error(e))
 await p.setOfflineMode(true)
 const read=f=>fs.readFileSync(f,'utf8')
 await p.evaluate(async (core,mod)=>{let url=s=>URL.createObjectURL(new Blob([s],{type:"text/javascript"}));window.T=await import(url(mod.replaceAll("./three.core.js",url(core))))},read("node_modules/three/build/three.core.js"),read("node_modules/three/build/three.module.js"))
 for(const [f,keys] of [['ricks-motion.js','M,camFromKeys,blinkAt,idle,ramp'],['shorts-toon.ts','Pen,INK,shade,mix'],['shorts-lights.ts','LIGHTS']]){
 let src=read('upstream/'+f)
 if(f.endsWith('.ts'))src=stripTypeScriptTypes(src)
 await p.evaluate('(()=>{'+src.replace(/^export /gm,'')+'\nObject.assign(window,{'+keys+'})})()')
 }
 const movie=process.argv.includes('--story')?JSON.parse(read(out+'/movie.json')):null
 if(movie)await p.evaluate(m=>window.movie=m,movie)
 await p.evaluate((words,w)=>{window.words=words;window.W=w},JSON.parse(read(out+'/words.json')),(preview?360:720)*(movie?.wide?16/9:1))
 await p.evaluate('(()=>{'+read(movie?'story.js':'tunnel.js')+'\n})()')
 const frames=movie?(preview?movie.beats.map(b=>Math.floor(24*(b.start+b.end)/2)):Array.from({length:movie.frames},(_,i)=>i)):preview?[0,19,42,67,86,110,133,161,183,199,219,242,258,277,301,327,346,359]:Array.from({length:360},(_,i)=>i)
 const prefix=out+(preview?'/preview':'/frames')
 fs.mkdirSync(prefix,{recursive:true})
 for(const i of frames){
 if(movie&&!preview&&fs.existsSync(prefix+'/'+String(i).padStart(5,'0')+'.jpg'))continue
 let jpg=await p.evaluate(i=>draw(i/24),i)
 fs.writeFileSync(prefix+'/'+String(i).padStart(movie?5:3,'0')+'.jpg',Buffer.from(jpg.split(',')[1],'base64'))
 if(i%48===0)console.log(i,Date.now())
 }
}finally{await browser.close()}
