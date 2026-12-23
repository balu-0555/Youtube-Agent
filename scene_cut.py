import json,os,shutil,wave,re
from pathlib import Path
tones={'warm':(.98,[0,1.1,-.2],1),'urgent':(1.06,[.3,1.8,.4],1.07),'quiet':(.94,[-.5,-1,-1.7],.81),'surprised':(1.02,[0,2.1,1],1),'serious':(.98,[0,-.6,-1.3],.98)}
def direct(q):
 q.setdefault('tones',{});q.setdefault('delivery',{})
 for i,text in enumerate(q['lines']):
    k=str(i)
    if k not in q['tones']:
        tone='auto'
        if re.search('hurry|quick|run!',text,re.I):tone='urgent'
        elif q['speakers'][i]!='narrator' and text.endswith('?'):tone='surprised'
        elif re.search('sweetheart|love you',text,re.I):tone='warm'
        elif i==len(q['lines'])-1 and q.get('genre','').lower() in ['suspense','horror','thriller','mystery']:tone='serious'
        q['tones'][k]=tone
    if q['tones'][k] in tones:
        pace,pitch,level=tones[q['tones'][k]]
        q['delivery'][k]=[[text,pace,pitch,level,0]]
    else:q['delivery'].pop(k,None)


def recut(d,q):
 import performance as p,numpy as np,subprocess,imageio_ffmpeg
 src=d.parent/q['parentCut']
 read=lambda name:json.loads((src/name).read_text(encoding='utf8'))
 m=read('movie.json');data=read('lines.json');words=read('words.json')
 i=q['sceneIndex'];k=str(i);text=q['lines'][i];old=read('project.json')
 with wave.open(str(src/'voice.wav')) as w:audio=np.frombuffer(w.readframes(w.getnframes()),'<i2').copy()
 if any((text!=old['lines'][i],q['cast'][k]!=old['cast'][k],q['tones'][k]!=old.get('tones',{}).get(k,'auto'))):
    direct(q)
    row=data['lines'][i];s=row['start'];end=row['end'];row['text']=text
    lo=round(s*p.SR);hi=round(end*p.SR)
    x=p.perform_line(q,i,text)
    rate=len(x)/(hi-lo)
    if rate>1.45:raise ValueError('Line too long for this shot. Shorten it or edit the full script.')
    if rate>1 or rate<.94:
        result=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-f','f32le','-ar','24000','-ac','1','-i','-','-af',f'atempo={max(.86,rate)}','-f','f32le','-'],input=x.astype('<f4').tobytes(),capture_output=True,check=True)
        x=np.frombuffer(result.stdout,dtype='<f4')
    x=x[:hi-lo];audio[lo:hi]=0;audio[lo:lo+len(x)]=(np.clip(x,-.99,.99)*32767).astype('<i2')
    seg,_=p.recognizer().transcribe(p.resample_poly(x,2,3),language='en',word_timestamps=True,beam_size=2)
    heard=[(v.word.strip(),s+v.start,min(end,s+v.end)) for r in seg for v in r.words]
    tokens=text.split();pairs=p.align(tokens,heard,s,min(end,s+len(x)/p.SR))
    words=[v for v in words if v['line']!=i]+[dict(w=w,s=max(s,a),e=min(end,b),line=i) for w,(a,b) in zip(tokens,pairs)]
    words.sort(key=lambda w:w['line'])
 with wave.open(str(d/'voice.wav'),'wb') as w:
    w.setparams((1,2,p.SR,0,'NONE','NONE'));w.writeframes(audio.tobytes())
 for name,v in [('project.json',q),('words.json',words),('lines.json',data)]:
    (d/name).write_text(json.dumps(v),encoding='utf8')
 (d/'frames').mkdir(exist_ok=True)
 start=m['beats'][i]['start']-.07 if i else 0
 stop=m['beats'][i+1]['start']-.07 if i+1<len(m['beats']) else m['frames']/24
 for j in range(m['frames']):
    if start<=j/24<stop:continue
    f=src/'frames'/f'{j:05d}.jpg'
    if f.exists():
        try:os.link(f,d/'frames'/f.name)
        except OSError:shutil.copyfile(f,d/'frames'/f.name)

