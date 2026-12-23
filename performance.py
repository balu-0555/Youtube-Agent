import sys,os,wave,json,math,re,functools
from pathlib import Path
repo=Path('vendor/faceless-shorts')
sys.path[:0]=['.video-tools',str(repo/'scripts')]
import numpy as np
from voice import trim,GOOD
from words import align,norm
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
SR=24000
blends={'Storyteller':('bm_fable','bm_george',.72),'Velvet':('af_heart','af_nicole',.76),'Spark':('am_puck','am_michael',.74),'Bright':('af_bella','af_heart',.65)}
@functools.lru_cache(1)
def model():return Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
def say(s,name,speed):
    k=model()
    a,b,m=blends.get(name,(name,name,1))
    v=k.get_voice_style(a)*m+k.get_voice_style(b)*(1-m)
    rate=speed*(.965 if s.endswith('?') else .94 if len(s.split())<=5 else 1.035 if len(s.split())>14 else 1.)
    data,_=k.create(s,voice=v,speed=rate,lang='en-gb' if a.startswith('b') else 'en-us',sentence_pause=.24,clause_pause=.095)
    y=trim(data,.003)
    fade=min(len(y)//2,160)
    y[:fade]*=np.linspace(0,1,fade);y[-fade:]*=np.linspace(1,0,fade)
    return y
@functools.lru_cache(1)
def recognizer():
    sys.path.append('.transcribe')
    from faster_whisper import WhisperModel
    for size in ['small','base']:
        hub=Path.home()/'.cache/huggingface/hub'/('models--Systran--faster-whisper-'+size)
        for f in hub.glob('snapshots/*/model.bin'):
            if (f.parent/'tokenizer.json').exists():return WhisperModel(str(f.parent),device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
    raise RuntimeError('Local Whisper weights missing')
def savewav(p,x):
    with wave.open(str(p) if isinstance(p,Path) else p,'wb') as w:
        w.setparams((1,2,SR,0,'NONE','NONE'));w.writeframes((np.clip(x,-.99,.99)*32767).astype('<i2').tobytes())
def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def group(words,n=4):
    chunks=[];current=[]
    for w in words:
        if current and (w['line']!=current[-1]['line'] or len(current)>=n or sum(len(i['w'])+1 for i in current)+len(w['w'])>24 or current[-1]['w'].endswith(('.','?','!',','))):
            chunks.append(current);current=[]
        current.append(w)
    if current:chunks.append(current)
    return chunks
def perform_line(q,i,s):
    voice=q.get('cast',{}).get(str(i),q['voice'])
    speed=float(q['speed'])*q.get('tempo',{}).get(str(i),1)
    beats=q.get('delivery',{}).get(str(i))
    if beats:
        pieces=[]
        for phrase,pace,pitch,level,tail in beats:
            take=say(phrase,voice,speed*pace)
            if q.get('tight'):
                voiced=np.flatnonzero(abs(take)>.009)
                if len(voiced):
                    take=take[max(0,voiced[0]-720):voiced[-1]+1320].copy()
                    take[:120]*=np.linspace(0,1,120)
                    take[-120:]*=np.linspace(1,0,120)
            # Small pitch contours in semitones across each spoken phrase.
            steps=np.interp(np.linspace(0,1,len(take)),np.linspace(0,1,len(pitch)),pitch)
            clock=np.cumsum(2**(-steps/12))
            take=np.interp(np.arange(clock[-1]),clock,take)*level
            pieces.extend([take,np.zeros(round(tail*SR))])
        x=np.concatenate(pieces)
    else:x=say(s,voice,speed)
    return x

def record(d,q,status=print):
    rows=[];parts=[np.zeros(3600,'f')];cur=3600
    for i,s in enumerate(q['lines']):
        status(f"Performing {i+1} / {len(q['lines'])}")
        x=perform_line(q,i,s)
        pause=.46 if s.endswith('?') else .15 if s.endswith(',') else .28
        gap=np.zeros(round(SR*q.get('pauses',{}).get(str(i),pause)),'f')
        rows.append(dict(i=i,text=s,start=cur/SR,end=(cur+len(x))/SR))
        parts.extend([x,gap]);cur+=len(x)+len(gap)
    parts.append(np.zeros(13000,'f'))
    audio=np.concatenate(parts)
    savewav(d/'voice.wav',audio)
    (d/'lines.json').write_text(json.dumps(dict(lines=rows,duration=len(audio)/SR),indent=2))
    status('Aligning narration with Whisper')
    words=[]
    for start in range(0,len(rows),4):
        batch=rows[start:start+4]
        t0=batch[0]['start'];t1=batch[-1]['end']
        signal=resample_poly(audio[round(t0*SR):round(t1*SR)],2,3)
        segments,_=recognizer().transcribe(signal,language='en',word_timestamps=True,beam_size=2,condition_on_previous_text=False)
        heard=[(w.word.strip(),w.start+t0,w.end+t0) for seg in segments for w in seg.words]
        for row in batch:
            a,b=row['start'],row['end']
            local=[(w,max(a,s),min(e,b)) for w,s,e in heard if a<=(s+e)/2<=b]
            tokens=row['text'].split()
            pairs=align(tokens,local,a,b)
            prev=a
            for j,(word,(s,e)) in enumerate(zip(tokens,pairs)):
                limit=b-(len(tokens)-j)*.023
                st=max(prev,min(limit,s));en=max(st+.02,min(limit+.022,e))
                words.append(dict(w=word,s=round(st,3),e=round(en,3),line=row['i'],heard=any(norm(word)==norm(v[0]) for v in local)))
                prev=en
    (d/'words.json').write_text(json.dumps(words))
    chunks=group(words,4 if q['format']=='Short' else 6)
    (d/'captions.srt').write_text(''.join(f"{i+1}\n{stamp(c[0]['s'])} --> {stamp(min(c[-1]['e']+.12,chunks[i+1][0]['s'] if i+1<len(chunks) else 1e9))}\n"+' '.join(w['w'] for w in c)+'\n\n' for i,c in enumerate(chunks)),encoding='utf8')
    print(d,len(audio)/SR,sum(w['heard'] for w in words),len(words),flush=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        d=Path(arg)
        record(d,json.loads((d/'project.json').read_text()))

