const {PI,sin,cos,abs,max,min}=Math,H=W*16/9,canvas=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
const ren=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
ren.setSize(W,H);const out=canvas(W,H),ctx=out.getContext('2d'),cam=new T.PerspectiveCamera(51,9/16,.05,60)
const gold='#ffba36',iv='#fff3d6',orange='#ff6123',navy='#174075',skin='#ffca86',red='#df3f2b',brown='#692e25'
const smooth=(t,a,b)=>M.smooth((t-a)/(b-a))
function text(c,s,x,y,size,col=INK){c.fillStyle=col;c.font='1000 '+size+'px Arial Black, Arial';c.textAlign='center';c.fillText(s,x,y)}
function plan(g){
 let p=new Pen(g);p.ol=6
 p.poly([[-150,-98],[-50,-82],[52,-98],[150,-80],[150,95],[52,80],[-50,97],[-150,80]],'#ffe9a7')
 for(let x of [-50,52])p.line([[x,-80],[x,80]],'#d5ab68',4,false)
 g.strokeStyle='#866b4c';g.lineWidth=4
 for(let x of [-128,-76,-24,28,80])for(let y of [-58,14])g.strokeRect(x,y,42,40)
 p.line([[-90,33],[-90,-4],[0,-4],[0,-43],[94,-43]],red,7,false)
 p.ell(-90,33,10,10,navy,2)
 for(let s of [-1,1])p.line([[94+s*14,-60],[94-s*14,-26]],red,9,false)
 text(g,'N',101,76,23);p.poly([[101,9],[82,47],[101,39],[120,47]],INK,0)
}
function actor(g,t,boss,phase){
 g.clearRect(0,0,840,880);g.save();g.translate(420,0)
 const p=new Pen(g);p.ol=8
 const e=(x,y,a,b,c,l=7)=>p.ell(x,y,a,b,c,l),line=(v,c,w)=>p.line(v,c,w),poly=(v,c)=>p.poly(v,c)
 const f=t*30,beat=idle(f,boss?3:5),dig=phase==='dig',read=phase==='map',up=phase==='rise',shock=t>10.96&&!boss
 let swing=sin(t*PI*3.6),lean=dig?17*swing:4*sin(5*t),bob=beat.bob*900+lean
 let suit=boss?navy:orange
 for(let s of [-1,1]){
 line([[s*58,622],[s*101,700],[s*115,786]],suit,69);e(s*126,798,69,31,INK)
 e(s*135,788,44,10,'#51435a',0)
 }
 g.translate(0,bob)
 poly([[-87,461],[-132,629],[-95,679],[92,679],[132,625],[87,461]],suit)
 poly([[-78,479],[0,555],[80,479]],iv)
 p.line([[-106,631],[106,631]],INK,27,false)
 if(boss){
 poly([[-25,518],[0,498],[25,518],[11,542],[25,599],[0,618],[-25,599],[-11,542]],INK)
 e(67,564,19,23,gold,4)
 }else{
 g.fillStyle=iv;g.fillRect(-50,555,100,43);text(g,'071',0,588,35)
 }
 const hands=[]
 for(let s of [-1,1]){
 let x=s*154,y=633
 if(dig){x=s<0?-144:194+42*swing;y=s<0?625:525+100*swing+86*max(0,swing)*(1-smooth(t,1.42,1.96))}
 if(read){x=s*156;y=568}
 if(up){x=s*183;y=132+20*cos(t*9)}
 if(phase==='free'){x=s*(267-120*smooth(t,10.94,11.3));y=315+300*smooth(t,10.94,11.3)+17*sin(t*13)}
 if(boss){x=s*161;y=s<0?591:446+10*sin(t*6)}
 line([[s*91,507],[s*160,555+(y-565)*.52],[x,y]],suit,54)
 hands.push([x,y])
 }
 g.save();g.translate(dig?lean:0,326+(read?25:0));g.rotate((dig?.08*swing:0)+beat.headTilt*.019+(shock?.12:0))
 const face=boss?-24:shock?39:dig?22:0
 for(let s of [-1,1])e(162*s,34,32,38,skin)
 e(0,0,173,167,boss?'#e59452':skin,9)
 e(-8,-12,159,152,boss?'#ffb269':'#ffda9c',0)
 for(let s of [-1,1]){
 let x=face+s*60,y=read?21:-3
 e(x,60,29,11,'#f59462',0)
 let blink=blinkAt(Math.floor(f),boss?3:7)
 if(blink===1||phase==='free'&&!shock&&t<10.75){p.arc(x,y,27,14,180,360,9);continue}
 let h=(shock?56:boss?32:46)*(1-blink)
 e(x,y,39,h,'white',6)
 e(x+(boss?-10:shock?13:dig?11:0),y+(read?12:shock?-15:boss?8:0),shock?8:15,min(22,h-2),INK,1)
 e(x+(boss?-15:shock?10:dig?6:-5),y-6,4,5,'white',0)
 let a=shock?-77:boss?-47:-59
 p.stroke([[x-31*s,a+(dig?14:0)],[x+20*s,a-9]],11)
 }
 e(face,39,18,12,'#f49351',4)
 if(boss){for(let s of [-1,1])e(face+s*37,68,49,20,'#58312a',5)}
 let speak=boss?t>10.99&&t<12.63:t>9.94&&t<10.69
 let mouth=boss?105:87
 if(shock||speak||phase==='free'||boss){
 let h=speak?12+abs(sin(t*17))*20:shock?18:boss?3:22
 e(face,mouth,shock?14:boss?26:42,h,INK,4)
 if(h>16)e(face,mouth+h*.49,shock?7:boss?14:22,h*.32,'#ff7081',0)
 }else p.stroke([[face-24,90],[face+7,90],[face+31,80]],8)
 if(boss){
 poly([[-162,-93],[-207,-178],[-144,-219],[147,-219],[204,-177],[156,-93]],navy)
 line([[-154,-107],[154,-107]],gold,20);e(-17,-84,172,19,INK)
 e(0,-150,35,40,gold);text(g,'★',0,-138,40)
 }else{
 e(0,-137,156,82,orange);e(0,-202,44,18,orange)
 for(let x=-100;x<=100;x+=40)p.stroke([[x,-186+x*x*.003],[x*1.21,-129]],5,'#bf421d')
 line([[-151,-113],[-65,-124],[65,-124],[151,-113]],orange,45)
 }
 g.restore()
 if(read){g.save();g.translate(0,570);g.rotate(PI*(1-smooth(t,13.54,14.34))+.06*sin(6*t));plan(g);g.restore()}
 for(let [x,y] of hands){
 if(dig&&x>0){
 g.save();g.translate(x,y);g.rotate(.25-.55*swing+2.98*(.5+.5*swing)*(1-smooth(t,1.42,1.96)))
 line([[0,72],[0,-118]],'#d9f5ff',20);e(0,-150,44,66,'#bfd2e3');e(0,-150,32,51,'#7797b4',0);e(-11,-168,11,23,'white',0);g.restore()
 }
 if(boss&&x>0){
 e(x+70,y,29,32,iv);e(x+70,y,13,19,navy,4);poly([[x-45,y-47],[x+63,y-47],[x+52,y+51],[x-34,y+51]],iv);e(x+9,y-45,54,12,brown,5)
 }
 e(x,y,35,35,boss?'#ffb269':skin);e(x-18,y-17,18,13,boss?'#ffb269':skin,4)
 }
 g.restore()
}

let seed=904,rnd=()=>((seed=seed*16807%2147483647)/2147483647)
const geometry=new T.BoxGeometry(),edges=new T.EdgesGeometry(geometry),edge=new T.LineBasicMaterial({color:INK})
function put(s,m,x,y,z){m.position.set(x,y,z);s.add(m);return m}
function box(s,x,y,z,w,h,d,c,ink=true){
 let m=put(s,new T.Mesh(geometry,new T.MeshLambertMaterial({color:c})),x,y,z);m.scale.set(w,h,d)
 if(ink)m.add(new T.LineSegments(edges,edge));return m
}
function board(s,x,y,z,w,h,a,b){
 const c=canvas(a,b),g=c.getContext('2d'),tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.generateMipmaps=false;tex.minFilter=T.LinearFilter
 const m=put(s,new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false,side:T.DoubleSide})),x,y,z)
 return {m,g,tex}
}
function room(col,day){
 const s=new T.Scene();s.background=new T.Color(col);s.fog=new T.Fog(col,7,16)
 const L=LIGHTS[day?'golden':'day']
 s.add(new T.HemisphereLight(L.sky,L.ground,1.46))
 put(s,new T.DirectionalLight(L.sunCol,day?2.0:1.2),4,6,4)
 return s
}
const soil=room('#25152a',false),office=room('#f8b262',true)
const fel=board(soil,0,2.2,0,4.2,4.4,840,880),warden=board(office,1,3.15,-2.1,4.7,4.93,840,880)
const lantern=put(soil,new T.PointLight(0xff9c34,12,6),-1.45,1.35,.3)
for(let j=0;j<10;j++)for(let i=-4;i<=4;i++){
 const m=box(soil,i*1.29+(j%2)*.64,j*.66,-2.52+rnd()*.24,1.29,.67,.48,mix('#442439','#93523b',rnd()))
 m.rotation.z=(rnd()-.5)*.058
}
box(soil,0,-.21,0,10,.4,8,'#925334')
for(let z of [-1.5,1.2]){
 for(let s of [-1,1]){
 box(soil,2.22*s,2.3,z,.36,4.8,.39,'#784332').rotation.z=s*.045
 box(soil,1.83*s,4.29,z,.27,1.4,.32,'#b36940').rotation.z=-s*.77
 for(let j of [1,3.3])box(soil,2.2*s,j,z,.45,.31,.45,'#384556')
 }
 box(soil,0,4.79,z,5.6,.43,.48,'#b46941')
}
for(let i=0;i<100;i++){
 let x=(rnd()-.5)*6,z=rnd()*3-1.6,b=.05+rnd()*.21
 box(soil,x,b*.25,z,b*1.45,b,b,'#ac6540',false).rotation.y=rnd()*3
}
box(soil,-1.46,.64,.04,.45,.64,.46,iv).material=new T.MeshBasicMaterial({color:'#fff176'})
for(let y of [.3,1])box(soil,-1.46,y,.04,.58,.15,.59,'#26253b')
for(let i of [-1,1])box(soil,-1.46+i*.23,.62,.29,.044,.68,.06,'#333544')
const chips=Array.from({length:24},()=>box(soil,0,0,.6,.096,.094,.105,rnd()>.5?'#e29953':'#844330'))
const roof=[]
for(let i=-4;i<=4;i++)roof.push(box(soil,i*.72,5.23,0,.71,.32,4.4,'#d89758'))
const shine=put(soil,new T.PointLight(0xfff6cd,0,6),0,4,0)
for(let j=-5;j<10;j++){
 let z=j*.47
 if(abs(z)<1.18){for(let s of [-1,1])box(office,s*3.52-.65,-.12,z,4.66,.24,.46,j%2?'#bb7145':'#cf8854')}
 else box(office,0,-.12,z,14,.24,.46,j%2?'#bb7145':'#cf8854')
}
box(office,-.65,-1.1,0,2.46,.1,2.48,'#1b0e26')
const flap=put(office,new T.Group(),-1.845,0,0)
for(let i=-2;i<=2;i++)box(flap,1.2,.01,i*.47,2.4,.13,.46,i%2?'#c37a4a':'#e6985b')
box(office,0,3,-5.3,16,10,.25,'#28828a')
for(let i=-6;i<=6;i++)box(office,i,1,-5,.92,2.7,.24,'#215062')
box(office,0,2.35,-4.9,15,.16,.34,'#ebad5f')
for(let x of [-2.6,3.2]){
 box(office,x,4.82,-4.95,2.85,4,.31,brown)
 box(office,x,4.82,-4.7,2.55,3.7,.12,iv).material=new T.MeshBasicMaterial({color:'#fff2b0'})
 for(let i=-1;i<2;i++)box(office,x+i*.69,4.82,-4.55,.075,3.76,.12,INK)
 box(office,x,5.1,-4.55,2.6,.1,.1,brown)
 box(office,x,2.9,-4.6,3,.18,.7,'#b36a44')
}
box(office,1,1,-1.87,4.4,2,.93,brown)
box(office,1,2,-1.83,4.77,.22,1.12,'#b5653e')
box(office,1,1.3,-1.37,4.04,.9,.08,'#984934')
box(office,1,1.48,-1.27,2.41,.59,.09,gold)
const sign=board(office,1,1.48,-1.21,2.38,.57,500,120);text(sign.g,'WARDEN',250,89,85)
for(let i=0;i<7;i++)box(office,-.81+i*.025,2.14+i*.065,-1.7,.77,.065,.65,iv).rotation.y=i*.08
const clock=board(office,.3,5.65,-4.64,1.9,1.9,400,400)
let cp=new Pen(clock.g);cp.ell(200,200,174,174,iv,19)
for(let i=0;i<12;i++)cp.dot(200+140*sin(i*PI/6),200+140*cos(i*PI/6),10)
cp.line([[200,85],[200,200],[110,200]],INK,16,false)
const keys=a=>a.map(([f,x,y,z,u,v,w,fov,ease])=>({f,pos:[x,y,z],look:[u,v,w],fov,ease}))
const underground=keys([
 [0,-1.2,1.65,4.8,.22,2.05,0,51],[1.49,.87,2.25,6.55,.18,2.25,0,47],
 [2.15,1.15,2.28,3.35,.98,2.09,0,42,'easeOut'],[2.86,.88,2.2,3.08,1,2.12,0,41],
 [3.45,-.56,2.3,5.45,0,2.42,0,46],[4.24,.22,1.92,3.45,0,1.62,0,52],
 [5.02,.1,1.55,2.86,0,1.51,0,53],[5.97,-.62,2.74,4.46,0,2.63,0,46],
 [6.49,-.77,2.55,4.22,0,2.65,0,46],[7.45,1.1,1.45,6.3,0,2.97,0,49],
 [8.62,-.46,2.66,4.71,0,4,0,52],[9.11,0,4,3.4,0,5.02,0,56]])
const upstairs=keys([[9,0,4.4,4,-.65,0,0,53],[9.72,-.99,1.6,4.65,-.65,1.32,0,53],[10.28,-.62,1.44,3.84,-.65,1.39,0,47],[10.87,-.64,1.48,3.5,-.65,1.42,0,48],
 [11.47,1.3,3.08,5.3,.89,3.04,-1.8,42,'easeOut'],[12.24,.68,3.31,4.25,1,3.56,-2,42],
 [12.95,.36,3.48,8.2,.01,2.04,-.75,43],[13.5,-.66,1.64,4.5,-.65,1.35,0,48],[15,-.31,1.38,4,-.65,1.22,0,48]])

const cut=9.06
window.draw=t=>{
 const top=t>=cut,scene=top?office:soil
 const m=camFromKeys(top?upstairs:underground,t,{creep:0})
 cam.position.set(...m.pos);cam.lookAt(...m.look);cam.fov=m.fov;cam.updateProjectionMatrix()
 const phase=t<3.16?'dig':t<6.72?'map':t<cut?'rise':t<13.14?'free':'map'
 if(top){office.add(fel.m);warden.m.visible=t>10.97;actor(warden.g,t,true,'guard');warden.tex.needsUpdate=true}
 let rise=smooth(t,7.78,9.05)
 fel.m.position.set(top?-.65:0,top?-2.22+3.07*M.back(ramp(t,9.14,10.05),.64):2.2+rise*1.31,0)
 fel.m.rotation.y=top?-.02:0
 actor(fel.g,t,false,phase);fel.tex.needsUpdate=true
 flap.rotation.z=1.87*M.back(ramp(t,9.05,9.62))
 roof.forEach((b,i)=>{if(abs(i-4)<2){b.position.y=5.23+rise*1.18;b.rotation.z=.32*rise}})
 lantern.intensity=14+1.1*sin(26*t);shine.intensity=rise*19
 chips.forEach((b,i)=>{
 let v=((t*1.8+.78+i*.011)%1)
 b.visible=t<1.87&&v<.83;b.position.set(1.36-v*(1.3+i*.12),.58+v*(4+i*.15)-v*v*10,.36+i*.013);b.rotation.set(i,v*10,v*13)
 })
 ren.render(scene,cam)
 let g=ctx;g.drawImage(ren.domElement,0,0)
 g.save();g.scale(W/720,W/720)
 const vign=g.createRadialGradient(360,605,238,360,615,774)
 vign.addColorStop(0,'#160d2300');vign.addColorStop(1,'#11061c99');g.fillStyle=vign;g.fillRect(0,0,720,1280)
 if(abs(t-cut)<.17){g.globalAlpha=1-abs(t-cut)/.17;g.fillStyle='#fff3cc';g.fillRect(0,0,720,1280);g.globalAlpha=1}
 const groups=[[0,2],[2,5],[5,7],[7,10],[10,12],[12,16],[16,18],[18,21],[21,24],[24,27],[27,30],[30,31],[31,33],[33,34],[34,37],[37,39]]
 for(const [i,j] of groups){
 if(t<words[i].s-.06||t>=Math.min((words[j]?.s??15.1)-.06,words[j-1].e+.24))continue
 let a=words.slice(i,j),s=a.map(w=>w.w.toUpperCase())
 g.font='1000 58px Arial Black, Arial';g.textAlign='left';g.lineJoin='round'
 let wide=s.reduce((n,v)=>n+g.measureText(v).width+16,-16)
 g.translate(360,t>12.85?1110:1010);let scale=min(1,631/wide)*(.92+.08*M.back(ramp(t,words[i].s-.06,words[i].s+.08)));g.scale(scale,scale)
 let x=-wide/2
 s.forEach((v,k)=>{let hot=t>=a[k].s-.06&&t<(a[k+1]?.s??16)-.06
 g.strokeStyle='#140e1a';g.lineWidth=14;g.strokeText(v,x,4);g.fillStyle=hot?'#ffda38':'white';g.fillText(v,x,0);x+=g.measureText(v).width+16})
 }
 g.restore();return out.toDataURL('image/jpeg',.96)
}


