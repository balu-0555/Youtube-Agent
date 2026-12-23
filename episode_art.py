from episode_audio import *
import imageio_ffmpeg,subprocess as sp,functools,random
from PIL import Image,ImageOps,ImageDraw,ImageFont
from math import sin,cos,pi
ff=imageio_ffmpeg.get_ffmpeg_exe()
gold='#ffbd67';white='#fcf5e7';mint='#75e2d5';ink='#081122';blue='#6486a4'
@functools.lru_cache(160)
def font(size,style):return ImageFont.truetype(['segoeuib.ttf','consolab.ttf','segoeui.ttf'][style],size)
def txt(g,x,y,s,size=26,c=white,style=0,a='mm',stroke=0):
    g.text((round(x),round(y)),s,font=font(size,style),fill=c,anchor=a,stroke_width=stroke,stroke_fill=ink)
def line(g,points,c=white,w=3):g.line(points,fill=c,width=w,joint='curve')
def dot(g,x,y,r,c):g.ellipse((x-r,y-r,x+r,y+r),fill=c)
def ease(u):return .5-.5*cos(pi*min(1,max(0,u)))
def grad(w,h,stops):
    rgb=np.array([[int(s[i:i+2],16) for i in (1,3,5)] for _,s in stops])
    return Image.fromarray(np.stack([np.interp(np.linspace(0,1,h),[p for p,_ in stops],k) for k in rgb.T],axis=1).astype('uint8')[:,None,:]).resize((w,h))
@functools.lru_cache(12)
def sky(w,h,city):
    im=grad(w,h,[(0,'#050c20'),(.38,'#233553'),(.68,'#b96253'),(.83,'#f8ac64'),(1,'#271f38')] if city else [(0,'#040a17'),(.57,'#10243a'),(1,'#080e20')])
    rng=random.Random(39);g=ImageDraw.Draw(im)
    for _ in range(780):
        x,y=rng.randrange(w),rng.randrange(h)
        if city and y>h*.45:continue
        r=rng.choice([0,0,1])
        dot(g,x,y,r,rng.choice(['#6e7c93','#5c6885','#b7bfd2']))
    return im
@functools.lru_cache(12)
def skyline(w,h,layer):
    im=Image.new('RGBA',(w,h));g=ImageDraw.Draw(im)
    rng=random.Random(layer+11)
    x=-2
    while x<w:
        size=rng.randrange(22,65)
        y=int(h*(.72+.063*layer))-rng.randrange(6,92)
        c=['#654254','#32293f','#101528'][layer]
        g.rectangle((x,y,x+size,h),c)
        if rng.random()>.45:g.rectangle((x+8,y-10,x+size-7,y),c)
        if rng.random()>.7:line(g,[(x+14,y-30),(x+14,y)],c,2)
        for yy in range(y+9,min(h,y+165),13):
            for xx in range(x+4,x+size-4,10):
                if rng.random()>.75:g.rectangle((xx,yy,xx+3,yy+4),rng.choice(['#f4a557','#aa795e','#dcbf87']))
        x+=size+rng.randrange(2,11)
    return im
def cityscape(im,offset=0):
    for j in range(3):im.alpha_composite(skyline(im.width+120,im.height,j),(-int(25+offset*(j+1)),0))
@functools.lru_cache(1)
def disk():
    _,z,tex,mask=cinema.globe()
    plate=Image.fromarray(np.clip(tex*(.59+.48*z**.3),0,255).astype('uint8'))
    return plate,mask
@functools.lru_cache(150)
def moonimg(r,warm,flatten):
    plate,mask=disk()
    im=ImageOps.colorize(plate,'#1e0e21' if warm else '#111525','#ffb565' if warm else '#fff7dc',mid='#e3783b' if warm else '#b4b7b7')
    im.putalpha(mask)
    return im.resize((2*r,round(2*r*flatten/100)),Image.Resampling.BICUBIC)
def moon(im,x,y,r,warm=False,flat=100):
    m=moonimg(round(r),warm,round(flat));im.paste(m,(round(x-r),round(y-m.height/2)),m)
def tower(g,x,y,h):
    w=h*.15
    g.polygon([(x-w,y),(x-w*.55,y-h*.75),(x+w*.55,y-h*.75),(x+w,y)],'#081121')
    g.rectangle((x-w*.7,y-h*.93,x+w*.7,y-h*.74),fill='#fdc66b',outline=ink,width=4)
    g.polygon([(x-w,y-h*.93),(x,y-h*1.08),(x+w,y-h*.93)],ink)
    line(g,[(x,y-h*.93),(x,y-h*.73)],ink,4)
def frame(w,h,tag,idx,u,t,continuity,line_text):
    v=w<h;x=w//2;y=505 if v else 349
    a=ease(u);b=ease(continuity);left=x-(142 if v else 245);right=x+(142 if v else 245)
    urban=tag in ('city','date','orange','flat','air','tower','towerfar','zoom','title')
    im=sky(w,h,urban).convert('RGBA');g=ImageDraw.Draw(im)
    if tag in ('city','high','date','title','air','orange','flat','space'):
        r=155 if v else 173
        mx=x if v else int(w*(.68 if tag in ('date','title','air','space') else .5))
        my=y+24-54*b
        if tag=='high':my=y-98-25*a;r=89
        if tag=='orange':
            my=y+55-185*b
            moon(im,mx,my,r,True)
            tmp=im.copy();moon(tmp,mx,my,r,False);im=Image.blend(im,tmp,b);g=ImageDraw.Draw(im)
        elif tag=='flat':
            f=100-19*ease(continuity*1.6)
            my=y-20+(100-f)*r/100
            moon(im,mx,my,r,True,f)
            for py in [y-20-r,y-20+r]:line(g,[(mx-r-40,py),(mx+r+40,py)],white,2)
            txt(g,mx,y-235,'REFRACTION   /   EXAGGERATED',19,mint,1)
        else:moon(im,mx,my,r,tag not in ['high','space'])
        if urban and tag!='flat':cityscape(im,26*b)
        if tag=='high':
            g.ellipse((-w,h*.81,w*2,h*2),fill='#172331',outline='#596586',width=3)
        if tag=='space':
            for j,c in enumerate(['#408aba','#72ccff','#14335a','#091c3a']):g.ellipse((-w,h*.7+j*5,w*2,h*2),fill=c)
        if tag in ['title','date','air','space']:
            labels={'title':('THE MOON','ILLUSION'),'date':('23 / 24 DEC','2026'),'air':('IS IT','THE AIR?'),'space':('NO CITY','IN SIGHT')}
            for j,s in enumerate(labels[tag]):txt(g,x if v else 315,(210 if v else 282)+j*(56 if v else 86),s,49 if v else 77,white if not j else gold,0,stroke=2)
    elif tag in ('pair','ruler','merge'):
        d=ease((continuity-.08)*1.55) if tag=='merge' else 0
        radius=95 if v else 134
        for j,cx in enumerate([left,right]):
            hx=round(cx+(x-cx)*d)
            hy=y+(1 if not j else -1)*round(48*(1-d))
            if tag!='merge':
                r=radius+(31 if v else 69)
                g.rounded_rectangle((hx-r,y-216,hx+r,y+216),14,fill=['#76414a','#101a32'][j],outline='#506078',width=2)
                txt(g,hx,y-171,['MOONRISE','LATER'][j],19 if v else 24,white,1)
                if not j:
                    for ix in range(hx-r+4,hx+r-20,23):g.rectangle((ix,y+175-20*sin(ix),ix+19,y+212),ink)
            moon(im,hx,hy,radius,not j)
            if tag=='ruler' or (tag=='merge' and j):
                end=hx-radius+round(2*radius*ease(u*2)) if tag=='ruler' else hx+radius
                line(g,[(hx-radius,hy),(end,hy)],mint,5)
                for xx in [hx-radius,end]:line(g,[(xx,hy-14),(xx,hy+14)],mint,4)
        if tag=='merge' and d>.93:txt(g,x,y+194,'SAME WIDTH',32,mint,1)
    elif tag=='camera':
        radius=113;moon(im,x,y,radius)
        for i in [-1,1]:
            for j in [-1,1]:
                px,py=x+i*258,y+j*178
                line(g,[(px-i*54,py),(px,py),(px,py-j*54)],white,5)
        if 'exposure' in line_text:
            overlay=Image.new('RGBA',im.size);dot(ImageDraw.Draw(overlay),x,y,radius,(255,255,235,int(250*(1-a))))
            im.alpha_composite(overlay)
        txt(g,x,y+215,'LOCK LENS   /   LOCK ZOOM' if 'exposure' not in line_text else 'EXPOSURE     -'+str(round(a*2,1))+' EV',24,gold,1)
        g.ellipse((x-22,y-22,x+22,y+22),outline=mint,width=2)
    elif tag=='earth':
        cy=y+313
        for rad,col in [(340,'#203e5e'),(317,'#2a5e8b'),(285,'#4e97b7'),(258,'#0d293f')]:dot(g,x,cy,rad,col)
        angle=ease(2*continuity-.72)*pi*.49
        sy=cy-258
        line(g,[(x,sy),(x+305*sin(angle),sy-305*cos(angle))],gold,5)
        dot(g,x,sy,8,white)
        txt(g,x,y-231,'PATH THROUGH AIR',26,mint,1)
        txt(g,x,y+130,'EARTH',28,white,1)
    elif tag in ('orbit','near'):
        rx=264 if v else 384;ry=int(rx*.65)
        g.ellipse((x-rx,y-ry,x+rx,y+ry),outline=blue,width=3)
        ex=x-95;dot(g,ex,y,48,'#397696');dot(g,ex-8,y-6,31,'#397b76')
        txt(g,ex,y+72,'EARTH',18,mint,1)
        th=pi+2*pi*b if tag=='orbit' else pi+(pi*a if 'farthest' in line_text else 0)
        xx=x+rx*cos(th);yy=y+ry*sin(th)
        line(g,[(ex,y),(xx,yy)],gold,2);moon(im,xx,yy,31)
        for i,word in enumerate(['PERIGEE','APOGEE']):txt(g,x+(2*i-1)*(rx-37),y-82,word,20,gold,1)
        txt(g,x,y+ry+49,'SCHEMATIC   /   NOT TO SCALE',17,white,1)
    elif tag in ('sizes','area'):
        r=99 if v else 145
        for j,cx in enumerate([left,right]):
            rr=round(r*(1+.14*j))
            moon(im,cx,y,rr)
            if tag=='area':
                g.rectangle((cx-rr,y-rr,cx+rr,y+rr),outline=gold,width=3)
                for l in range(1,1+int(9*ease(u*1.8))):
                    xx=cx-rr+2*rr*l/10
                    line(g,[(xx,y-rr),(xx,y+rr)],'#c99d65',1)
                    line(g,[(cx-rr,y-rr+2*rr*l/10),(cx+rr,y-rr+2*rr*l/10)],'#c99d65',1)
            else:line(g,[(cx-rr,y),(cx+rr,y)],mint,4)
            txt(g,cx,y+rr+40,['100','114'][j]+' px',27,white,1)
        txt(g,x,y-238,'1.14 × 1.14  ≈  1.30' if tag=='area' else 'EXTREMES   /   +14% WIDTH',26,gold,1)
    elif tag in ('rails','guide'):
        fade=1-ease(continuity*1.65) if tag=='guide' else 1
        tmp=im.copy();rail=ImageDraw.Draw(tmp)
        for l in range(21):
            s=((l+t*.45)%21/21)**2
            dy=y-230+470*s;dx=36+306*s
            line(rail,[(x-dx,dy),(x+dx,dy)],'#38516d',int(3+12*s))
        for k in [-1,1]:line(rail,[(x+30*k,y-230),(x+306*k,y+240)],'#97a8bc',7)
        im=Image.blend(im,tmp,fade);g=ImageDraw.Draw(im)
        for sign in [-1,1]:
            py=y+sign*125
            g.rounded_rectangle((x-112,py-12,x+112,py+12),7,gold)
        if tag=='guide':
            for xx in [x-112,x+112]:line(g,[(xx,y-150),(xx,y-150+300*ease(continuity*2))],mint,3)
            if continuity>.52:txt(g,x,y,'EQUAL',26,white,1)
    elif tag in ('tower','towerfar','zoom'):
        zoom=1+2*b if tag=='zoom' else 1
        ht=255*(1-.666*b) if tag=='towerfar' else (255 if tag=='tower' else 85*zoom)
        moon(im,x,y-64,74*zoom,True)
        base=y+201
        tower(g,x,base,ht)
        g.rectangle((0,base,w,h),ink)
        txt(g,x,base+37,{'tower':'NEAR POSITION','towerfar':'STEP BACK','zoom':'LONGER LENS'}[tag],22,mint,1)
    else:raise ValueError(tag)
    return im.convert('RGB')
