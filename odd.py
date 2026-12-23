"""Illustrated short films and reusable camera direction for Studio."""
from pathlib import Path
import json,functools,math,random,re
from PIL import Image,ImageDraw,ImageOps,ImageEnhance
plates=Path('OddHourStories/plates')
titles=['The Last Fare','Which Twin Came Home?']
tags=['coin toll hand payment','father dad truck driver booth','coffin funeral buried death','palm coin drilled hole','mirror headlights pointed warned','bus coach approaching','red button stop brake','river collapse bridge fell','empty barrier road rain','driver woman passenger','back seat aisle passengers','goodbye wave father window','ribbon brass key','victorian house mansion','attic trunk mother chest','wood floorboard candle','diary red book','photo twins sisters photograph','stairs basement staircase','locked door light cellar','keyhole lock turned','beds bedroom quilts','covered mirror sheet','reflection smiled twin']
tags.extend(['phone bedside call','forest trees woods','clock time midnight','hallway corridor','envelope letter','silhouette shadow','city skyline','police mirror','screen monitor camera'])
films=[
[(0,"[rain] A dead man paid my toll last night."),
 (1,"I nearly dropped the coin when he smiled. It was Dad."),
 (2,"We buried him six years ago, with that coin in his hand."),
 (3,"See that hole? I drilled it for his key ring."),
 (4,"He pointed at the headlights behind him."),
 (5,"[Urgent, 0.15, hum] Whatever you do, son, don't let that bus through."),
 (6,"[slide] I hit the emergency stop."),
 (7,"[Stunned, 0.32, hit] Three seconds later, the bridge gave way."),
 (9,"The driver waved me over."),
 (10,"[Confiding, 0.2] Maya: Could you thank the man in the back?"),
 (11,"[Hushed, 0.65, rain] Maya: He's been asking me to stop since we left the station.")],
[(17,"[Confiding] Maya: Mum always said I was an only child. That's me on the left."),
 (13,"[rain] Maya: After her funeral, I went back to the house."),
 (14,"Maya: I was dragging her trunk across the attic"),
 (15,"[slide] Maya: when a floorboard came loose."),
 (16,"Maya: Underneath was her diary. That photograph was inside."),
 (12,"Maya: She'd tied a key to the last page."),
 (18,"[Hushed] Maya: Downstairs, someone was humming my bedtime song."),
 (19,"[knock] Maya: I knocked on the cellar door. The humming stopped."),
 (20,"[slide] Maya: The key fit."),
 (21,"Maya: Two beds. Both still warm."),
 (22,"[pulse] Maya: I pulled the sheet off the mirror."),
 (23,"[Stunned, 0.55] Maya: I didn't smile. She did.")]]
def film(index):
    lines=films[index]
    return dict(title=titles[index],topic=titles[index],script='\n'.join(line for n,line in lines),
        story={str(i):'plate-'+str(n) for i,(n,line) in enumerate(lines)},genre='fiction',structure='Standalone',part='1',voice='bm_fable',roles='Alex=bm_fable\nMaya=af_nicole',speed='1.0',format='Short',direction='Auto',directionSetting='Auto',effects='Auto',theme='night-file',music='Drift',hook=titles[index],description=['A toll collector has three seconds to trust a visitor he buried six years ago.','A family photograph. Two identical faces. Only one daughter.'][index]+' Original fiction by Odd Hour Stories.')
@functools.lru_cache(6)
def plate(n):
    sheet,j,cols=(n//4,n%4,2) if n<12 else (3+(n-12)//6,(n-12)%6,3)
    if n>=24:sheet,j,cols=5,n-24,3
    with Image.open(plates/(str(sheet)+'.png')) as src:
        w,h=src.width/cols,src.height/(3 if sheet==5 else 2)
        a,b=j%cols,j//cols
        return src.crop((round(a*w)+5,round(b*h)+5,round((a+1)*w)-5,round((b+1)*h)-5)).convert('RGB')
def shot(img,size,i,u,t,rain=False):
    w,h=size;u=min(1,max(0,u));smooth=u*u*(3-2*u)
    zoom=1.03+.083*(smooth if i%3!=1 else 1-smooth)
    scale=max(w/img.width,h/img.height)*zoom
    bw,bh=w/scale,h/scale
    x=(img.width-bw)*(.5+.22*math.sin(i*2.1)*(2*u-1))
    y=(img.height-bh)*(.45+.12*math.cos(i*2.1)*(2*u-1))
    im=img.resize((w,h),Image.Resampling.BICUBIC,box=(x,y,x+bw,y+bh))
    if rain:
        g=ImageDraw.Draw(im,'RGBA')
        rand=random.Random(i*137)
        for k in range(125):
            speed=rand.uniform(.6,1.6)
            px=(rand.random()*w-75*t*speed)%w;py=(rand.random()*h+860*t*speed)%h
            g.line((px,py,px-2*speed,py+23*speed),(203,223,240,int(26*speed)),1)
    return im
def plate_frame(mode,size,i,u,t):
    n=int(mode[6:])
    return shot(plate(n),size,i,u,t,n in {0,1,4,5,7,8,11,13})

