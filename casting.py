import performance as p
from pathlib import Path
import numpy as np, json, zipfile,wave
folder=Path('Floor13')
aud=folder/'voices'
aud.mkdir(parents=True,exist_ok=True)
hook="My sister called me from the thirteenth floor. Our building only has twelve."
voices=['am_fenrir','af_nicole','bm_george','af_bella','am_puck','bf_emma','am_onyx','af_heart','Storyteller','Velvet','Spark','Bright']
voices+=sorted(k[:-4] for k in zipfile.ZipFile('voices-v1.0.bin').namelist() if k[:2] in ('am','af','bm','bf') and k[:-4] not in voices)
def master(x):
    rms=np.sqrt(np.mean(x*x))
    return np.tanh(x*.104/max(.001,rms))
if __name__=='__main__':
    assert len(voices)==32
    for i,v in enumerate(voices):
        dest=aud/(v+'.wav')
        if dest.exists():continue
        a=p.say(hook,v,.985)
        p.savewav(dest,np.pad(master(a),(2400,6400)))
        print(i+1,v,len(a)/24000,flush=True)
