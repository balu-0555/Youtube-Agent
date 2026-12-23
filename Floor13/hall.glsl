#version 330
uniform vec2 res;
uniform float t,shift,door,zoom,flash,panic;
uniform sampler2D girl;
out vec4 color;
float hash(vec2 p){vec3 u=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));u+=dot(u,u.yzx+33.3);return fract((u.x+u.y)*u.z);}
float noise(vec2 p){vec2 i=floor(p),f=smoothstep(0.,1.,fract(p));return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
float box(vec2 p,vec2 b){return max(abs(p.x)-b.x,abs(p.y)-b.y);}
vec3 room(vec3 o, vec3 d){
 float z=-o.z/d.z,side=(sign(d.x)*2.17-o.x)/d.x,ceil=(3.35-o.y)/d.y;
 float l=min(z,side);if(d.y>0.)l=min(l,ceil);
 vec3 p=o+d*l;
 vec3 c=vec3(.08,.12,.14);
 float flick=.96+.04*sin(t*22.);
 float spot=exp(-.65*pow(abs(mod(p.z+.85,3.6)-1.8),2.));
 if(l==side){
   float x=mod(p.z,3.6);
   float seam=abs(fract(p.z*.88)-.5);
   c=vec3(.14,.225,.238)*(.14+spot*.88)*(.75+.25*noise(p.zy*31.));
   if(seam<.01||p.y<.23)c*=.32;
   if(abs(p.y-.93)<.07)c=vec3(.13,.135,.135)*(.44+spot*.86);
   if(abs(x-2.5)<.57&&p.y<2.7)c=vec3(.05,.048,.051)+.055*spot;
   if(abs(x-2.5)<.48&&p.y<2.63)c*=.31;
   if(abs(x-2.5)<.48&&p.y<.034)c=vec3(.92,.52,.28);
   if(abs(x-.9)<.11&&abs(p.y-2.5)<.22)c=vec3(.65,.89,.87)*flick;
 }else if(l==ceil){
   c=vec3(.05,.085,.106)*(.38+spot*.67);
   float lum=box(vec2(p.x,mod(p.z+.85,3.6)-1.8),vec2(.73,.095));
   c+=vec3(.68,.88,.89)*exp(-8.*max(lum,0.))*flick;
   if(lum<0.)c+=.6;
 }else{
   float x=abs(p.x),y=p.y;
   c=vec3(.09,.145,.16)*(.8+.2*noise(p.xy*21.));
   if(x<1.43&&y<3.1)c=vec3(.04,.056,.06);
   if(x<1.32&&y<2.77)c=vec3(.31,.36,.36)*(.55+.35*sin(x*73.));
   if(x<1.21&&y<2.68){
     if(x<door*1.21){
       float b=(-1.16-o.z)/d.z;
       vec3 q=o+b*d;
       c=mix(vec3(.07,.09,.124),vec3(.69,.51,.36),exp(-.7*abs(q.x)-.9*abs(q.y-2.24)));
       if(abs(q.x)>1.21)c=vec3(.125,.15,.163)+.055*cos(38.*q.x);
       if(q.y>2.43)c+=vec3(.85,.66,.45)*exp(-12.*abs(q.y-2.51));
       if(q.y<.22)c*=.31;
       vec2 uv=vec2((q.x-.02*sin(t*2.))*.61+.5,1.-q.y/2.30);
       if(all(greaterThan(uv,vec2(0)))&&all(lessThan(uv,vec2(1)))){
         vec4 figure=texture(girl,uv);c=mix(c,figure.rgb,figure.a);
       }
     }else{
       float sheen=.65+.18*cos(x*5.2+y*.37+t*.09)+.095*sin(x*7.)+.06*hash(vec2(floor(y*950.),0.));
       c=vec3(.29,.385,.424)*sheen*(.42+.59*y/2.7);
       c+=vec3(.17,.26,.26)*exp(-60.*abs(x-.89));
       if(x-door*1.21<.016)c=vec3(.009,.013,.015);
       if(x-door*1.21<.007)c+=vec3(.45,.287,.17)*max(door,.05);
     }
   }
   float display=box(vec2(p.x,y-2.90),vec2(.358,.157));
   if(display<0.)c=vec3(.02,.012,.016);
   c+=vec3(.36,.028,.01)*exp(-max(0.,display)*4.5)*.61;
   if(box(vec2(p.x-1.62,y-1.33),vec2(.135,.36))<0.)c=vec3(.06,.067,.085);
   float button=abs(length(vec2(p.x-1.62,y-1.4))-.064);
   c+=vec3(1.,.17,.052)*exp(-button*75.);
   if(y<.09)c*=.33;
   c+=vec3(.15,.02,.006)*exp(-abs(x-1.23)*2.1)*panic;
 }
 return c*exp(-l*.025)+vec3(.026,.036,.056)*(1.-exp(-l*.15));
}
void main(){
 vec2 uv=(gl_FragCoord.xy-.5*res)/res.x;
 vec3 o=vec3(shift,1.43,zoom);
 vec3 d=normalize(vec3(uv.x-shift/zoom,uv.y-.113,-1.));
 vec3 c;
 float depth=-o.y/d.y;
 if(d.y<0.&&o.z+depth*d.z>0.&&abs(o.x+depth*d.x)<2.17){
    vec3 p=o+d*depth;
    vec3 rd=reflect(d,vec3(0.,1.,0.));
    rd.x+=.014*(noise(p.xz*80.)-.5);
    c=room(p,rd)*vec3(.31,.38,.43)+vec3(.021,.029,.043);
    if(min(fract(p.x*.66),fract(p.z*.66))<.009)c*=.43;
    c+=vec3(.14,.01,.008)*exp(-abs(p.x)*5.);
 }else c=room(o,d);
 c+=vec3(.16,.225,.25)*exp(-length(uv-vec2(0.,.58))*5.);
 c+=flash*vec3(.08,.115,.14);
 c*=1.-.62*smoothstep(.3,1.,length(uv));
 c+=.027*(hash(gl_FragCoord.xy+floor(t*19.))-.5);
 color=vec4(c,1.);
}
