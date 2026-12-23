from casting import *
from scipy.signal import butter,sosfilt
from director import subtitles,txt,font,ff
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import subprocess as sp,bisect,math,random,sys,zipfile
# Each beat specifies the words, tempo, pitch contour, gain and breath after it.
delivery=[
[("My sister called and said she was trapped on the thirteenth floor.",1,[0,.25,.65,-.65],1,0)],
[("She's been missing for three years.",.94,[0,-.4,-.85],.93,0)],
[("I live on twelve.",.98,[0,.4,-.2],1,0)],
[("I can hear the rain hitting the roof right above my bed.",1.02,[0,.4,0,-.65],.97,0)],
[("Alex?",.96,[.3,1.2],1,.44),("There's a sign by the lift.",1.06,[.5,.2,-.2],1,.35),("It says thirteen.",.92,[0,.35,-.65],.98,0)],
[("Maya?",.92,[.55,1.9],1.09,.48),("Stay where you are!",1.08,[1.3,1.65,.2],1.12,0)],
[("In the lobby, the lift lit up.",1,[0,.35,-.4],1,.38),("Thirteen.",.88,[0,-.95],.94,.42),("Then twelve.",.97,[0,-.65],.95,0)],
[("As kids, we'd knock through the wall between our rooms.",1.03,[.1,.4,.05,-.35],.96,0)],
[("Three quick taps.",1.01,[.1,.6,0],1,.51),("Then two.",.92,[.05,-.55],.94,0)],
[("I tried it on the lift doors.",1,[.1,0,-.6],.97,0)],
[("Someone knocked back.",.9,[.15,0,-.9],.85,0)],
[("And there she was.",.93,[0,.35,-.6],.92,0)],
[("Same yellow coat.",.98,[.3,.1,-.25],.96,.44),("Same little scar on her lip.",.94,[.15,.35,-.6],.89,0)],
[("Alex?",.93,[.3,1.4],1.04,0)],
[("Maya,",1,[1.4,.75],1.12,.25),("I'm looking right at you!",1.07,[.75,1.65,1.25,.35],1.1,0)],
[("No,",.92,[.6,-.3],1,.35),("you're not.",.93,[0,-.8],.92,0)],
[("I'm still on thirteen.",.88,[.05,.55,-.25,-1],.95,0)]]
lines=[' '.join(b[0] for b in row) for row in delivery]
def build(d,narrator='bm_fable',maya='af_nicole'):
    d.mkdir(exist_ok=True,parents=True)
    q=dict(title='Floor 13 | Part 1 - The Call (Directed cut)',voice=narrator,theme='night-file',format='Short',speed=1,music='Drift',description='Original supernatural fiction. Would you trust the voice on the phone or the person in the lift?',cast={str(i):maya for i in [4,13,15,16]},delivery={str(i):v for i,v in enumerate(delivery)},pauses=dict(zip(map(str,range(17)),[.56,.69,.41,.58,.56,.65,.55,.45,.48,3.85,.98,.55,.68,.53,.72,.72,1.25])),lines=lines.copy(),script=chr(10).join(lines))
    import series_room as room
    room.direct(q,room.read(d/'direction.json') if (d/'direction.json').exists() else room.load())
    (d/'project.json').write_text(json.dumps(q,indent=2),encoding='utf8')
    p.record(d,q)
if __name__=='__main__' and sys.argv[1]=='voice':build(folder/'Earshot')

def portrait():
    im=Image.new('RGBA',(640,900));g=ImageDraw.Draw(im)
    def poly(c,*pts):g.polygon(pts,'#'+c)
    poly('17161e',226,900,236,517,415,511,431,900,360,900,320,654,290,900)
    poly('ffca4a',111,632,167,309,208,271,204,179,233,102,312,68,381,86,427,154,448,268,485,309,536,612,466,640,469,693,167,690,176,624)
    poly('aa620e',123,626,179,316,249,266,220,188,267,114,323,92,401,137,427,253,478,315,522,608,456,628,462,685,174,677,211,476)
    poly('4c280f',303,303,439,260,474,324,514,611,457,623,420,432,455,681,302,670)
    poly('e49915',228,312,305,374,298,643,189,661,231,478,206,448,244,451)
    poly('e49915',223,269,212,178,256,112,326,86,388,112,424,166,409,257,312,343)
    poly('17131a',219,247,231,169,263,121,319,99,378,125,406,172,420,289,311,345)
    poly('643d34',264,176,320,135,373,165,370,240,328,287,306,285,266,245)
    poly('d19a75',263,185,319,151,311,226,325,235,312,240,319,284,302,279,271,243)
    poly('281b20',258,195,280,190,309,204,281,209,262,203)
    poly('100e18',323,205,354,191,376,193,364,205,342,211)
    poly('120f18',227,265,244,163,293,122,340,129,295,174,271,180,250,291,250,223)
    poly('130f19',326,138,379,152,405,253,372,297,363,190)
    poly('4a2025',294,253,314,249,346,251,318,257)
    g.line((305,245,301,263),'#f6cc9d',3)
    for x in (288,349):g.ellipse((x,200,x+3,203),'#f5e4ca')
    g.line((313,345,311,669),'#1f1813',6)
    for y in range(381,657,50):g.ellipse((322,y,328,y+6),'#dfa547')
    return im

def render(d,preview=False):
    import moderngl
    data=json.loads((d/'lines.json').read_text(encoding='utf8'));rows=data['lines'];dur=data['duration']
    s=[r['start'] for r in rows];e=[r['end'] for r in rows]
    chunks=p.group(json.loads((d/'words.json').read_text(encoding='utf8')))
    starts=[a[0]['s']-.035 for a in chunks]
    thief=d.name=='VoiceThief'
    taps=[e[9]+x for x in (.06,.25,.44,.91,1.14)] if thief else [e[9]+x for x in (.14,.33,.52,1,1.2,2.02,2.21,2.4,2.88,3.08)]
    with wave.open(str(d/'voice.wav')) as f:
        rate=f.getframerate();a=np.frombuffer(f.readframes(f.getnframes()),'<i2')/32768.
    rng=np.random.default_rng(13)
    for i in ([4] if thief else [4,13,15,16]):
        b=a[int(rate*s[i]):int(rate*e[i])]
        b[:]=1.22*sosfilt(butter(3,[320,3600],fs=rate,btype='bandpass',output='sos'),b)+rng.normal(0,.004,len(b))
    def tone(at,hz,gain,decay,hiss=0):
        b=a[int(at*rate):int((at+min(6,7/decay))*rate)]
        x=np.arange(len(b))/rate
        b+=gain*np.exp(-decay*x)*(np.sin(6.283*hz*x)+.38*np.sin(9.51*hz*x)+hiss*rng.normal(size=len(x))*np.exp(-45*x))
    x=np.arange(len(a))/rate
    a+=.018*np.sin(6.283*55*x)*(.65+.35*np.sin(2*x))+.008*np.sin(6.283*83*x)
    for t in np.arange(.1,e[9],1.52):tone(t,47,.055,5)
    import scene_audio
    stem=scene_audio.apply(d,a,s,e,taps,rate)
    p.savewav(d/'foley.wav',stem)
    tone(s[11],49,.13,1);tone(s[15]-.2,70,.09,1)
    tone(e[16],42,.22,2,.22)
    # Early reflections distinguish Alex in the lobby from close-mic narration.
    for i in [5,14]:
        start=int(s[i]*rate);end=int(e[i]*rate)
        dry=a[start:end].copy()
        for delay,gain in [(.042,.16),(.082,.095),(.126,.046)]:
            offset=int(delay*rate)
            a[start+offset:end+offset]+=dry*gain
    a[-4800:]*=np.linspace(1,0,4800)
    p.savewav(d/'mix.wav',a*.94/max(1,max(abs(a))))
    c=moderngl.create_standalone_context()
    prog=c.program(vertex_shader='#version 330\nvoid main(){gl_Position=vec4((gl_VertexID==1?3.:-1.),(gl_VertexID==2?3.:-1.),0.,1.);}',fragment_shader=(folder/'hall.glsl').read_text(encoding='utf-8-sig'))
    fb=c.simple_framebuffer((720,1280));fb.use();va=c.vertex_array(prog,[])
    girl=portrait();tex=c.texture(girl.size,4,girl.tobytes());tex.build_mipmaps();tex.use();prog['res']=(720,1280)
    def frame(t):
        k=max(0,bisect.bisect_right(s,t)-1)
        zoom=5.7-t*.16
        if k==6:zoom=3.6-.94*min(1,(t-s[6])/3)
        if k>=7:zoom=4.5-.13*(t-s[7])
        if k>=11:zoom=3.25-.44*(t-s[11])
        if k>=12:zoom=max(.24,1.1-.29*(t-s[12]))
        if k>=13:zoom=4.1-.21*(t-s[13])
        if k>=15:zoom=max(.31,1.65-.43*(t-s[15]))
        for key,v in dict(t=t,shift=min(.23,zoom*.065)*math.sin(.62*t),zoom=zoom,door=min(1,max(0,(t-e[10])*1.06)),flash=.7*any(0<t-u<.08 for u in taps),panic=float(k>=13)).items():prog[key]=float(v)
        va.render(vertices=3)
        im=Image.frombytes('RGB',fb.size,fb.read(components=3,alignment=1),'raw','RGB',0,-1)
        g=ImageDraw.Draw(im)
        def label(y,a,n,col='#fff1d9',small=False,x=360):txt(g,(x,y),a,font('night-file',n,small),col)
        twelve=next((w['s'] for chunk in chunks for w in chunk if w['line']==6 and 'twelve' in w['w'].lower()),e[6]-.4)
        num=13 if t<twelve else max(1,12-int(max(0,t-e[6])*1.35))
        if k<6:num=1
        if k==6 and t<next((w['s'] for chunk in chunks for w in chunk if w['line']==6 and 'thirteen' in w['w'].lower()),s[6]+2):num=1
        if thief:
            num=13 if t<s[6]+.52 else 12
        label(559-1058/zoom,'%02d'%num,int(176/zoom),'#ff6046',True)
        if k in ((0,3,4) if thief else (0,4,5,13)):
            im=im.filter(ImageFilter.GaussianBlur(6));g=ImageDraw.Draw(im)
            y=int(274+10*math.sin(t*3))
            g.rounded_rectangle((147,y,573,y+786),60,'#06090d','#879398',4)
            g.rounded_rectangle((162,y+15,558,y+770),48,'#12242d')
            label(y+102,'INCOMING CALL' if k in (0,3) else 'CONNECTED',23,'#82c7bb',True)
            label(y+189,'Maya',69)
            label(y+257,'mobile',26,'#96adaa',True)
            for j in range(35):
                h=5+39*abs(math.sin(j*7+t*5)*math.sin(.16*j+t*4))
                g.line((207+j*9,y+399-h,207+j*9,y+399+h),'#75cccc',4)
            g.ellipse((312,y+526,408,y+622),'#2da976' if k in (0,3) else '#cc4039')
            g.arc((334,y+563,386,y+603),202,338,'white',9)
        elif k in (2,3) and not thief:
            g.rounded_rectangle((92,245,628,852),18,'#13242a','#967957',4)
            label(320,'RESIDENT DIRECTORY',36,'#e9c592',True)
            g.line((138,377,582,377),'#967957',3)
            label(440,'12    TOP FLOOR',43,'#ffbf56',True)
            label(523,'      A. MORGAN',32,'#efe5c9',True)
            label(646,'11    FLATS 41-44',35,'#abbcbc',True)
            label(740,'10    FLATS 37-40',35,'#abbcbc',True)
        elif k==1 or (thief and k==2):
            g.rectangle((110,212,610,881),'#e3d6b9')
            label(290,'MISSING',80,'#922820')
            g.rectangle((155,355,565,746),'#726550')
            pic=girl.crop((115,40,525,431));im.paste(pic,(155,355),pic)
            label(807,'MAYA  /  AGE 22',34,'#211e21',True)
        elif 7<=k<=8:
            g.rectangle((60,300,660,828),'#e6ca97')
            g.line((97,510,351,350,617,505,615,738,99,738,97,510),'#7f472d',7)
            g.line((356,357,356,738),'#694736',9)
            for x0,name,col,h in [(226,'Alex','#213950',1),(489,'Maya','#a15a17',-1)]:
                label(780,name,34,col,True,x0)
                g.ellipse((x0-34,501,x0+34,569),outline=col,width=6)
                g.line((x0,570,x0,651,x0-49,716),col,6);g.line((x0,651,x0+43,709),col,6)
                g.line((x0-h*55,624,x0,596,x0+h*78,554,x0+h*112,557),col,6)
        if thief and k==2:
            poster=im.crop((110,212,611,882)).convert('RGBA')
            u=min(1,(t-s[2])/(s[3]-s[2]))
            g.rectangle((109,211,612,883),'#192529')
            paper=poster.rotate(-12*u,resample=Image.Resampling.BICUBIC,expand=True)
            im.paste(paper,(110-int(40*u),212+int(1100*u**3)),paper)
        if thief and t>s[15]+.58:
            g.rectangle((0,0,720,1280),'#111c23')
            g.rectangle((67,0,653,1116),'#08090d','#393732',8)
            g.rectangle((86,0,632,1096),'#362928')
            for inset in [112,121]:
                g.rectangle((inset,84,720-inset,1026),outline='#1d171a',width=5)
            g.rounded_rectangle((253,296,467,410),10,'#16171a','#997449',4)
            label(350,'12 A',60,'#ffe1aa',True)
            label(469,'MORGAN',27,'#cfaf7d',True)
            g.ellipse((343,529,377,563),'#080b0e','#ab8350',5)
            g.ellipse((500,699,570,769),'#9f805a','#402e23',8)
            g.line((536,734,417,734),'#ceaa77',19)
            g.rectangle((86,1096,632,1105),'#ffd196')
            if t>s[16]+.4:
                for x in (233,375):g.rectangle((x,1096,x+87,1105),'#231d22')
            if k==16:
                pic=girl.crop((110,65,516,484)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                im.paste(pic,(-160,569),pic)
        if e[9]<t<s[10] and thief:
            back=t>taps[3]-.16
            label(401,'INSIDE THE LIFT' if back else 'ALEX',27,'#ffcc80',True)
            for j,u in enumerate(taps[3:] if back else taps[:3]):
                xx=(321 if back else 282)+j*78
                g.ellipse((xx-16,533,xx+16,565),'#ffba45' if t>=u else '#121a22',outline='#beae93',width=2)
        if e[9]<t<s[10] and not thief:
            back=t>taps[5]-.17
            label(401,'INSIDE THE LIFT' if back else 'ALEX',27,'#ffcc80',True)
            for j,u in enumerate(taps[5:] if back else taps[:5]):
                xx=215+j*60+50*(j>=3)
                g.ellipse((xx-16,533,xx+16,565),'#ffba45' if t>=u else '#121a22',outline='#beae93',width=2)
        j=bisect.bisect_right(starts,t)-1
        if j>=0 and t<=chunks[j][-1]['e']+.14:subtitles(im,'night-file',chunks[j],t,True)
        if t>e[16]+.09:
            g.rectangle((0,0,720,1280),'#060b0e');label(565,'FLOOR 13',112,'#ff6344');label(670,'END OF PART 01',32,'#e1c9b3',True)
        return im
    if preview:
        sheet=Image.new('RGB',(900,640))
        for i,t in enumerate([1,3,5,13,16,21,26.8,29.6,32,37]):
            sheet.paste(frame(t).resize((180,320)),(i%5*180,i//5*320))
        sheet.save(folder/'test.jpg');return


    cover=frame(s[11]+.99)
    g=ImageDraw.Draw(cover)
    txt(g,(360,165),'FLOOR 13',font('night-file',102),'#ff6437',sw=3)
    cover.save(d/'cover.png');cover.save(d/'thumbnail.jpg',quality=94)
    with sp.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','-','-i',str(d/'mix.wav'),'-af','loudnorm=I=-16:TP=-2:LRA=8','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','17','-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(d/'video.mp4')],stdin=sp.PIPE) as proc:
        for i in range(math.ceil(dur*24)):proc.stdin.write(frame(i/24).tobytes())
    if proc.returncode:raise RuntimeError('Encoding failed')
    sp.run([ff,'-v','error','-xerror','-i',str(d/'video.mp4'),'-f','null','-'],check=True)
    q=json.loads((d/'project.json').read_text(encoding='utf8'))
    for name in ['youtube','upload','instagram','tiktok']:
        (d/(name+'.txt')).write_text(q['title']+'\n\n'+q['description']+'\n#Floor13 #Mystery #ShortFilm',encoding='utf8')
    (d/'credits.txt').write_text('Original story and graphics. Effects generated locally with Leonxlnx/Earshot (MIT). Synthetic voices via local Kokoro. Alex / '+q['voice']+'  Maya / '+q['cast']['4'])
    with zipfile.ZipFile(d/'package.zip','w') as z:
        for name in 'video.mp4 thumbnail.jpg captions.srt youtube.txt instagram.txt tiktok.txt credits.txt'.split():z.write(d/name,name)
if __name__=='__main__' and sys.argv[1] in ('render','recast'):
    d=folder/'Earshot'
    if sys.argv[1]=='recast':
        d=Path(sys.argv[2]);build(d,*sys.argv[3:5])
    render(d)

