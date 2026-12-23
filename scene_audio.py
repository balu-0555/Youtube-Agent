from series_room import home,read
import wave,json,numpy as np

def apply(d,a,s,e,taps,rate):
    bank=home/'foley'
    catalog=read(bank/'index.json')
    level=read(d/'project.json').get('room',{}).get('foley',1)
    track=np.zeros_like(a)
    events=[]
    def cue(name,at,gain,seconds=None,speed=1):
        with wave.open(str(bank/(name+'.wav'))) as f:
            assert f.getnchannels()==1 and f.getsampwidth()==2
            raw=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float)
            x=np.interp(np.arange(0,len(raw),speed*f.getframerate()/rate),np.arange(len(raw)),raw)
        x=x/max(abs(x).max(),1)
        i=round(at*rate)
        n=min(len(track)-i,round(seconds*rate) if seconds else len(x))
        if n<=0:return
        n=min(n,len(x)) if name!="hum" else n
        v=np.resize(x,n)*gain
        edge=min(n//3,int(rate*(.22 if name in ('rain','hum') else .002)))
        if edge:v[:edge]*=np.linspace(0,1,edge)
        fade=min(n//3,int(rate*.15))
        v[-fade:]*=np.linspace(1,0,fade)
        track[i:i+n]+=v
        events.append(dict(effect=name,start=round(at,3),seconds=round(n/rate,3),design=catalog[name]['design']))
    split=3 if len(taps)==5 else 5
    cue('buzz',s[3] if split==3 else 0,.066,.5)
    cue('rain',s[2],.044,s[4]-s[2])
    cue('hum',s[6],.041,s[7]-s[6])
    for j,t in enumerate(taps):
        cue('knock' if j<split else 'answer',t,.22 if j<split else .165,.17,1 if j<split else .79)
    cue('bell',e[10],.095,.83,.76)
    cue('slide',e[10]+.1,.088,.89,.63)
    for t in np.arange(s[11],s[15]-.4,1.19):cue('pulse',t,.074,1.1)
    cue('hit',e[16]+.07,.24,1.54)
    for i,j in zip(s,e):
        b=track[int(rate*i):int(rate*j)]
        edge=min(len(b)//2,int(.09*rate))
        b*=np.interp(np.arange(len(b)),[0,edge,len(b)-edge,len(b)],[1,.52,.52,1])
    a+=track*level
    (d/'cues.json').write_text(json.dumps(events,indent=2))
    return track*level
