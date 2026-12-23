from casting import *
extra=[k[:-4] for k in zipfile.ZipFile('voices-v1.0.bin').namelist() if k[:-4] not in voices]
if __name__=='__main__':
    for v in extra:
        dest=aud/(v+'.wav')
        if dest.exists():continue
        x=p.say(hook,v,.985)
        p.savewav(dest,np.pad(master(x),(2400,6400)))
        print(v,flush=True)
