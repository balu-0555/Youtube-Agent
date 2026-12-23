import functools,math,wave,re,random
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
font=functools.lru_cache(128)(lambda s:ImageFont.truetype('arialbd.ttf',s))
def mix(d,q,rows):
    if q.get('music','Off')=='Off':return 'voice.wav'
    with wave.open(str(d/'voice.wav')) as w:
        audio=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f')/32768
    rate=24000
    step=.375 if q['music']=='Drift' else .30
    bed=np.zeros_like(audio)
    def note(start,dur,hz,level,decay):
        part=bed[int(start*rate):int((start+dur)*rate)]
        t=np.arange(len(part),dtype='f')/rate
        part+=level*np.sin(2*np.pi*hz*t)*np.exp(-t*decay)*np.minimum(t*40,1)*np.minimum(1,np.maximum(0,dur-t)*10)
    for j in range(math.ceil(len(bed)/rate/step)):
        root=[146.83,116.54,174.61,130.81][j//8%4]
        if j%8==0:
            for h in [1,1.5,2]:note(j*step,step*9,root*h,.012,.54)
        if j%8 in (0,3,5,6):note(j*step,1.1,root*[2,3,4,3][j%4],.023,4)
        if q['music']=='Pulse' and j%2==0:note(j*step,.26,62,.04,18)
    for a,b,_ in rows:
        note(a,.45,880,.018,8)
        note(a+.05,.4,1320,.009,9)
    fade=min(rate,len(bed))
    bed[-fade:]*=np.linspace(1,0,fade)
    result=audio*.94+bed
    with wave.open(str(d/'mix.wav'),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','NONE'))
        w.writeframes((np.clip(result,-.99,.99)*32767).astype('<i2').tobytes())
    return 'mix.wav'
@functools.lru_cache(1)
def globe():
    tex=np.asarray(Image.open('lunar.png').convert('L'))
    y,x=np.mgrid[-1:1:520j,-1:1:520j].astype('f')
    z=np.sqrt(np.maximum(0,1-x*x-y*y))
    u=((np.arctan2(x,z)/np.pi+1)*.5*(tex.shape[1]-1)).astype(int)
    v=((np.arcsin(y)/np.pi+.5)*(tex.shape[0]-1)).astype(int)
    albedo=tex[v,u].astype('f')
    albedo*=201/np.percentile(albedo[z>0],80)
    return x,z,albedo,Image.fromarray(np.uint8(z>0)*255)
def moon(im,center,radius,angle):
    x,z,tex,mask=globe()
    light=np.maximum(0,x*math.sin(angle)+z*math.cos(angle))
    shade=(.075+.94*np.power(light,.36))*tex
    disk=Image.fromarray(np.clip(shade,0,255).astype('uint8')).convert('RGB')
    disk.putalpha(mask)
    disk=disk.resize((radius*2,)*2,Image.Resampling.BILINEAR)
    im.paste(disk,(center[0]-radius,center[1]-radius),disk)
def typeset(g,center,text,width,height,size,color='white'):
    for s in range(size,11,-2):
        f=font(s)
        lines=['']
        for word in text.split():
            v=(lines[-1]+' '+word).strip()
            if f.getlength(v)>width:lines.append(word)
            else:lines[-1]=v
        if len(lines)*(s+8)<=height and max(map(f.getlength,lines))<=width:break
    for j,l in enumerate(lines):
        g.text((center[0],center[1]+(j-(len(lines)-1)/2)*(s+8)),l,font=f,anchor='mm',fill=color)
@functools.lru_cache(12)
def photo(key):
    if not re.fullmatch('[a-f0-9]{24}',key):raise ValueError('Invalid image reference')
    with Image.open(Path('visuals')/(key+'.jpg')) as im:return im.convert('RGB')
def sky(w,h):
    im=Image.new('RGB',(w,h),'#070e1c')
    g=ImageDraw.Draw(im)
    rng=random.Random(3)
    for i in range(810):
        x,y=rng.randrange(w),rng.randrange(h)
        g.ellipse((x,y,x+i%3,y+i%3),rng.choice(['#364156','#637491','#19263a']))
    return im
def packaging(d,q):
    lunar=q['theme']=='Lunar'
    story=q['theme']=='Storyboard'
    credits=['Original procedural score and motion graphics • Second Look','Voice • Kokoro']
    if lunar:credits+=['Lunar map • NASA’s Scientific Visualization Studio / Ernie Wright / LRO / LROC / GSFC / Arizona State University','https://svs.gsfc.nasa.gov/4720/','https://science.nasa.gov/moon/moon-phases/']
    for row in q.get('plan',[]):
        if row.get('url'):credits.append(row['url'])
        p=row.get('photo')
        if p and story:credits.append(f"{p['title']} / {p['credit']} / {p['license']} / {p['url']}")
    refs='\n'.join(dict.fromkeys(credits))
    desc=q.get('description','')+'\n\nAI narration.\n'+refs
    for file,s in [('credits',refs),('youtube',q['title']+'\n\n'+desc),('instagram',q['title']+'\n'+desc+'\n#SecondLook #LearnSomethingNew'),('tiktok',q['title']+' #LearnOnTikTok #SecondLook\n'+refs)]:
        (d/(file+'.txt')).write_text(s,encoding='utf8')
    for portrait in [False,True]:
        w,h=(1080,1920) if portrait else (1280,720)
        im=sky(w,h)
        center=(540,630) if portrait else (933,360)
        if story:
            pict=photo(q['plan'][0]['photo']['id'])
            im=ImageOps.fit(pict,(w,h))
            a=np.linspace(0,1,h if portrait else w)
            alpha=np.interp(a,[0,.4,.8,1],[.15,.25,.94,.98] if portrait else [.95,.8,.12,.05])
            mask=Image.fromarray((alpha*255).astype('uint8').reshape((-1,1) if portrait else (1,-1))).resize((w,h))
            im.paste('#060b1b',(0,0,w,h),mask)
        elif q["theme"]=="Traffic":traffic(im,center,278,0)
        elif lunar:moon(im,center,405 if portrait else 300,1.22)
        else:
            g=ImageDraw.Draw(im)
            for j in range(20):
                r=12+j*13
                g.ellipse((center[0]-r,center[1]-r,center[0]+r,center[1]+r),outline='#8774ee',width=4)
        g=ImageDraw.Draw(im)
        x,y=(540,1330) if portrait else (338,375)
        g.text((x,y-(250 if portrait else 225)),'S E C O N D   /   L O O K',font=font(28),fill='#77eed4',anchor='mm')
        typeset(g,(x,y),(q.get('hook') or q['title']).upper(),880 if portrait else 580,440 if portrait else 390,114 if portrait else 92)
        im.save(d/('cover.png' if portrait else 'thumbnail.jpg'),quality=95)
def render(p,q,w,h,chunks,stage):
    vertical=w<h
    bg=sky(w,h)
    center=(w//2-12, round(h*.395)) if vertical else (336,360)
    tx,ty=(w//2-18,round(h*.704)) if vertical else (946,360)
    k=0
    for i,n in enumerate(chunks):
        stage(f'Compositing {i+1} / {len(chunks)}')
        line=q['lines'][i]
        if q['theme']=='Storyboard':
            pic=photo(q['plan'][i]['photo']['id'])
            size=(w,round(h*.61)) if vertical else (w//2,h)
            base=ImageOps.fit(pic,tuple(int(v*1.12) for v in size))
        for j in range(n):
            u=j/n
            smooth=.5-.5*math.cos(u*math.pi)
            im=bg.copy()
            g=ImageDraw.Draw(im)
            if q['theme']=='Traffic':
                traffic(im,center,233,k/24)
            elif q['theme']=='Storyboard':
                scale=1+.1*(1-smooth if i%2 else smooth)
                sw,sh=[int(v*scale) for v in size]
                x,y=(base.width-sw)//2,(base.height-sh)//2
                im.paste(base.crop((x,y,x+sw,y+sh)).resize(size),(0,0))
            else:
                low=line.lower()
                a,b=2.65,.15
                if 'orbit' in low or 'angle' in low:a,b=2.75,1.57
                elif 'quarter' in low or 'half' in low:a=b=math.pi/2
                elif 'full' in low and 'crescent' not in low:a,b=.75,0
                elif 'new moon' in low:a,b=2.75,math.pi
                elif 'crescent' in low and 'full' not in low:a=b=2.5
                elif i==len(chunks)-1:a,b=0,-2.7
                radius=int(min(w,h)*(.319+.026*smooth))
                moon(im,center,radius,a+(b-a)*smooth)
                if 'sun' in low and 'half' in low:
                    for dy in range(-120,121,60):
                        x=center[0]+radius+15
                        y=center[1]+dy
                        g.line((x,y,x+48,y),fill='#ffcf85',width=3)
                        g.polygon([(x,y),(x+10,y-6),(x+10,y+6)],'#ffcf85')
            if vertical:
                g.rectangle((0,0,w,115),fill='#070e1c')
            g.text((tx,83 if vertical else 85),f'S E C O N D   L O O K     /     {i+1:02}',font=font(19),fill='#76dfcb',anchor='mm')
            typeset(g,(tx,ty),line,550 if vertical else 530,275 if vertical else 400,48)
            y=h-185 if vertical else h-85
            x=tx-260
            g.rounded_rectangle((x,y,x+520,y+5),2,'#293850')
            g.rectangle((x,y,x+520*(k+1)/sum(chunks),y+5),fill='#76dfcb')
            p.stdin.write(im.tobytes())
            k+=1
    p.stdin.close()
    if p.wait():raise RuntimeError('Video encoding failed')

def traffic(im,c,r,t):
    g=ImageDraw.Draw(im)
    def pt(a,rad):return (c[0]+rad*math.cos(a),c[1]+rad*math.sin(a))
    def ring(rad,color,width):
        g.ellipse((c[0]-rad,c[1]-rad,c[0]+rad,c[1]+rad),outline=color,width=width)
    ring(r+29,'#344055',59)
    ring(r+30,'#6c7989',2)
    ring(r-29,'#6c7989',2)
    for i in range(72):
        angle=i*math.tau/72
        g.line((pt(angle,r-21),pt(angle+.035,r-21)),fill='#9ba3ad',width=2)
    # A periodic vehicle trajectory with positive speed and a backwards compression wave.
    for i in range(22):
        phase=i*math.tau/22+.85*t
        a=phase-.34*t-.55*math.sin(phase)
        def loc(u,v):
            x,y=pt(a,r+v)
            return (x-u*math.sin(a),y+u*math.cos(a))
        def rect(u,v,w,h,col):
            g.polygon([loc(u+dx*w,v+dy*h) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]],col)
        rect(0,0,12,8,'#ffca50' if i==12 else '#cad5e9')
        rect(4,0,3,6,'#273347')
        if math.cos(phase)>.66:
            for side in (-5,5):rect(-11,side,3,3,'#ff3b4c')
    for rad,a,sign,col in [(r-57,.51*t,1,'#ffca50'),(r+54,-.34*t,-1,'#ff606b')]:
        g.line([pt(a-sign*j*.012,rad) for j in range(56)],col,width=6)
        g.polygon([pt(a,rad),pt(a-sign*.085,rad-10),pt(a-sign*.085,rad+10)],col)
    g.text(c,'CARS',font=font(27),fill='#ffca50',anchor='mb')
    g.text((c[0],c[1]+12),'SLOWDOWN',font=font(23),fill='#ff606b',anchor='mt')
