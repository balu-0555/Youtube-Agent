from pathlib import Path
import subprocess,json,sys,wave,shutil
import performance as p
import numpy as np,imageio_ffmpeg
from scipy.signal import butter,sosfilt
from tunnel_voice import lines
root=Path('OddHourStories/Tunnel')
def build(d,reuse=False):
 d=Path(d)
 if d!=root:
    for name in ['words.json','voice.wav','lines.json']:shutil.copyfile(root/name,d/name)
 if not reuse:subprocess.run(['node','renderkit/animate.mjs',str(d)],check=True,timeout=1200)
 R=24000
 with wave.open(str(d/'voice.wav')) as w:a=np.frombuffer(w.readframes(R*15),'<i2')/32768.
 a=a.copy();a[-1900:]*=np.linspace(1,0,1900)
 rng=np.random.default_rng(51)
 fx=np.zeros_like(a)
 def hit(start,dur,f,amp,end=None,noise=0):
    i=int(start*R);t=np.arange(min(len(a)-i,round(R*dur)))/R
    y=np.sin(6.283185*(f*t+((end or f)-f)*t*t/(2*dur)))
    if noise:y=y*(1-noise)+noise*sosfilt(butter(2,min(.9,f/12000),output='sos'),rng.normal(size=len(t)))
    fx[i:i+len(t)]+=amp*y*np.minimum(t*260,1)*np.exp(-4*t/dur)*np.minimum(1,(dur-t)*140)
 for i in range(36):
    t=i*.25
    n=[146.83,220,293.66,349,164.81,246.94,329.63,392][i%8]
    hit(t,.36,n*(.5 if i%4==0 else 1),.049);hit(t,.2,n*2,.017)
 for t in [.14,.7,1.25,1.81]:
    hit(t,.32,2400,.14,510,.96);hit(t,.19,170,.09,60)
 for t in [2.05,2.13]:hit(t,.55,1340 if t<2.1 else 2010,.045)
 for t in [3.12,4.31,6.6,13.18,13.72,14.08]:hit(t,.39,3800,.074,390,.99)
 hit(8,.91,250,.06,630,.42);hit(8.89,.52,103,.2,46,.4);hit(9.18,.51,440,.09,940,.93)
 for n in [392,494,587,784]:hit(9.74+n/3000,1,n,.027)
 hit(10.88,.24,700,.085,74,.6)
 for i,n in enumerate([196,185,174,130.8]):hit(12.72+.34*i,.65,n,.058,n*.92)
 hit(14.32,.65,987,.049);hit(14.32,.55,1480,.028)
 p.savewav(d/'mix.wav',np.tanh(1.24*a+fx))
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 subprocess.run([ff,'-loglevel','error','-y','-framerate','24','-i',str(d/'frames/%03d.jpg'),'-i',str(d/'mix.wav'),'-t','15','-af','loudnorm=I=-16:TP=-2:LRA=8','-ar','48000','-c:v','libx264','-preset','veryfast','-threads','5','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(d/'video.mp4')],check=True)
 shutil.copyfile(d/'frames/019.jpg',d/'thumbnail.jpg')
 words=json.loads((d/'words.json').read_text())
 ids=[0,2,5,7,10,12,16,18,21,24,27,30,31,33,34,37,39]
 (d/'captions.srt').write_text(''.join(f"{k+1}\n{p.stamp(words[i]['s']-.06)} --> {p.stamp(min(words[j]['s']-.06 if j<39 else 15,words[j-1]['e']+.24))}\n"+' '.join(w['w'] for w in words[i:j])+'\n\n' for k,(i,j) in enumerate(zip(ids,ids[1:]))))
 (d/'project.json').write_text(json.dumps(dict(title='The Teaspoon Escape',script='\n'.join(lines),format='Short',engine='toon',reviewNotes='Original animation • 15-second pilot • local render')))
if __name__=='__main__':build(sys.argv[1], '--reuse' in sys.argv)
