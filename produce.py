import sys,os,json,subprocess as sp,wave,math,random,functools
from pathlib import Path
d=Path(sys.argv[1]).resolve()
clip=sys.argv[2]=='clip'
sys.path.insert(0,str(Path('.video-tools').resolve()))
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
q=json.loads((d/'project.json').read_text())
def stage(msg):
    (d/'tmp').write_text(msg)
    import time
    for n in range(25):
        try:
            (d/'tmp').replace(d/'status')
            return
        except PermissionError:
            time.sleep(.04)
    raise PermissionError("Close programs locking the job status file")
def stamp(s):
    ms=round(s*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def captions(rows):
    (d/'captions.srt').write_text(''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(rows)),encoding='utf8')
def run(*args):
    sp.run([ff,'-v','error','-y',*args],cwd=d,check=True)
if clip:
    sys.path.insert(0,str(Path('.transcribe').resolve()))
    os.environ['HF_HUB_OFFLINE']='1'
    from faster_whisper import WhisperModel
    stage('Transcribing with Whisper')
    model=WhisperModel(q['path'],device='cpu',compute_type='int8',local_files_only=True,cpu_threads=4)
    import numpy as np
    run('-i','source','-vn','-ac','1','-ar','16000','-f','f32le','speech.raw')
    samples=np.memmap(d/'speech.raw',dtype='float32',mode='r')
    segs,_=model.transcribe(samples,beam_size=2)
    seq=[(s.start,s.end,s.text.strip()) for s in segs if s.text.strip()]
    del segs,samples
    (d/'speech.raw').unlink(missing_ok=True)
    if not seq:raise ValueError('No speech found')
    def score(i):
        a=seq[i][0]
        words=' '.join(x[2] for x in seq[i:i+25] if x[1]-a<=45).lower()
        return len(set(words.split()))+12*('?' in seq[i][2])+5*sum(w in words for w in ['why','how','because','but '])
    idx=max(range(len(seq)),key=score)
    start=seq[idx][0]
    rows=[(a-start,min(45,b-start),s) for a,b,s in seq[idx:] if a<start+45]
    captions(rows)
    stage('Reframing highlight')
    run('-ss',str(start),'-i','source','-t',str(rows[-1][1]),'-vf','scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=0x10172b,setsar=1','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','video.mp4')
    run('-i','video.mp4','-frames:v','1','cover.png')
    (d/'upload.txt').write_text(f'Source offset {stamp(start)}\n'+' '.join(s for a,b,s in rows),encoding='utf8')
else:
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont
    from kokoro_onnx import Kokoro
    voice=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
    vertical=q['format']=='Short'
    W,H=(720,1280) if vertical else (1280,720)
    fps=24
    chunks=[]
    rows=[]
    total=0
    with wave.open(str(d/'voice.wav'),'wb') as out:
        out.setparams((1,2,24000,0,'NONE','NONE'))
        for i,s in enumerate(q['lines']):
            stage(f'Narrating {i+1} / {len(q["lines"])}')
            a,sr=voice.create(s,voice=q['voice'],speed=float(q.get('speed',1)),lang='en-us')
            n=math.ceil(len(a)/1000)+8
            out.writeframes((np.pad(np.clip(a,-1,1),(0,n*1000-len(a)))*30800).astype('<i2').tobytes())
            chunks.append(n)
            rows.append((total/fps,(total+n)/fps,s))
            total+=n
    captions(rows)
    (d/'upload.txt').write_text(q['title']+'\n\n'+q.get('description','')+'\n\nAI narration by Kokoro.',encoding='utf8')
    import cinema
    soundtrack=cinema.mix(d,q,rows)
    p=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',soundtrack,'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-movflags','+faststart','video.mp4'],cwd=d,stdin=sp.PIPE)
    if q.get('theme') in ('Lunar','Storyboard','Traffic'):
        cinema.render(p,q,W,H,chunks,stage)
    else:
        font=functools.lru_cache(None)(lambda size:ImageFont.truetype('arialbd.ttf',size))
        bg=Image.new('RGB',(W,H),'#0b1024')
        rng=random.Random(9)
        draw=ImageDraw.Draw(bg)
        for _ in range(420):
            x,y=rng.randrange(W),rng.randrange(H)
            draw.ellipse((x,y,x+1,y+1),'#475479')
        cx,cy=(350,440) if vertical else (325,360)
        tx,ty=(345,850) if vertical else (915,360)
        def words(s,size):
            while size>=14:
                f=font(size)
                lines=['']
                for word in s.split():
                    if f.getlength(word)>564:break
                    v=(lines[-1]+' '+word).strip()
                    if f.getlength(v)>564:lines.append(word)
                    else:lines[-1]=v
                else:
                    if len(lines)*(size+9)<350:return lines,f,size
                size-=2
            raise ValueError('Shorten long unbroken words')
        k=0
        for i,n in enumerate(chunks):
            stage(f'Animating scene {i+1} / {len(chunks)}')
            lines,f,size=words(q['lines'][i],49)
            for j in range(n):
                im=bg.copy()
                g=ImageDraw.Draw(im)
                t=k/fps
                def circle(x,y,r,c=None,edge=None):
                    g.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=edge,width=2)
                accent='#80ead8'
                if q.get('theme')=='Signal':
                    for b in range(55):
                        h=15+115*(.5+.5*math.sin(b*.25+t*3))*math.sin(math.pi*b/55)
                        x=cx-247+b*9
                        g.rounded_rectangle((x,cy-h,x+5,cy+h),3,accent if b<28 else '#b79aff')
                else:
                    for l,r in enumerate([94,160,236]):
                        circle(cx,cy,r,None,'#374368')
                        a=t*(.68-.18*l)+l*2
                        x,y=cx+r*math.cos(a),cy+r*math.sin(a)
                        circle(x,y,[10,23,17][l],[accent,'#9d8aff','#ff9472'][l])
                        if l==1:circle(x+36*math.cos(t*2),y+36*math.sin(t*2),6,'white')
                    for r,c in [(64,'#3f3041'),(54,'#8e5743'),(46,'#ffc57a')]:circle(cx,cy,r,c)
                g.text((W//2,95 if vertical else 65),'S E C O N D   L O O K     /     %02d'%(i+1),font=font(19),fill=accent,anchor='mm')
                def label(lines,f,size):
                    for a,s in enumerate(lines):
                        g.text((tx,ty+(a-(len(lines)-1)/2)*(size+9)),s,font=f,anchor='mm',fill='white')
                if k==0:
                    hold=im.copy()
                    label(*words(q['title'],60))
                    im.save(d/'cover.png')
                    im=hold
                    g=ImageDraw.Draw(im)
                label(lines,f,size)
                g.rectangle((60,H-100,60+(W-120)*(k+1)/total,H-96),accent)
                p.stdin.write(im.tobytes())
                k+=1
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoder failed')
    q.setdefault('theme','Orbit')
    cinema.packaging(d,q)
stage('Checking video')
run('-xerror','-i','video.mp4','-f','null','-')

