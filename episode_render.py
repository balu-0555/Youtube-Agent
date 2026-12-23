from episode_art import *
from PIL import ImageEnhance
import shutil,zipfile
titles=['Why the Moon Looks Huge at the Horizon (Even Without a Supermoon)','Which Moon Is Bigger? Try This Two-Photo Test','The Secret Behind Giant Moon Photos','Which Gold Bar Looks Longer?','14% Wider, 30% Brighter. How?']
headers=['THE MOON ILLUSION','WHICH IS BIGGER?','THE GIANT MOON TRICK','WHICH IS LONGER?','SUPERMOON MATH']
subjects=['city','pair','zoom','rails','sizes']
links="""NASA • The Moon illusion
https://science.nasa.gov/solar-system/moon/the-moon-illusion-why-does-the-moon-look-so-big-sometimes/
NASA • Supermoons
https://science.nasa.gov/moon/supermoons/
EarthSky • Atmospheric refraction
https://earthsky.org/astronomy-essentials/refraction-distortion-moon-sun-near-horizon/
December 2026 • Space.com
https://www.space.com/stargazing/decembers-full-moon-is-the-biggest-of-2026-but-will-you-notice-the-difference
Ponzo illusion • UC Irvine
https://ocw.uci.edu/upload/files/lecture030614.pdf
Camera position and focal length
https://photojourneys.ca/2026/01/how-to-photograph-the-full-moon/
Lunar texture • NASA’s Scientific Visualization Studio / Ernie Wright / LRO / LROC / GSFC / Arizona State University
https://svs.gsfc.nasa.gov/4720/"""
chapters={0:'The two Moons',8:'Try the camera test',17:'What air does to moonlight',26:'How supermoons work',38:'The railway illusion',49:'The giant Moon photography trick'}
copy=['Why does the Moon look huge at moonrise, then shrink overhead? Bring a camera and try the experiment during the December 23–24, 2026 supermoon or any clear moonrise. Then see how a photographer can make a giant Moon appear on purpose.','Take two photos a few hours apart using the same lens and zoom. How close were your measurements? #MoonIllusion #Astronomy','A long lens is only half the story. Watch what happens to the tower when the photographer steps back. #Photography #Moon','Choose the top or bottom bar before the lines appear. Did your answer change? #OpticalIllusion #Science','The comparison that matters is closest versus farthest. Save this for the next supermoon. #Supermoon #Space']
def captions(rows,v):
    out=[]
    for start,end,s in rows:
        chunks=[];part=''
        for word in s.split():
            val=(part+' '+word).strip()
            if part and len(val)>(29 if v else 62):chunks.append(part);part=word
            else:part=val
        chunks.append(part)
        if len(chunks)>1 and len(chunks[-1])<8:
            old=chunks[-2].split()
            if len(old)>3:chunks[-2]=' '.join(old[:-2]);chunks[-1]=' '.join(old[-2:])+' '+chunks[-1]
        weights=[len(l.split())+.5 for l in chunks];t=start
        for j,c in enumerate(chunks):
            endt=t+(end-start)*weights[j]/sum(weights)
            out.append((t,endt,c));t=endt
    return out
def cover(d,num):
    im=sky(1280,720,True).convert('RGBA')
    moon(im,904,337,291,True);cityscape(im,12)
    shade=Image.new('RGBA',im.size,ink);shade.putalpha(Image.fromarray(np.repeat(np.clip(255-np.arange(1280)*.33,0,255).astype('uint8')[None,:],720,axis=0)))
    im.alpha_composite(shade);g=ImageDraw.Draw(im)
    txt(g,66,119,'S E C O N D   /   L O O K',26,mint,1,'lm')
    words=[['WHY SO','HUGE?'],['WHICH IS','BIGGER?'],['GIANT','MOON'],['TRUST','YOUR EYES?'],['14% OR','30%?']][num]
    for j,word in enumerate(words):txt(g,59,275+j*145,word,128 if len(word)<7 else 87,white if not j else gold,0,'lm',2)
    im.convert('RGB').save(d/'thumbnail.jpg',quality=95)
    im=frame(720,1280,subjects[num],0,.7,1,.87,'');g=ImageDraw.Draw(im)
    g.rectangle((0,798,720,1280),ink)
    cinema.typeset(g,(360,920),headers[num],600,220,64)
    txt(g,360,183,'S E C O N D   /   L O O K',25,mint,1)
    im.resize((1080,1920),Image.Resampling.LANCZOS).save(d/'cover.png')
def make(name):
    d=root/name;num=names.index(name);v=num!=0
    script=read(name);rows=json.loads((d/'rows.json').read_text())
    assert [s for _,_,s in rows]==[s for _,s in script]
    w,h=(720,1280) if v else (1280,720)
    cover(d,num)
    caps=captions(rows,v)
    (d/'captions.srt').write_text(''.join(f'{j+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n' for j,(a,b,s) in enumerate(caps)),encoding='utf8')
    info=copy[num]+'\n\n'
    if not v:
        info+='\n'.join(stamp(rows[i][0])[3:8]+' '+label for i,label in chapters.items())+'\n\n'
    credits='Original illustrations, simulated views and music by Second Look. Local AI narration with Kokoro. Diagrams are illustrative.\n'+links
    info+=credits
    project=dict(title=titles[num],format='Short' if v else 'Wide',topic='Moon illusion',theme='Lunar',speed=1.04 if v else .98,voice='af_heart',music='Drift' if num in [0,1,3] else 'Pulse',script='\n'.join(s for _,s in script),description=info,scene_tags=[t for t,_ in script])
    for f,s in [('youtube',titles[num]+'\n\n'+info),('upload',titles[num]+'\n\n'+info),('instagram',copy[num]+'\n\nAI narration • Moon map NASA SVS / LROC / ASU'),('tiktok',copy[num]+'\nAI voice • NASA SVS lunar texture'),('credits',credits)]:
        (d/(f+'.txt')).write_text(s,encoding='utf8')
    (d/'project.json').write_text(json.dumps(project,indent=2))
    fps=24 if v else 12
    p=sp.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i',str(d/'mix.wav'),'-c:v','libx264','-preset','veryfast','-threads','4','-crf','16','-r','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',str(d/'video.mp4')],stdin=sp.PIPE)
    cap=0
    for i,(tag,s) in enumerate(script):
        a,b,_=rows[i];lo=hi=i
        while lo>0 and script[lo-1][0]==tag:lo-=1
        while hi<len(rows)-1 and script[hi+1][0]==tag:hi+=1
        print(name,i,tag,flush=True)
        for k in range(round(a*fps),round(b*fps)):
            t=k/fps
            u=(t-a)/(b-a)
            z=(t-rows[lo][0])/(rows[hi][1]-rows[lo][0])
            im=frame(w,h,tag,i,u,t,z,s);g=ImageDraw.Draw(im)
            if v:
                g.rectangle((0,788,w,h),ink)
                txt(g,341,141,headers[num],26,gold,1,stroke=2)
                while cap<len(caps)-1 and caps[cap][1]<=t:cap+=1
                cinema.typeset(g,(338,909),caps[cap][2],545,188,46)
                txt(g,338,1051,'S E C O N D   /   L O O K',19,mint,1)
            else:
                chapter=max(j for j in chapters if j<=i)
                txt(g,45,39,'SECOND LOOK    /    01',20,mint,1,'lm',1)
                txt(g,w-44,39,chapters[chapter].upper(),20,white,1,'rm',1)
                line(g,[(0,h-4),(round(w*t/rows[-1][1]),h-4)],gold,5)
            if t<.33 or rows[-1][1]-t<.52:im=ImageEnhance.Brightness(im).enhance(min(1,t/.33,(rows[-1][1]-t)/.52))
            p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():raise RuntimeError('Video encode failed')
    sp.run([ff,'-v','error','-xerror','-i',str(d/'video.mp4'),'-f','null','-'],check=True)
    with zipfile.ZipFile(d/'package.zip','w') as z:
        for f in d.iterdir():
            if f.suffix in ['.txt','.mp4','.srt','.jpg','.png','.json'] or f.name=='voice.wav':z.write(f,f.name)
    dest=Path('exports')/('secondlook01'+name)
    dest.mkdir(exist_ok=True)
    for f in d.iterdir():
        if f.name!='mix.wav':shutil.copy2(f,dest/f.name)
    (dest/'status').write_text('Ready')
    print('DONE',name,rows[-1][1],flush=True)
if __name__=='__main__':
    for name in sys.argv[1:]:make(name)
