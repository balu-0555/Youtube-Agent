from motion import *
import performance as perf
import video_shots as clips
from collections import defaultdict
from PIL import ImageChops
from scipy.signal import butter,sosfilt
from math import sin,cos,pi
import bisect,zipfile
ff=imageio_ffmpeg.get_ffmpeg_exe()
ink='#091121';white='#fff9e8';gold='#ffbc52';aqua='#71eee1'
@functools.lru_cache(100)
def font(style,size,small=False):
    return ImageFont.truetype('consolab.ttf' if small else str(repo/style/'example/fonts/Inter-Black.otf'),size)
def txt(g,pt,s,f,c=white,anchor='mm',sw=0):
    g.text(pt,s,font=f,anchor=anchor,fill=c,stroke_width=sw,stroke_fill=ink)
def card(g,x,y,text,style,size=22,color=gold):
    f=font(style,size,True);w=f.getlength(text)/2+17
    g.rounded_rectangle((x-w,y-size*.88,x+w,y+size*.88),6,ink)
    txt(g,(x,y),text,f,color)
def subtitles(im,style,words,t,vert):
    if not words:return
    w,h=im.size
    if style=='tall-tale':words=[next((a for a in words if a['s']<=t<a['e']),min(words,key=lambda a:abs(t-a['s'])))]
    labels=[a['w'] for a in words]
    cindex=max(0,bisect.bisect_right([a['s'] for a in words],t)-1)
    size=54 if vert else 46
    maxwidth=w*(.78 if vert else .87)
    while True:
        f=font(style,size);lines=[[]];space=f.getlength(' ')
        for i,l in enumerate(labels):
            if lines[-1] and f.getlength(' '.join([labels[j] for j in lines[-1]]+[l]))>maxwidth:lines.append([])
            lines[-1].append(i)
        if len(lines)<=(2 if vert else 1) and max(f.getlength(l) for l in labels)<=maxwidth:break
        size-=2
    g=ImageDraw.Draw(im)
    for j,ix in enumerate(lines):
        width=sum(f.getlength(labels[i]) for i in ix)+space*(len(ix)-1)
        x=w*(.475 if vert else .5)-width/2;y=h*(.735 if vert else .871)+(j-(len(lines)-1)/2)*size*1.17
        if style=='paper-atlas':g.rounded_rectangle((x-14,y-size*.65,x+width+14,y+size*.65),6,'#ead6ae')
        for i in ix:
            c=('#ba2a22' if i==cindex else ink) if style=='paper-atlas' else (gold if i==cindex else white)
            txt(g,(round(x),round(y)),labels[i],f,c,'lm',0 if style=='paper-atlas' else 4)
            x+=f.getlength(labels[i])+space
def audio(d,q,rows):
    with wave.open(str(d/'voice.wav')) as a:x=np.frombuffer(a.readframes(a.getnframes()),'<i2').astype('f')/32768
    sr=24000
    bed=np.zeros_like(x);rng=np.random.default_rng(8)
    def note(start,dur,hz,gain,rate):
        part=bed[round(start*sr):round((start+dur)*sr)]
        t=np.arange(len(part),dtype='f')/sr
        part+=gain*np.sin(2*np.pi*hz*t)*np.exp(-t*rate)*np.minimum(1,t*9)*np.clip((dur-t)*3,0,1)
    if q.get('music')!='Off':
        for i in range(math.ceil(len(x)/sr/3.2)):
            at=i*3.2;hz=[110.,82.407,98.,73.416,87.307,110.,98.,82.407][i%8]
            for k in [1,1.5,2.0,3.003]:note(at,4.4,hz*k,.008,.46)
            for j in range(4):
                if (i+j)%3:note(at+.4+j*.8,1.5,hz*[4,6,4,3][j],.012,2.9)
        for i,row in enumerate(rows):
            if i%3==0:
                a=int(row['start']*sr);p=bed[a:a+15000];v=np.arange(len(p))/sr
                p+=np.sin(6.28*(97*v-34*v*v))*.047*np.exp(-v*8)
            if q.get('shots',['']*len(rows))[i] in ['zoom','match','guide','reveal','split','back']:
                a=max(0,int((row['start']-.18)*sr));p=bed[a:a+14500];v=np.linspace(0,1,len(p))
                p+=sosfilt(butter(2,[250,1700],fs=sr,btype='bandpass',output='sos'),rng.standard_normal(len(p)))*np.sin(pi*v)**3*.029
        fade=min(len(bed),sr);bed[-fade:]*=np.linspace(1,0,fade)
    if q.get('decisions'):
        from production import mix
        mix(d,q,rows,bed,sr)
    perf.savewav(d/'mix.wav',np.tanh((x+bed)*1.19))
def overlay(im,tag,style,u,i,t,vert):
    w,h=im.size;s=min(w,h)
    g=ImageDraw.Draw(im);cx=w//2;cy=h//2-int(.135*s if vert else 0)
    if tag in ['map','choice']:
        yy=cy+12
        a,b=cx-int(.34*s),cx+int(.34*s)
        g.rounded_rectangle((a-48,yy-124,b+48,yy+124),22,'#0b182a',outline='#40506a',width=2)
        for j in range(4):
            x=a+(b-a)*j/3;g.line((x,yy-14,x,yy+14),white,3)
        g.line((a,yy,b,yy),aqua,4)
        txt(g,(b-(b-a)/3 if tag=='map' else b,yy-49),'A',font(style,26),white)
        txt(g,(a,yy-49),'B',font(style,26),white)
        if tag=='map':
            xx=b-(b-a)*(.333+.667*u)
            g.ellipse((xx-10,yy-10,xx+10,yy+10),gold)
            txt(g,(a,yy+66),'300 m',font(style,23,True),gold);txt(g,(b-(b-a)/3,yy+66),'100 m',font(style,23,True),gold)
        else:txt(g,(cx,yy+61),'FAR                    NEAR',font(style,23,True),gold)
        txt(g,(cx,yy-85),'CAMERA POSITION',font(style,19,True),aqua)
    if tag in ('near','far','zoom','split','reveal','back'):
        if tag=='split' and vert:
            for dy in [-.29,.29]:
                ly=cy+int((dy-.179)*s)
                g.line((cx-.27*s,ly,cx+.27*s,ly),aqua,2)
        else:
            ly=cy-round(.239*s)
            for j in range(int(.1*w),int(.91*w),19):g.line((j,ly,j+10,ly),aqua,2)
        if tag=='split':
            if vert:
                for j,a in enumerate(['NEAR','FAR']):card(g,cx-186,cy+(-196 if not j else 195),a,style)
            else:
                for j,a in enumerate(['NEAR   /   1×','FAR   /   3×']):card(g,w*(.27+.46*j),h*.12,a,style)
        else:
            text={'near':'01   /   NEAR','far':'02   /   FAR','back':'MOVE BACK','zoom':'03   /   ZOOM','reveal':'3×   /   SAME FRAMING'}[tag]
            card(g,cx if vert else 168,round(h*.14) if vert else 69,text,style)
    if tag in ('test','match','rails','guide','high','space','orbit'):
        caption={'test':'SAME LENS  /  SAME ZOOM','match':'COMPARE THE WIDTH','rails':'WHICH IS LONGER?','guide':'EXACTLY EQUAL','high':'HOURS LATER','space':'DISTANCE  /  ILLUSTRATION','orbit':'ORBIT  /  NOT TO SCALE'}[tag]
        card(g,cx,round(h*.14) if vert else 74,caption,style)
    if tag=='rails':
        for j,label in enumerate('AB'):txt(g,(cx-134,cy+[-134,78][j]),label,font(style,24),gold,sw=2)
    txt(g,(w*.5 if vert else w-44,h*.81 if vert else 38),'S E C O N D   /   L O O K',font(style,16,True),'#d1d9df','mm' if vert else 'rm',1)
def cover(gl,d,q):
    v=q['format']=='Short';style=q['theme']
    n=q.get('episode','')
    tag={'reel1':'rails','short2':'city'}.get(n,'hero')
    if n:im=gl.draw(tag,.6,1.4,style)
    else:im=generic(gl,q,0,.43,.8)
    w,h=im.size;g=ImageDraw.Draw(im)
    headline={'film':'SAME TOWER.\nBIGGER MOON.','short1':'DON’T ZOOM.\nYET.','short2':'DID IT\nSHRINK?','reel1':'PICK ONE.','reel2':'TOO CLOSE!'}.get(n,q.get('hook') or q['title'])
    if not n:
        import textwrap
        headline='\n'.join(textwrap.wrap(headline.upper()[:58],16))
    lines=headline.splitlines();scale=82 if v else 74
    while max(font(style,scale).getlength(s) for s in lines)>w*(.80 if v else .6):scale-=2
    for j,s in enumerate(lines):txt(g,(w*.5,h*(.69 if v else .777)+(j-(len(lines)-1)/2)*scale*1.14),s,font(style,scale),gold if j==len(lines)-1 else white,sw=5)
    im.save(d/'cover.png')
    if v:
        wide=ImageOps.fit(im,(1280,720)).filter(ImageFilter.GaussianBlur(22));wide.paste(im.resize((405,720)),(437,0))
    else:wide=im
    wide.save(d/'thumbnail.jpg',quality=95)
def render(d,q,status=print):
    import time
    data=json.loads((d/'lines.json').read_text());rows=data['lines'];dur=data['duration']
    words=json.loads((d/'words.json').read_text());vert=q['format']=='Short'
    chunks=perf.group(words,4 if vert else 6)
    audio(d,q,rows)
    w,h=(720,1280) if vert else (1280,720);fps=24
    gl=Renderer(w,h);cover(gl,d,q)
    style=q['theme']
    starts=[r['start']-.06 for r in rows];times=[r[0]['s']-.035 for r in chunks]
    output=d/'video.mp4'
    p=sp.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-i',str(d/'mix.wav'),'-af','loudnorm=I=-16:TP=-2:LRA=8','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','17','-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(output)],stdin=sp.PIPE)
    start=time.time();last=-1
    try:
        for k in range(math.ceil(dur*fps)):
            t=k/fps;i=max(0,bisect.bisect_right(starts,t)-1)
            if i!=last:
                last=i;status(f'Rendering shot {i+1}/{len(rows)} • {time.time()-start:.1f}s')
                lo=hi=i
                mode=q.get('story',{}).get(str(i),'auto')
                clip=None
                if clips.valid(mode):
                    end=starts[i+1] if i+1<len(starts) else dur
                    clip=clips.frames(mode,(w,h),max(1,math.ceil(end*fps)-k))
                if q.get('shots'):
                    tags=q['shots'];tag=tags[i]
                    while lo>0 and tags[lo-1]==tag:lo-=1
                    while hi<len(tags)-1 and tags[hi+1]==tag:hi+=1
            u=min(1,max(0,(t-starts[lo])/(rows[hi]['end']-starts[lo])))
            if q.get('shots'):
                visible={'orbit':'space','map':'far','choice':'far','rise':'city'}.get(tag,tag)
                im=gl.draw(visible,u,t,style)
                overlay(im,tag,style,u,i,t,vert)
            elif clip is not None:im=next(clip)
            else:im=generic(gl,q,i,u,t)
            j=bisect.bisect_right(times,t)-1
            if j>=0 and t<=chunks[j][-1]['e']+.15:subtitles(im,style,chunks[j],t,vert)
            p.stdin.write(im.tobytes())
    finally:
        p.stdin.close()
        if p.wait():raise ValueError('Encoder failure')
    sp.run([ff,'-v','error','-xerror','-i',str(output),'-f','null','-'],check=True)
def package(d,q):
    title=q['title']
    credits='Original illustrated storytelling and synthetic narration • Odd Hour Stories\nLocal Kokoro and Whisper • faceless-shorts by Ryuki0x1 • https://github.com/Ryuki0x1/faceless-shorts\nInter typeface • SIL OFL'
    if any(c['effect']!='off' for c in q.get('decisions',[])):credits+='\nLocal Foley generated with Leonxlnx/Earshot (MIT)'
    if q.get('episode'):
        credits+='\nLunar map • NASA SVS / Ernie Wright / LRO / LROC / GSFC / Arizona State University\nhttps://svs.gsfc.nasa.gov/4720/\nhttps://science.nasa.gov/solar-system/moon/the-moon-illusion-why-does-the-moon-look-so-big-sometimes/\nhttps://science.nasa.gov/moon/supermoons/\nhttps://photojourneys.ca/2026/01/how-to-photograph-the-full-moon/'
    if q.get('episode')=='film':
        data=json.loads((d/'lines.json').read_text())['lines']
        labels={0:'Can you make the Moon bigger?',8:'The walk',15:'The reveal',19:'Why the Moon looks huge',25:'The railway test',29:'Supermoons and the shot'}
        credits='\n'.join(perf.stamp(data[i]['start'])[3:8]+' '+s for i,s in labels.items())+'\n\n'+credits
    desc=q.get('description','')
    for name,s in [('credits',credits),('upload',title+'\n\n'+desc+'\n\n'+credits),('youtube',title+'\n\n'+desc+'\n\n'+credits),('instagram',title+'\n'+desc+'\n\n'+credits),('tiktok',title+'\nAI narration • Odd Hour Stories')]:
        (d/(name+'.txt')).write_text(s,encoding='utf8')
    with zipfile.ZipFile(d/'package.zip','w') as z:
        for f in d.iterdir():
            if f.name!='project.json' and f.suffix in {'.mp4','.json','.srt','.txt','.wav','.jpg','.png'}:z.write(f,f.name)

import re,atexit
kits={}
def route(style,line,i):
    rules={
      'inside-out':[(r'heart|pulse|beat','heart'),(r'stomach|digest|gut','stomach'),(r'x.ray|bone|inside|body','xray')],
      'stick-story':[(r'food|kitchen|water','kitchen'),(r'door|exit|leave','hallway')],
      'paper-atlas':[(r'ship|sail|sea|harbo|port','harbor')],
      'night-file':[(r'case|record|mystery|file','caseWall'),(r'house|home','houseNight')],
    }
    for regex,target in rules.get(style,[]):
        if re.search(regex,line,re.I):return target
    choices={'inside-out':['room','xray'],'stick-story':['livingRoom','hallway','kitchen'],'paper-atlas':['map'],'night-file':['corridor','houseNight','caseWall'],'deep-dive':['space','moon'],'tall-tale':['city','hero']}[style]
    return choices[i%len(choices)]
def kitframe(style,i,u,t,line,mode):
    if style not in kits:
        kits[style]=sp.Popen(['node','renderkit/adapter.mjs',style],stdin=sp.PIPE,stdout=sp.PIPE)
    proc=kits[style]
    proc.stdin.write((json.dumps(dict(i=i,u=u,t=t,line=line,mode=mode))+'\n').encode());proc.stdin.flush()
    data=proc.stdout.read(720*1280*4)
    if len(data)!=720*1280*4:raise RuntimeError('Canvas failed '+style)
    return Image.frombytes('RGBA',(720,1280),data)
@atexit.register
def shutdown():
    for proc in kits.values():
        proc.stdin.close()
        try:proc.wait(timeout=3)
        except sp.TimeoutExpired:proc.terminate()
MODES={'night-file':['caseWall','corridor','houseNight'],'stick-story':['livingRoom','hallway','kitchen'],'paper-atlas':['map','harbor'],'inside-out':['xray','room','stomach','heart']}
@functools.lru_cache(4)
def still_scene(key):
    with Image.open(Path('shot-library')/(key+'.jpg')) as im:return im.convert('RGB')
def generic(gl,q,i,u,t):
    style=q['theme'];line=q['lines'][i]
    mode=route(style,line,i)
    scene=None
    requested=(q.get("story") or {}).get(str(i),"auto")
    if clips.valid(requested):return clips.preview(requested,gl.frame.size)
    if q.get('palette')=='motion':raise ValueError('Attach footage to this shot first.')
    if re.fullmatch('paint-[a-f0-9]{64}',requested):
        from odd import shot
        return shot(still_scene(requested[6:]),gl.frame.size,i,u,t)
    if re.fullmatch('plate-([0-9]|[12][0-9]|3[0-2])',requested):
        from odd import plate_frame
        return plate_frame(requested,gl.frame.size,i,u,t)
    if re.fullmatch('local-[a-f0-9]{64}',requested):
        size=(720,1280) if q['format']=='Short' else (1280,720)
        return ImageOps.fit(still_scene(requested[6:]),size,method=Image.Resampling.LANCZOS)
    if style in ('deep-dive','night-file','tall-tale'):
        for pat,key in [('moonrise|skyline|city','city'),('orbit|earth|planet|space','space'),('lighthouse|coast|ocean|tower','hero'),('rail|track|optical|illusion','rails'),('moon|lunar','moon'),('lens|zoom|camera','zoom')]:
            if re.search(pat,line,re.I):scene=key;break
        if style=='deep-dive':scene=scene or mode
        if style=='tall-tale':scene=scene or mode
    if requested in scenes:scene=requested
    elif requested in MODES.get(style,[]):mode=requested;scene=None
    if scene and style!='tall-tale':
        im=gl.draw(scene,u,t,style)
        if style=='night-file':card(ImageDraw.Draw(im),im.width//2,int(im.height*.125),'FILE   /   %02d'%(i+1),style,20,'#ff785e')
        return im
    layer=kitframe(style,i,u,t,line,mode)
    size=gl.frame.size
    if style=='tall-tale':
        im=gl.draw(scene,u,t,style)
        if size[0]>size[1]:layer=ImageOps.contain(layer,size)
        x0=(size[0]-layer.width)//2
        g=ImageDraw.Draw(im)
        ground=int(size[1]*.685)
        g.rectangle((0,ground,*size),'#955939')
        for j in range(9):
            yy=ground+int(j**1.7*13);g.line((0,yy,size[0],yy),'#512e24',3)
        for dx in range(-8,9):g.line((size[0]//2+dx*100,ground,size[0]//2+dx*235,size[1]),'#603729',3)
        g.ellipse((size[0]//2-170,ground-2,size[0]//2+170,ground+23),'#542f2c')
        im.paste(layer,(x0,0),layer)
    else:
        im=Image.new('RGB',layer.size,ink);im.paste(layer,(0,0),layer)
        if size[0]>size[1]:
            back=ImageOps.fit(im,(320,180)).filter(ImageFilter.GaussianBlur(13)).resize(size)
            panel=im.crop((0,226,720,1020)).resize((652,720))
            back.paste(panel,(314,0));im=back
    return im
if __name__=='__main__':
    for n in sys.argv[1:]:
        d=Path('MoonCut')/n
        q=json.loads((d/'project.json').read_text())
        render(d,q);package(d,q)
