import sys,os,wave,json,math,time
from pathlib import Path
sys.path.insert(0,'.video-tools')
import numpy as np
from kokoro_onnx import Kokoro
import cinema
root=Path('Episode01')
names=['full','short1','short2','reel1','reel2']
def read(name):
    return [s.split('|',1) for s in (root/(name+'.txt')).read_text(encoding='utf8').strip().splitlines()]
def stamp(t):
    ms=round(t*1000)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
if __name__=='__main__':
    model=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
    for name in names:
        d=root/name
        d.mkdir(exist_ok=True)
        rows=[];frames=0
        with wave.open(str(d/'voice.wav'),'wb') as w:
            w.setparams((1,2,24000,0,'NONE','NONE'))
            for i,(tag,s) in enumerate(read(name)):
                a,sr=model.create(s,voice='af_heart',speed=.98 if name=='full' else 1.04,lang='en-us')
                pause=(17 if '?' in s else 9) if name=='full' else 6
                if i==len(read(name))-1:pause=24
                n=math.ceil(len(a)/1000)+pause
                w.writeframes((np.pad(np.clip(a,-1,1),(0,n*1000-len(a)))*31500).astype('<i2').tobytes())
                rows.append((frames/24,(frames+n)/24,s))
                frames+=n
                print(name,i,round(frames/24),flush=True)
        cinema.mix(d,dict(music='Drift' if name in ['full','short1','reel1'] else 'Pulse'),rows)
        (d/'rows.json').write_text(json.dumps(rows))
