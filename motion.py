import sys,os,json,math,random,wave,subprocess as sp,functools
from pathlib import Path
sys.path.insert(0,'.video-tools')
import numpy as np,moderngl,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
repo=Path('vendor/faceless-shorts/styles')
names={'night-file':'Night File 3D','deep-dive':'Deep Dive 3D','stick-story':'Stick Story','inside-out':'Inside Out','paper-atlas':'Paper Atlas','tall-tale':'Tall Tale 3D'}
scenes=['hero','near','push','back','far','zoom','reveal','split','city','high','test','match','rails','guide','space','close','moon']
class Renderer:
    def __init__(self,w,h):
        self.ctx=c=moderngl.create_standalone_context()
        print(c.info['GL_RENDERER'],flush=True)
        self.p=c.program(vertex_shader='#version 330\nvoid main(){gl_Position=vec4((gl_VertexID==1?3.:-1.),(gl_VertexID==2?3.:-1.),0.,1.);}',fragment_shader=Path('scenes.glsl').read_text())
        self.frame=c.simple_framebuffer((w,h));self.frame.use()
        self.va=c.vertex_array(self.p,[])
        im=Image.open('lunar.png').convert('RGB')
        self.tex=c.texture(im.size,3,im.tobytes(),alignment=1)
        self.tex.build_mipmaps();self.tex.use()
        self.p['res']=(w,h)
    def draw(self,tag,u,t,style='night-file'):
        self.p['scene']=scenes.index(tag)
        self.p['u']=float(u);self.p['t']=float(t)
        self.p['shot']=float(u if tag=='city' else 0.)
        self.p['variant']=float(1 if style=='deep-dive' else 2 if style=='tall-tale' else 0)
        self.va.render(vertices=3)
        return Image.frombytes('RGB',self.frame.size,self.frame.read(components=3,alignment=1),'raw','RGB',0,-1)
if __name__=='__main__' and sys.argv[1]=='test':
    gl=Renderer(1280,720)
    sheet=Image.new('RGB',(1280,900))
    for i,tag in enumerate(scenes):
        im=gl.draw(tag,.65,1)
        sheet.paste(im.resize((320,180)),(i%4*320,i//4*180))
        if tag=='hero':im.save('MoonCut/look.jpg')
    sheet.save('MoonCut/tests.jpg',quality=96)
