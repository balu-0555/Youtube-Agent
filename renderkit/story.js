const {PI,sin,cos,abs,max,min}=Math,H=movie.wide?W*9/16:W*16/9,canvas=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
const ren=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
ren.setSize(W,H);const out=canvas(W,H),ctx=out.getContext('2d'),cam=new T.PerspectiveCamera(51,9/16,.05,60)
const gold='#ffba36',iv='#fff3d6',orange='#ff6123',navy='#174075',skin='#ffca86',red='#df3f2b',brown='#692e25'
const smooth=(t,a,b)=>M.smooth((t-a)/(b-a))
function text(c,s,x,y,size,col=INK){c.fillStyle=col;c.font='1000 '+size+'px Arial Black, Arial';c.textAlign='center';c.fillText(s,x,y)}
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
 const s=new T.Scene();s.background=new T.Color(col);s.fog=new T.Fog(col,11.4,24)
 const L=LIGHTS[day?'golden':'day']
 s.add(new T.HemisphereLight(L.sky,L.ground,1.46))
 put(s,new T.DirectionalLight(L.sunCol,day?2.0:1.2),4,6,4)
 return s
}

cam.aspect=W/H
const suspense=/suspense|thriller|horror|mystery|crime/i.test(movie.genre||'')
const clamp=x=>max(0,min(1,x)),lerp=(a,b,u)=>a+(b-a)*u
function icon(g,id,x,y,r,t,label){
 if(!id)return
 g.save();g.translate(x,y);g.scale(r/50,r/50)
 const p=new Pen(g);p.ol=5
 const el=(x,y,r,c)=>p.ell(x,y,r,r,c),rect=(w,h,c)=>p.poly([[-w,-h],[w,-h],[w,h],[-w,h]],c)
 if(id==='ball'){el(0,0,48,'#ef3433');p.arc(-50,0,38,45,-68,68,4,iv);p.arc(50,0,38,45,112,248,4,iv);p.dot(-13,-27,9,'#ffa373')}
 else if(id==='coin'){el(0,0,47,gold);p.ell(0,0,36,36,'#ffe058',2);text(g,'1',0,23,63,'#ab5716');p.dot(26,-30,6,iv)}
 else if(id==='clock'||id==='watch'){if(id==='watch')rect(17,82,brown);el(0,0,51,gold);el(0,0,43,iv);for(let a=0;a<12;a++)p.dot(35*cos(a*PI/6),35*sin(a*PI/6),2.7);p.stroke([[0,-21],[0,0],[26,6]],5);p.stroke([[0,0],[32*sin(t),-32*cos(t)]],2,red)}
 else if(id==='closed'||id==='sign'){rect(106,42,INK);rect(102,38,id==='sign'?'#00675c':red);text(g,id==='sign'?(label||'OPEN'):'CLOSED',0,13,36,iv)}
 else if(id==='key'){p.line([[0,-15],[0,49],[22,49]],gold,13);el(0,-24,21,gold)}
 else if(id==='phone'){rect(33,55,INK);rect(28,45,'#4de4ee');text(g,'☎',0,13,40)}
 else if(id==='letter'){rect(67,41,iv);p.stroke([[-65,-39],[0,9],[65,-39]],4);el(0,8,10,red)}
 else if(id==='book'){rect(43,54,'#00675c');rect(34,43,gold);rect(31,40,'#00675c');text(g,'★',0,11,30,gold)}
 else if(id==='gift'){rect(48,44,red);rect(9,44,gold);rect(48,8,gold)}
 else text(g,id==='heart'?'♥':id==='gem'?'♦':'★',0,32,100,id==='heart'?red:gold)
 g.restore()
}
const worlds={}
function make(place){
 const ext=['street','door','park'].includes(place),park=place==='park',s=room(park?'#ffd291':ext?'#82b1ca':'#712e35',true)
 const b=(...a)=>box(s,...a)
 for(let j=-7;j<6;j++)b(0,-.18,j*.87,21,.35,.864,park?j%2?'#83b851':'#9ac159':ext?j%2?'#557089':'#607994':j%2?'#b56540':'#c77d49',false)
 let clocks=[]
 const counter=put(s,new T.Group(),0,0,.73)
 box(counter,0,.32,0,8,.82,.35,'#713124')
 box(counter,0,.77,0,8,.15,.65,'#d17d41')
 box(counter,0,.6,.2,8,.05,.03,gold)
 if(!ext||place==='door'){
 b(0,3,-4.9,21,11,.3,ext?'#234761':'#237073')
 for(let i=-6;i<=6;i++){b(i*1.5,1,-4.59,1.45,2.4,.22,brown);b(i*1.5,1,-4.42,1.21,1.94,.12,'#aa5436')}
 b(0,2.19,-4.33,20,.14,.46,gold)
 for(let i=-3;i<=3;i++){
 const x=i*2.6
 if(i%3==0){
 b(x,4.6,-4.54,2.48,4,.24,brown)
 b(x,4.6,-4.3,2.11,3.68,.13,iv).material=new T.MeshBasicMaterial({color:ext?'#ffbd61':'#ffe8ab'})
 for(let k of [-1,0,1])b(x+.76*k,4.6,-4.15,.08,3.67,.11,brown)
 b(x,4.7,-4.11,2.22,.09,.13,brown)
 }else{
 for(let j=0;j<2;j++){
 let y=3.43+2.15*j
 b(x,y-1,-4.04,2.47,.16,.84,'#79382c')
 if(movie.clocks){let a=board(s,x,y,-3.93,1.9,1.9,220,220);clocks.push(a)}
 else for(let k=0;k<6;k++){let h=.6+rnd()*.88;b(x-1+.4*k,y-.9+h/2,-4.05,.35,h,.57,mix(red,navy,rnd()))}
 }
 }
 }
 }else{
 for(let i=-6;i<=6;i++){
 let x=2.4*i,h=2+rnd()*5
 b(x,h/2,-9,2.36,h,1,mix('#384172','#c79180',rnd()),false)
 for(let j=1;j<h;j+=1.3)for(let l of [-.53,.53])b(x+l,j,-8.46,.48,.68,.09,iv,false)
 if(i%2==0){b(x,2,-5,.38,4,.39,brown)
 for(let k=0;k<5;k++){let a=put(s,new T.Mesh(new T.IcosahedronGeometry(1.57,0),new T.MeshLambertMaterial({color:park?['#ea6828','#ffb833','#ed7c26'][k%3]:'#196568'})),x+cos(k*1.3),4+sin(k*1.3),-5+rnd());a.rotation.z=k}}
 }
 for(let i=-4;i<5;i++)b(i*.98,1,-3.72,.15,1.83,.14,'#192e40')
 b(0,1.8,-3.72,15,.15,.19,'#192e40')
 for(let y of [.65,1.06,1.44])b(1.6,y,-2.4,3.7,.29,y===.65?.85:.16,'#dc793c')
 for(let x of [.18,3])b(x,.78,-2.41,.14,1.55,.2,INK)
 }
 let door=put(s,new T.Group(),1.66,0,-1.2)
 box(door,-1.21,2.25,0,2.42,4.5,.22,'#086253')
 box(door,-1.21,2.92,.13,2.04,2.59,.08,'#e49a52')
 box(door,-2.1,1.93,.22,.21,.2,.24,gold)
 return {s,clocks,door,counter}
}
const cast=movie.names.map(()=>board(new T.Group(),0,0,0,4.2,4.4,840,880))
const shadows=cast.map(()=>{let o=new T.Mesh(new T.CircleGeometry(1,26),new T.MeshBasicMaterial({color:INK,transparent:true,opacity:.36}));o.rotation.x=-PI/2;o.scale.set(.99,.39,1);return o})
function person(g,t,u,a,id,speaking,item,side){
 g.clearRect(0,0,840,880);g.save();g.translate(420,0);g.scale(side,1)
 const girl=movie.female[id],adult=id!==0||/man|woman|dad|mom|guard|maker/.test(movie.names[id]),p=new Pen(g);p.ol=8
 let skinTone=girl?'#ffca91':'#f4b174',hair=girl?'#572430':'#492537',coat=[gold,'#118d93',red,navy][id%4]
 const e=(x,y,w,h,c,l=7)=>p.ell(x,y,w,h,c,l),L=(v,c,w)=>p.line(v,c,w),G=(v,c)=>p.poly(v,c)
 let moving=['run','walk'].includes(a),stride=moving?sin(t*(a==='run'?17:10)):0,happy=['laugh','catch','jump'].includes(a),reach=['hold','give','drop','look','grab','catch','throw','knock','point'].includes(a)
 let v=idle(t*30,id+2),bob=sin(t*5+id)*6-abs(stride)*40-(a==='laugh'?22*abs(sin(t*14)):0)
 for(let s of [-1,1]){
 let x=s*(78+stride*78),y=798-max(0,s*stride)*73
 L([[s*63,629+bob],[x+12,710+bob],[x,y]],navy,58)
 e(x+15,y,63,31,brown);e(x+29,y-8,32,8,'#bb664d',0)}
 g.translate(0,bob)
 G([[-88,447],[87,447],[132,662],[-131,662]],coat)
 if(adult){G([[-64,470],[53,470],[79,541],[99,668],[-100,668],[-79,541]],'#914430');L([[-62,571],[59,571]],'#ea9151',12)}
 else{L([[-79,477],[86,477]],red,45);L([[-57,482],[-74,572]],red,33)}
 for(let i=0;i<3;i++)e(14,542+i*43,7,7,iv,3)
 let hands=[]
 for(let s of [-1,1]){
 let x=s*159-64*s*stride,y=616+21*sin(t*5+s)+stride*62*s
 if(s===1){
 if(reach){x=179+74*sin(PI*u);y=508-73*sin(PI*u)}
 if(a==='point'||a==='talk'){x=220+26*sin(t*6);y=437+44*sin(t*7)}
 if(a==='knock'){x=240+42*cos(t*17);y=421}
 if(a==='grab'){x=204;y=675-220*smooth(u,.25,.73)}
 if(a==='throw'){x=189+93*sin(PI*u);y=341+145*u}
 if(a==='catch'){x=214-80*smooth(u,.52,.85);y=435+70*u}
 }
 if(happy&&a!=='catch'){x=s*234;y=376+30*sin(t*10)}
 L([[s*89,506],[(s*195+x)*.5,y*.5+284],[x,y]],coat,50)
 hands.push([x,y])}
 g.save();g.translate(stride*13,307+12*sin(t*3));g.rotate(v.tilt*.043+.09*cos(u*PI)+(a==='look'?.16:0))
 if(girl)for(let s of [-1,1]){e(s*164,48,64,78,hair);e(s*165,16,43,21,red)}
 e(0,0,168,166,skinTone);e(-6,-13,157,148,girl?'#ffdaaf':'#ffc78f',0)
 for(let s of [-1,1])e(s*163,34,28,32,skinTone)
 e(0,-115,173,76,hair);e(-96,-84,87,63,hair,0);e(-137,-50,29,70,hair,0)
 if(girl){L([[-150,-124],[-60,-141],[90,-140],[143,-123]],red,39);e(-92,-158,35,34,iv);e(-58,-162,31,29,iv);e(-73,-157,17,19,gold)}
 else{for(let i=0;i<4;i++)e(-124+i*73,-153-13*sin(i),53,53,hair,0);p.stroke([[-116,-129],[-94,-153],[-61,-160]],9,'#90534b')}
 const blink=blinkAt(Math.floor(t*30),id+3)
 for(let s of [-1,1]){
 let x=17+s*61,y=7
 e(x,64,26,10,'#ed8560',0)
 if(adult)e(x,7,51,51,'#ffe0b1',6)
 if(blink===1||a==='laugh')p.arc(x,7,25,14,180,360,9)
 else{e(x,5,37,43-30*blink,'white',5);e(x+11,5+(reach?12:0),15,20,INK,0);e(x+6,reach?9:-3,5,6,iv,0)}
 p.stroke([[x-21,-52],[x+8,-58-(speaking?10*abs(sin(t*8)):0)],[x+22,-52]],9)
 }
 if(adult)p.stroke([[6,3],[27,3]],6)
 e(19,45,14,9,'#ed925c',3)
 let h=speaking?5+abs(sin(t*17))*23:happy?23:0
 if(h){e(21,95,34,h,INK,4);if(h>14)e(21,95+.52*h,19,.31*h,'#fd7981',0)}
 else if(['look','think','knock'].includes(a))p.stroke([[-2,94],[28,86],[42,89]],7)
 else p.arc(21,81,34,20,5,175,8)
 if(adult&&!girl)for(let s of [-1,1])e(20+s*32,66,39,15,hair,4)
 g.restore()
 for(let [x,y] of hands){e(x,y,34,33,skinTone);e(x-20,y-19,15,13,skinTone,3)}
 if(item){let [x,y]=hands[1];g.scale(side,1);icon(g,item,side*x,y-55,60,t)}
 g.restore()
}


const objects=Array.from({length:12},()=>board(new T.Group(),0,0,0,1,1,324,324))
const screens=Object.fromEntries([...new Set(movie.beats.map(b=>b.place))].map(place=>[place,make(place)]))
let last=null
window.draw=t=>{
 const g=ctx,i=max(0,movie.beats.findLastIndex(b=>b.start<=t+.07)),b=movie.beats[i],{s,door,clocks,counter}=screens[b.place],a=b.action
 let u=clamp((t-b.start+.07)/(b.end-b.start+.07)),v=M.smooth(u),k=b.actor,side=k?-1:1,run=a==='run'||a==='walk',pair=b.shot==='pair',sport=['throw','catch'].includes(a),size=pair?.82:1
 let x=pair?(-1.26-(run?.53*(1-v):0))*side:run?side*(v-.5)*1.85:a==='knock'?-.82:0
 let focus=pair?0:run?x*.52:x,cy=pair?1.89:2.13,dist=pair?10.8:8.76
 if(b.shot==='detail'){cy=2.23-.41*v;dist=7.4-1.82*v;focus+=side*.48}
 if(b.shot==='close'){cy=2.53;dist=6.8-1.22*v;focus+=side*.16}
 if(a==='look'&&b.obj==='coin'){focus=.43;dist=7.65-2.2*v;cy=1.65-.81*v;x=-.45}
 if(b.obj==='sign'){cy=2.26;dist=8.62;focus=.31;x=-.41}
 if(a==='door'||a==='knock'){dist=9.65;cy=2.2}
 if(a==='door')x=-.93
 if(a==='knock'&&k)x=1.02
 if(b.place==='park'&&i===movie.beats.length-1){pair=true;x=-1.22*side;dist=7.8+3.85*v;focus=.42*(1-v);cy=2}
 if(last!==i){for(let o of [...objects,...cast])o.m.removeFromParent();for(let sh of shadows)sh.removeFromParent();last=i}
 counter.visible=b.place==='shop'&&a!=='walk'
 door.visible=b.place==='door';door.rotation.y=b.obj==='closed'?-1.22*(1-v):b.obj==='key'?-1.22*v:0
 for(let [j,c] of clocks.entries()){c.g.clearRect(0,0,220,220);icon(c.g,'clock',110,110,89+j%2*6,t+j*3);c.tex.needsUpdate=true}
 let speaking=b.voice&&movie.caps.some(c=>c[0].a<=t&&c[0].b>=t)
 function show(j,pos,act,dir,item,z,active){
 let r=cast[j],scale=(j===0?.92:1.03)*(pair?.8:1)
 if(!r.m.parent){s.add(r.m);s.add(shadows[j])}
 let jump=act==='jump'||act==='catch'?sin(PI*u)*.35:0
 r.m.position.set(pos,2.2*scale-.12+jump,z);r.m.scale.setScalar(scale);r.m.renderOrder=3
 shadows[j].position.set(pos,.01,z);shadows[j].scale.x=.87*scale
 person(r.g,t,u,act,j,active&&speaking,item,dir);r.tex.needsUpdate=true
 }
 const handheld=!(a==="look"&&b.obj==="coin")&&!sport&&!['sign','closed'].includes(b.obj)&&!['give','drop','walk'].includes(a)&&!(b.obj==='clock'&&['think','talk'].includes(a))
 show(k,x,a,side,handheld?b.obj:'',0,true)
 if(pair)show(b.other,1.26*side,sport?'throw':'listen',-side,'',-.27,false)
 function obj(j,id,X,Y,R,rot=0){
 let r=objects[j];if(!r.m.parent)s.add(r.m)
 r.m.position.set(X,Y,1.13);r.m.renderOrder=5;r.m.scale.setScalar(R*3.1);r.m.rotation.z=rot
 r.g.clearRect(0,0,324,324);icon(r.g,id,162,162,100,t,b.label);r.tex.needsUpdate=true
 }
 if(b.obj==='sign'||b.obj==='closed')obj(0,b.obj,1.05,1.17+.09*sin(6*t),.49,.07*sin(5*t))
 if(a==='drop'||a==='give'){
 for(let j=0;j<(b.count||1);j++){
 let w=M.easeOut(ramp(u,j*.032,.61+j*.032))

 obj(j,b.obj||'coin',a==='give'?lerp(-.85,.6,w)+.23*(j%4):lerp(.62,(j%6-2.5)*.37,w),a==='drop'?lerp(1.94,.99+Math.floor(j/6)*.31,w)+.53*sin(PI*w):1.06+Math.floor(j/4)*.23,.16,w*PI*2)
 }}
 if(a==='look'&&b.obj==='coin')obj(0,'coin',.64,.27,.22+.035*sin(t*8),.41)
 if(sport){
 let w=smooth(u,.1,.89),catching=a==='catch'
 obj(0,b.obj,lerp(-x-side*.58,x+side*(catching?.55:-.87),w),lerp(1.82,catching?1.48:.22,w)+sin(w*PI)*(catching?1.15:1.4),.25,w*8)
 }
 let dir=(i+(b.variant||0))%2?1:-1
 dist*=1-.033*((b.variant||0)%4)
 let pose=camFromKeys([{f:0,pos:[dir*1.62,cy+.25,dist+.35],look:[focus,cy,0],fov:46},{f:1,pos:[-dir*.72,cy+.07,dist-.25],look:[focus,cy,0],fov:43}],u)
 cam.position.set(...pose.pos);cam.lookAt(...pose.look);cam.fov=pose.fov*(movie.wide?.79:1);cam.updateProjectionMatrix()
 ren.render(s,cam);g.drawImage(ren.domElement,0,0)
 g.save();g.scale(W/720,H/1280)
 if(suspense){
 let night=g.createRadialGradient(360,535,90,360,535,710);night.addColorStop(0,'#0f184410');night.addColorStop(1,'#030927c4')
 g.fillStyle=night;g.fillRect(0,0,720,1280)
 if(/peephole/.test(b.text)){g.beginPath();g.rect(0,0,720,1280);g.arc(360,510,341,0,PI*2,true);g.fillStyle='#120f1b';g.fill('evenodd')}
 if(/police/i.test(b.text)&&t>12){g.fillStyle=sin(t*13)>0?'#235fff38':'#fa283542';g.fillRect(0,0,720,1280)}
 }
 let grad=g.createLinearGradient(0,0,0,1280);grad.addColorStop(0,'#160a2640');grad.addColorStop(.6,'#12082900');grad.addColorStop(1,'#170b29ac');g.fillStyle=grad;g.fillRect(0,0,720,1280)
 if(b.rain){g.strokeStyle='#c1edff99';g.lineWidth=2;g.beginPath();for(let j=0;j<98;j++){let X=(j*227+850-t*222%820)%820-40,Y=(j*571+1780*t)%1380-60;g.moveTo(X,Y);g.lineTo(X-6,Y+46)}g.stroke()}
 if(b.place==='park')for(let j=0;j<19;j++){let X=(j*271+t*75)%770,Y=(j*502+t*109)%1390;g.fillStyle=j%2?'#ffc642':'#ff8e25';g.beginPath();g.ellipse(X,Y,8,4,t+j,0,PI*2);g.fill()}
 g.restore()
 let chunk=movie.caps.find(c=>c[0].a<=t&&t<c[0].b)
 if(chunk){
 g.save();g.font='1000 56px Arial Black, Arial';g.lineJoin='round'
 let strings=chunk.map(w=>w.w.toUpperCase()),width=strings.reduce((n,v)=>n+g.measureText(v).width+16,-16)
 let scale=min(H/1280*(movie.wide?1.45:1),W*.89/width)*(.92+.08*M.back(ramp(t,chunk[0].a,chunk[0].a+.11)))
 g.translate(W/2,H*(movie.wide?.9:.814));g.scale(scale,scale)
 let xx=-width/2
 strings.forEach((v,j)=>{let hot=t>=chunk[j].s-.05&&t<(chunk[j+1]?.s??1e6)-.05
 g.strokeStyle='#170f24';g.lineWidth=14;g.strokeText(v,xx,4);g.fillStyle=hot?'#ffde37':'white';g.fillText(v,xx,0);xx+=g.measureText(v).width+16})
 g.restore()}
 return out.toDataURL('image/jpeg',.953)
}

