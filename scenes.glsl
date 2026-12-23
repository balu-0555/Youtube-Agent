#version 330
uniform vec2 res;
uniform float t,u,shot,variant;
uniform int scene;
uniform sampler2D lunar;
out vec4 outColor;
const float PI=3.14159265;
const vec3 amber=vec3(1.,.52,.16);
float hash(vec2 p){
    vec3 v=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float fb(vec2 p){
    return noise(p)*.53+noise(p*2.12)*.27+noise(p*4.32)*.13+noise(p*8.2)*.07;
}
float sat(float x){return clamp(x,0.,1.);}
float ease(float x){return smoothstep(0.,1.,x);}
vec3 rayO,rayD;float zhit;vec3 col;
float sphere(vec3 ro,vec3 rd,float r){
    float b=dot(ro,rd),c=dot(ro,ro)-r*r,h=b*b-c;
    return h<0.?1.e5:-b-sqrt(h);
}
vec3 disk(vec3 n,float light){
    vec2 tex=vec2(.5+atan(n.x,n.z)/(2.*PI),.5-asin(clamp(n.y,-1.,1.))/PI);
    float albedo=texture(lunar,tex).r;
    float bump=texture(lunar,tex+vec2(.001,.0008)).r-albedo;
    vec3 sun=normalize(vec3(sin(light),.09,cos(light)));
    return vec3(1.,.95,.87)*clamp((albedo+1.35*bump)*1.55,.16,1.22)*(.07+.94*pow(max(.0,dot(n,sun)),.42));
}
vec3 sky(vec3 rd,vec3 md,float r,bool dark){
    float y=rd.y;
    vec3 high=vec3(.016,.035,.092),low=vec3(.945,.385,.212);
    if(variant==1.){low=vec3(.95,.64,.36);high=vec3(.012,.13,.23);}
    if(variant==2.){low=vec3(1.,.87,.55);high=vec3(.05,.45,.76);}
    vec3 base=mix(high,low,exp(-max(y,0.)*10.));
    base+=vec3(.18,.115,.18)*exp(-abs(y-.11)*13.);
    if(dark)base=vec3(.009,.018,.045)+vec3(.04,.085,.12)*pow(fb(rd.xy*5.+2.),3.);
    vec2 stars=rd.xy*430.;
    base+=step(.995,hash(floor(stars)))*pow(max(0.,1.-length(fract(stars)-.5)*2.),3.)*.95*smoothstep(0.,.21,dark?.35:y);
    float m=length(rd-md)/r;
    vec3 tone=dark?vec3(.95,.98,1.):mix(vec3(1.,.55,.22),vec3(1.,.97,.89),smoothstep(.045,.45,md.y));
    base+=tone*(.27*exp(-abs(m-1.)*4.)+.19*exp(-m*.8));
    float h=sphere(-md,rd,r);
    if(h<4.)base=disk(normalize(rd*h-md),.075)*tone*1.2;
    if(!dark){
        float cloud=fb(vec2(rd.x*6.+t*.012,rd.y*55.+4.));
        base=mix(base,vec3(.19,.16,.24)+.16*low,smoothstep(.57,.86,cloud)*.64);
        float hill=.007+.024*fb(vec2(rd.x*24.,.7))+.007*sin(rd.x*25.);
        if(y<hill)base=mix(vec3(.17,.13,.22),vec3(.39,.24,.3),sat(y*38.));
    }
    return base;
}
void towerPart(float low,float high,float radius,float slope,vec3 paint,int kind){
    vec3 o=rayO,d=rayD;
    float r=radius+(o.y-low)*slope;
    float a=dot(d.xz,d.xz)-slope*slope*d.y*d.y;
    float b=dot(o.xz,d.xz)-r*slope*d.y;
    float c=dot(o.xz,o.xz)-r*r;
    float delta=b*b-a*c;
    if(delta<0.)return;
    float z=(-b-sqrt(delta))/a;
    vec3 p=o+z*d;
    if(p.y<low||p.y>high||z>zhit||z<=0.)return;
    zhit=z;
    vec3 n=normalize(vec3(normalize(p.xz).x,-slope,normalize(p.xz).y));
    float angle=atan(p.x,p.z);
    float key=sat(dot(n,normalize(vec3(-.95,.35,.32))));
    float rim=pow(1.-sat(dot(-d,n)),2.);
    float grain=fb(vec2(angle*31.,p.y*22.));
    vec3 material=paint;
    if(kind==1){
        if((p.y>4.6&&p.y<6.15)||(p.y>8.55&&p.y<9.4))material=vec3(.78,.085,.044);
        if(abs(angle)<.12&&abs(fract((p.y-.1)/2.25)-.45)<.126)material=vec3(.05,.062,.09);
        if(abs(angle-.55)<.15&&p.y<3.)material=vec3(.09,.09,.105);
        if(fract(p.y*3.2)<.045)material*=.84;
    }
    col=material*(vec3(.21,.26,.41)+vec3(1.18,.71,.37)*key)*(.84+.23*grain)+rim*amber*.6;
    if(kind==2){
        float bars=step(.11,fract(angle*1.64+.55));
        col=mix(vec3(.04,.035,.042),vec3(1.8,1.09,.39)*(1.+.2*sin(t)),bars);
    }
    if(kind==3)col=vec3(.045,.042,.066)*(.55+grain*1.4)+key*vec3(.18,.12,.09)*grain;
}
vec3 lighthouse(vec3 o,vec3 d,vec3 bg){
    rayO=o;rayD=d;zhit=1000.;col=bg;
    vec3 iron=vec3(.09,.105,.14);
    towerPart(-.15,1.65,8.,-2.6,iron,3);
    towerPart(1.58,1.89,3.85,0.,iron,0);
    towerPart(1.85,10.,1.93,-.09,vec3(.87,.87,.83),1);
    towerPart(9.84,10.25,1.23,1.,iron,0);
    towerPart(10.22,10.46,1.69,0.,iron,0);
    towerPart(10.46,11.82,1.016,0.,iron,2);
    towerPart(11.8,12.,1.42,0.,iron,0);
    towerPart(12.,12.85,1.4,-1.57,vec3(.51,.085,.05),0);
    towerPart(12.75,13.68,.058,0.,iron,0);
    vec3 lamp=vec3(0.,11.12,0.)-o;
    vec3 v=d*length(lamp)-lamp;
    float beam=dot(normalize(vec2(cos(t*.8),sin(t*.8))),vec2(1,0));
    col+=amber*(exp(-length(v)*.9)*1.3+.15*exp(-abs(v.y)/(.05+abs(v.x)*.085)-abs(v.x)*.09)*(.45+.55*abs(beam)));
    return col;
}
vec3 coast(vec2 uv,float dist,float zoom,float sweep,float az){
    vec3 o=vec3(sin(az)*dist,3.,cos(az)*dist);
    vec3 fw=normalize(vec3(0.,7.25,0.)-o);
    vec3 right=normalize(cross(fw,vec3(0.,1.,0.)));
    vec3 up=cross(right,fw);
    if(scene==2){fw=normalize(mix(fw,normalize(vec3(-.034,.101,-1.)),ease(u)));right=normalize(cross(fw,vec3(0.,1.,0.)));up=cross(right,fw);}
    vec3 rd=normalize(fw+(.72/zoom)*(uv.x*right+uv.y*up));
    vec3 md=normalize(vec3(sweep,.101,-1.));
    float r=.051;
    vec3 bg=sky(rd,md,r,false);
    if(rd.y<-.00001){
        float depth=-o.y/rd.y;vec3 p=o+depth*rd;
        vec2 wave=vec2(p.x*.80,p.z*3.25+t*1.6);
        float ripple=(fb(wave)+.26*noise(wave*4.-t))-.62;
        vec3 reflected=normalize(vec3(rd.x+ripple*.097,-rd.y+ripple*.105,rd.z));
        float shine=exp(-abs(reflected.x-md.x)*28.)*sat(ripple*4.+.35);
        bg=mix(vec3(.018,.065,.111),sky(reflected,md,r,false),.27)+amber*shine*(.57+.2*sin(p.z));
        bg+=.07*noise(wave);
        if(depth<dist-7.)return bg;
    }
    return lighthouse(o,rd,bg);
}
vec3 city(vec2 uv,float lift){
    vec3 rd=normalize(vec3(uv*.62+vec2(.0,.158),-1.));
    vec3 md=normalize(vec3(.016,.145+lift*.15,-1.));
    vec3 c=sky(rd,md,.114,false);
    for(int i=0;i<3;i++){
        float f=float(i);
        float a=(uv.x+t*.007*(f+1.))*(23.-5.*f);
        float id=floor(a);float h=hash(vec2(id,4.+f));
        float roof=-.14+h*.14-.086*f;
        if(uv.y<roof&&fract(a)<.956){
            vec2 tile=vec2(fract(a)*5.,(uv.y-roof)*55.);
            c=vec3(.05,.065,.12)+.055*(2.-f)+.02*h;
            c+=step(.73,hash(floor(tile)+id))*step(.5,fract(tile.x))*step(.48,fract(tile.y))*amber*.82;
        }
    }
    return c;
}
vec3 rail(vec2 uv,float hide){
    vec3 rd=normalize(vec3(uv.x,uv.y-.32,-1.1));
    vec3 c=mix(vec3(.035,.072,.12),vec3(.2,.34,.41),sat(.5-uv.y));
    if(rd.y<0.){
        vec3 p=vec3(0.,1.9,0.)-rd*1.9/rd.y;
        float x=abs(p.x);
        vec3 stone=vec3(.1,.126,.16)*(.6+noise(p.xz*30.)*.38);
        if(x<1.17&&fract(p.z*1.42+t*.38)<.33)stone=vec3(.24,.165,.12);
        if(abs(x-.76)<.068)stone=vec3(.69,.74,.76)*(.5+.45*step(x,.77));
        c=mix(stone,c,1.-exp(-.039*length(p)));
    }
    c=mix(c,vec3(.026,.06,.11),hide);
    float y=abs(uv.y-.04);
    if(abs(y-.146)<.014&&abs(uv.x)<.128)c=amber*1.2;
    if(abs(abs(uv.x)-.128)<.002&&y<.19)c=mix(c,vec3(.24,.96,.76),hide);
    return c;
}
vec3 orbit(vec2 uv){
    vec3 o=vec3(.32*sin(t*.36),.28,2.25);
    vec3 d=normalize(vec3(uv,-1.15));
    vec3 c=sky(d,normalize(vec3(.268+.04*cos(t*.37),.15+.035*sin(t*.37),-1.)),.055,true);
    vec3 center=vec3(-.25,-.26,0.);
    float z=sphere(o-center,d,.55);
    if(z<10.){
        vec3 n=normalize(o+z*d-center);
        vec2 a=vec2(atan(n.x,n.z)+t*.06,asin(n.y));
        float continent=fb(a*5.);
        c=mix(vec3(.008,.11,.31),vec3(.15,.38,.26),smoothstep(.48,.59,continent));
        c=mix(c,vec3(.95),smoothstep(.57,.72,fb(a*19.+.4)));
        c*=.125+max(0.,dot(n,normalize(vec3(-.8,.5,.28))));
        c+=vec3(.14,.55,.98)*pow(1.-max(0.,dot(n,-d)),3.);
    }
    return c;
}
void main(){
    vec2 uv=(gl_FragCoord.xy-.5*res)/min(res.x,res.y);
    if(res.y>res.x)uv.y-=.135;
    float k=ease(u);vec3 c;
    if(scene==0)c=coast(uv,96.,3.,-.031,.029*sin(.55*t));
    else if(scene==1)c=coast(uv,32.,1.,-.034,-.09+.005*sin(t*.45));
    else if(scene==2)c=coast(uv,32.,1.+k*4.,-.034,-.09);
    else if(scene==3)c=coast(uv,32.+64.*k,1.,-.034,-.09*(1.-k));
    else if(scene==4)c=coast(uv,96.,1.,-.034,0.);
    else if(scene==5)c=coast(uv,96.,1.+2.*k,-.034,0.);
    else if(scene==6)c=coast(uv,96.,3.,-.034,0.);
    else if(scene==7){
        bool wide=res.x>res.y;
        vec2 p=wide?vec2(uv.x-sign(uv.x)*.41,uv.y):vec2(uv.x,(uv.y-sign(uv.y)*.29)*1.33);
        bool farshot=wide?uv.x>0.:uv.y<0.;
        c=coast(p,farshot?96.:32.,farshot?3.:1.,-.034,farshot?0.:-.09);
        if(abs(wide?uv.x:uv.y)<.003)c=vec3(.9);
    }
    else if(scene==8)c=city(uv,shot);
    else if(scene==9)c=sky(normalize(vec3(uv*.62,-1.)),normalize(vec3(.01,.036,-1.)),.114,true);
    else if(scene==10||scene==11){
        float sep=(scene==10?1.:1.-k)*.215;
        c=vec3(.026,.043,.09);
        for(int i=0;i<2;i++){
            vec2 p=uv-vec2((i==0?-1.:1.)*sep,.05);
            if(length(p)<.158)c=disk(vec3(p/.158,sqrt(max(0.,1.-dot(p,p)/.024964))),.15)*(i==0?vec3(1.,.61,.32):vec3(1.));
            if(abs(length(p)-.159)<.002)c=vec3(.53,.93,.84);
        }
    }
    else if(scene==12||scene==13)c=rail(uv,scene==13?ease(u*2.5):0.);
    else if(scene==14)c=orbit(uv);
    else if(scene==15)c=coast(uv,20.,1.55,-.034,.13*sin(t*.48));
    else c=sky(normalize(vec3(uv*.49,-1.)),normalize(vec3(.04*sin(t*.52),.03,-1.)),.176,true);
    c*=1.-.32*smoothstep(.26,1.1,length(uv));
    c=c/(.89+c*.27);
    c+=.024*(hash(gl_FragCoord.xy+floor(t*12.))-.5);
    outColor=vec4(c,1.);
}
