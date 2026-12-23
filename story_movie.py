"""Offline script -> timed performances -> reusable 3D stage -> film."""
from pathlib import Path
import re,json,sys,subprocess as sp,wave,math,os
import performance as p
import numpy as np,imageio_ffmpeg
from studio import status
def write(d,name,data):
 f=d/name
 tmp=f.with_suffix('.writing')
 tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');tmp.replace(f)
def parse(text):
 rows=[]
 for line in text.splitlines():
    line=line.strip()
    if not line:continue
    m=re.match(r"^([\w '’-]{1,25}):\s*(.+)",line)
    name,body=m.groups() if m else ('Narrator',line)
    for sentence in re.split(r'(?<=[.!?])\s+(?=[A-Z])',body) if not m else [body]:
        words=sentence.split()
        while words:
            n=len(words)
            if n>18:n=next((i+1 for i in range(15,7,-1) if words[i].endswith(',')),14)
            rows.append((name.lower(),' '.join(words[:n])))
            words=words[n:]
 return rows
def cast(rows):
 names=list(dict.fromkeys(n for n,line in rows if n!='narrator'))
 if not names:names=['girl' if re.search(r'\b(she|girl|woman|her)\b',' '.join(s for _,s in rows),re.I) else 'boy']
 if len(names)==1:names+=['friend']
 names.sort(key=lambda x:bool(re.search('father|dad|maker|guard|old|boss|doctor',x)))
 return names
def perform(d,q):
 rows=parse(q['script']);names=cast(rows)
 def female(n):return bool(re.search('girl|daughter|mom|mum|mother|woman|lady|queen|maya|lily|anna|sister|wife|nora|sarah',n))
 voices={n:(['af_bella','af_heart','bf_emma'] if female(n) else ['am_puck','bm_george','am_michael'])[i%3] for i,n in enumerate(names)}
 voices['narrator']=q.get('voice','bm_fable')
 q.update(cast={str(i):voices[n] for i,(n,v) in enumerate(rows)},lines=[s for n,s in rows],names=names,female=[female(n) for n in names],speakers=[n for n,s in rows],speed=1.06,tempo={},pauses={})
 for i,(n,s) in enumerate(rows):
    q['tempo'][str(i)]=.94 if i==len(rows)-1 else 1.065 if re.search('ran|raced|grabbed|quick|rushed',s) else .99 if n!='narrator' else 1.015
    q['pauses'][str(i)]=.36 if i>=len(rows)-3 else .24 if s.endswith('?') else .115
 from scene_cut import direct
 direct(q)
 write(d,'project.json',q)
 p.record(d,q,lambda msg:status(d,msg))
if __name__=='__main__' and sys.argv[1]=='voice':
 d=Path(sys.argv[2]);perform(d,json.loads((d/'project.json').read_text(encoding='utf8')))


def plan(q):
 names=q['names'];out=[];place='home';who=0;weather=False;prop='';sport=False
 for i,(n,line) in enumerate(zip(q['speakers'],q['lines'])):
    s=line.lower()
    def has(k):return bool(re.search(r'\b(?:'+k+r')\b',s))
    if n in names:who=names.index(n)
    elif has('she|her|girl|daughter|woman|boy|kid'):who=0
    elif has('he|him|father|man|clockmaker|keeper|boss|guard'):who=1
    else:
        for j,name in enumerate(names):
            if name in s:who=j;break
    if has('peephole|door|knocks?|knocked'):place='door'
    elif has('outside|street|ran out|rain|park|bench|city|road|forest|trees|garden'):place='park' if has('park|garden|forest|trees') or sport else 'street'
    elif has('knocked|closed|window|unlocked') and place=='street':place='door'
    elif has('shop|counter|clockmaker|workbench|store|library|cafe|bank|office|museum') and place not in ('street','door'):place='shop'
    elif has('room|kitchen|house|home|bedroom'):place='home'
    if has('rain|raining'):weather=True
    if place in ('park','home','shop'):weather=False
    action='talk' if n!='narrator' else 'think'
    for key,v in [('walked|walks|strolled|entered','walk'),('laughs?|laughed|grinned|smiled','laugh'),('pointed|points|pointing','point'),('empty|emptied|poured|dropped','drop'),('slid|paid|handed|gave|gives|passed','give'),('held|holding|showed|pulled|took|picked|lifted|raised|opened|found','hold'),('spotted|noticed|saw|looked|watched|stared','look'),('grabbed|snatched','grab'),('ran|run|runs|races?|raced|rushed|sprinted','run'),('knocked|knocks','knock'),('locks?|unlocked|closed','door'),('missed|threw|throws','throw'),('caught|catches','catch'),('jumped|cheered|won','jump')]:
        if has(key):action=v
    obj=''
    for key,v in [('coin|coins|dollars|money|gold','coin'),('clocks?|ticking','clock'),('sign|repairs','sign'),('ball','ball'),('watch','watch'),('letter|note|mail|envelope|map|paper|ticket','letter'),('phone|called|texted','phone'),('present|box|gift|package','gift'),('book|diary','book'),('key|keys|unlocked','key'),('gem|diamond|jewel','gem'),('heart|love','heart'),('star|wish','star')]:
        if has(key):obj=v
    if has('closed'):obj='closed'
    if has('knocked|knocks'):action='knock';who=1 if has('dad|he|father') else who
    if has('peephole'):who=1;action='look'
    if has('dad|father') and has('hands|rain|chose|choose|dropped'):who=1
    if has('police') and has('called'):who=0;action='hold';obj='phone'
    if has('hugged'):action='laugh'
    if action=='grab' and not obj:obj=prop
    if obj=='ball':sport=True
    if action=='catch' and has('police|man|thief|robber|suspect'):action='look'
    if action in ['throw','catch']:obj=prop if prop in ('ball','gift','book') else 'ball'
    if sport and place=='park' and not obj and not has('second'):obj='ball'
    if action=='drop' and not obj and re.search('coins?',q['lines'][min(i+1,len(q['lines'])-1)],re.I):obj='coin'
    if action=='run' and has('grabbed|snatched'):obj=prop
    if action=='talk' and sport and place=='shop':obj='ball'
    if obj:prop=obj
    if action=='think' and obj in ('coin','ball','watch','letter','gem','gift','phone','book','key'):action='hold'
    if action=='talk' and obj=='coin':obj=''
    if has('second') and len(out) and out[-1]['action']=='throw':action='throw';obj='ball'
    shot='pair' if action in ['give','throw','catch'] or i==0 or (i%4==0 and action=='talk') else 'detail' if action in ['drop','grab','look','hold'] and obj else 'wide' if action in ['run','walk','jump','door'] else 'close'
    out.append(dict(text=line,place=place,actor=who,other=0 if who else 1,action=action,obj=obj,shot=shot,voice=n!='narrator',rain=weather))
    if action=='door' and has('unlocked'):place='shop';weather=False
 numbers='zero one two three four five six seven eight nine ten eleven twelve'.split()
 def amount(s):
    m=re.search(r'\b('+'|'.join(numbers)+r'|\d+)\s+(?:gold )?(?:dollars?|coins?)\b',s,re.I)
    if not m:return None
    n=m[1].lower()
    return numbers.index(n) if n in numbers else int(n)
 for i,b in enumerate(out):
    n=amount(b['text']+' '+(out[i+1]['text'] if i+1<len(out) else ''))
    b['count']=min(12,max(1,n or 1))
    if b['obj']=='sign':b['label']=f'\u0024{n} / HR' if n and 'hour' in q['script'].lower() else 'OPEN'
 return out
def timing(d):
 q=json.loads((d/'project.json').read_text(encoding='utf8'));data=json.loads((d/'lines.json').read_text());rows=data['lines']
 duration=data['duration']
 target=60 if q['format']=='Short' else 240
 rate=min(1.24,max(.92,duration/target)) if duration>=target*.92 else 1
 length=round(duration/rate*24)
 beats=q.get('lockedBeats') or plan(q)
 for b,r in zip(beats,rows):b.update(start=r['start']/rate,end=r['end']/rate)
 words=json.loads((d/'words.json').read_text())
 for w in words:w.update(s=w['s']/rate,e=w['e']/rate)
 caps=p.group(words,4)
 for i,c in enumerate(caps):
    c[0]['a']=max(0,c[0]['s']-.04);c[0]['b']=min(c[-1]['e']+.23,caps[i+1][0]['s']-.04 if i+1<len(caps) else length/24)
 (d/'captions.srt').write_text(''.join(str(i+1)+'\n'+p.stamp(c[0]['a'])+' --> '+p.stamp(c[0]['b'])+'\n'+' '.join(w['w'] for w in c)+'\n\n' for i,c in enumerate(caps)),encoding='utf8')
 movie=dict(genre=q.get('genre',''),beats=beats,frames=length,rate=rate,caps=caps,names=q['names'],female=q['female'],wide=q['format']=='Wide',clocks=bool(re.search(r'clock|watch',q['script'],re.I)))
 write(d,'movie.json',movie)
 return movie


def finish(d,m):
 import zipfile
 R=24000;dur=m['frames']/24
 fx=np.zeros(round(dur*R));rng=np.random.default_rng(14)
 def note(at,hz,level=.028,length=.45,noise=0,glide=0):
    i=round(max(0,at)*R);n=min(round(length*R),len(fx)-i)
    if n<1:return
    t=np.arange(n)/R;phase=2*np.pi*(hz*t+glide*t*t)
    signal=np.sin(phase)+.24*np.sin(phase*2.006)+.11*np.sin(phase*3)
    if noise:signal=signal*(1-noise)+rng.normal(size=n)*noise
    fx[i:i+n]+=level*signal*np.minimum(1,t*430)*np.exp(-5*t/length)*np.minimum(1,(length-t)*90)
 dark=bool(re.search('suspense|thriller|mystery|horror|crime',m.get('genre',''),re.I))
 chords=[[50,57,62,65],[46,53,58,62],[53,60,65,69],[48,55,60,64],[50,57,62,65],[46,53,58,62],[48,55,60,67],[53,60,65,69]]
 for j,at in enumerate(np.arange(.05,dur-1,.25)):
    c=chords[(j//8)%8];hz=440*2**((c[[0,2,1,3,1,2,3,2][j%8]]-69)/12)
    if dark:hz*=.5 if j%8<6 else .472
    if j%2 and at<dur*.65:continue
    note(at,hz,.022 if not j%4 else .032,.88)
    if j%8==0:note(at,hz/2,.032,1.95)
    if j%4==2:note(at,hz*2,.009,.83)
 for j,h in enumerate([174.61,261.63,349.23,440,523.25]):note(dur-1.25+j*.115,h,.029,1.15)
 for b in m['beats']:
    a=b['action'];t=b['start'];span=b['end']-t
    if b['rain']:
        i=int(t*R);n=int(span*R);fx[i:i+n]+=.008*rng.normal(size=n)*np.hanning(n)
    if b['obj']=='coin':
        for j in range(7 if a in ['give','drop'] else 1):
            note(t+span*.37+j*.073,1475+j*87,.036,.36);note(t+span*.38+j*.073,2150,.015,.24)
    if a=='knock':
        for j in range(3):note(t+.11+j*min(.26,span/4),145,.145,.28,.22,-62)
    if a in ['walk','run']:
        for at in np.arange(t,b['end'],.21 if a=='run' else .37):
            note(at,196 if a=='knock' else 102,.064,.14,.22,-155)
    if a in ['throw','catch']:
        note(t+.14*span,466,.025,.35,.6,-370);note(t+.8*span,150,.083,.24,.27,-200)
        if a=='catch':note(t+.84*span,880,.024,.55)
    if a=='door':note(t+.47*span,331,.045,.31,.21,-155);note(t+.8*span,98,.091,.24,.26)
    if b['place']=='shop' and m['clocks']:
        for at in np.arange(t,b['end'],.52):note(at,866,.023,.06,.42)
 p.savewav(d/'foley.wav',fx)
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 cmd=[ff,'-v','error','-y','-framerate','24','-i',str(d/'frames/%05d.jpg'),'-i',str(d/'voice.wav'),'-i',str(d/'foley.wav'),'-filter_complex',f"[1:a]atempo={m['rate']},apad[v];[v][2:a]amix=duration=shortest:normalize=0,loudnorm=I=-16:TP=-2:LRA=8[m]",'-map','0:v','-map','[m]','-t',str(dur),'-ar','48000','-c:v','libx264','-threads','5','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart','-b:a','160k',str(d/'video.mp4')]
 sp.run(cmd,check=True)
 if imageio_ffmpeg.count_frames_and_secs(str(d/'video.mp4'))[0]!=m['frames']:raise ValueError('Incomplete video. Retry the render.')
 (d/'thumbnail.jpg').write_bytes((d/'frames/00012.jpg').read_bytes())
 from release_notes import save
 save(d,json.loads((d/'project.json').read_text(encoding='utf8')))
 with zipfile.ZipFile(d/'package.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in ['upload.txt','video.mp4','project.json','movie.json','captions.srt','thumbnail.jpg']:z.write(d/f,f)
def run(d):
 q=json.loads((d/'project.json').read_text(encoding='utf8'))
 if q.get('parentCut'):
    from scene_cut import recut
    recut(d,q)
 else:perform(d,q)
 m=timing(d)
 status(d,'Rendering shot sequence')
 with sp.Popen(['node','renderkit/animate.mjs',str(d),'--story'],stdout=sp.PIPE,text=True) as proc:
    for line in proc.stdout:
        if line.split() and line.split()[0].isdigit():status(d,f"Rendering shot sequence · {line.split()[0]} / {m['frames']}")
    if proc.wait():raise RuntimeError('Animation renderer failed')
 status(d,'Rendering shot audio and subtitles');finish(d,m)
if __name__=='__main__' and sys.argv[1]=='render':run(Path(sys.argv[2]))
if __name__=='__main__' and sys.argv[1]=='finish':
 d=Path(sys.argv[2]);finish(d,json.loads((d/'movie.json').read_text()))

