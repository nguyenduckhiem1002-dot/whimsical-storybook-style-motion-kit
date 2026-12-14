#!/usr/bin/env python3
"""Render the editable 2.5D storybook example via Pillow and FFmpeg."""
import argparse,json, math, subprocess
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
CFG=json.loads((BASE/'layout.json').read_text(encoding='utf-8'))
D=CFG['delivery']
W,H,FPS=D['w'],D['h'],D['fps']
L=Image.Resampling.LANCZOS
B=Image.Resampling.BICUBIC
PI=math.pi

def ease(x): return x*x*(3-2*x)
def mix(a,b,t): return a+(b-a)*t

class Scene:
    def __init__(self, root=BASE):
        self.assets={}
        for k in ('wide','close'):
            for i,n in enumerate(CFG[k]['layers']):
                with Image.open(root/'layers'/n) as img:
                    self.assets[n]=img.convert('RGBA')
                    lo,hi=self.assets[n].getchannel('A').getextrema()
                    if i==0 and (lo,hi)!=(255,255):
                        raise ValueError(f'Background plate must be opaque: {n}')
                    if i>0 and not (lo==0 and hi>0):
                        raise ValueError(f'Overlay needs visible pixels and transparent space: {n}')

    @staticmethod
    def paste(frame,img,x,y):
        x,y=round(x),round(y)
        a,b=max(0,x),max(0,y)
        c,d=min(W,x+img.width),min(H,y+img.height)
        if a<c and b<d:
            frame.alpha_composite(img.crop((a-x,b-y,c-x,d-y)),(a,b))

    @staticmethod
    def world(x,y,transform):
        scale,tx,ty=transform
        return (x-W/2)*scale+W/2+tx,(y-H/2)*scale+H/2+ty

    def bg(self,name,camera):
        im=self.assets[name]; z,tx,ty=camera
        x,y=self.world(0,0,camera)
        a,b=im.width/(W*z),im.height/(H*z)
        return im.convert('RGB').transform((W,H),Image.Transform.AFFINE,(a,0,-a*x,0,b,-b*y),B).convert('RGBA')

    def stage(self,frame,name,xywh,opacity=1):
        x,y,w,h=xywh
        im=self.assets[name].resize((round(w),round(h)),L)
        if opacity<.99999:
            im.putalpha(im.getchannel('A').point([round(i*opacity) for i in range(256)]))
        self.paste(frame,im,x,y)

    def posed_lantern(self, frame, name, anchor, height, scale, angle, pivot):
        raw=self.assets[name]
        h=round(height*scale);w=round(h*raw.width/raw.height)
        im=raw.resize((w,h),L)
        px,py=pivot[0]*w,pivot[1]*h
        ax,ay=anchor
        c,s=math.cos(angle),math.sin(angle)
        corners=[(ax+c*(x-px)-s*(y-py),ay+s*(x-px)+c*(y-py)) for x in (0,w) for y in (0,h)]
        x0,y0=[math.floor(min(t[i] for t in corners))-2 for i in (0,1)]
        x1,y1=[math.ceil(max(t[i] for t in corners))+2 for i in (0,1)]
        inv=(c,s,px+c*(x0-ax)+s*(y0-ay), -s,c,py-s*(x0-ax)+c*(y0-ay))
        out=im.transform((x1-x0,y1-y0),Image.Transform.AFFINE,inv,B)
        self.paste(frame,out,x0,y0)

    def state(self, t):
        cut=D['cut_seconds']
        key='wide' if t<cut else 'close'
        spec=CFG[key]; v=t/cut if key=='wide' else (t-cut)/(D['seconds']-cut)
        v=max(0,min(1,v)); u=ease(v)
        cam=[mix(a,b,u) for a,b in zip(spec['camera_from'],spec['camera_to'])]
        if key=='wide':
            return dict(shot=key,camera=cam,u=u,mist_dx=spec['mist_dx']*v,plant_dx=spec['plant_dx']*u)
        t1=t-cut
        anchor=self.world(spec['peg_normalized'][0]*W,spec['peg_normalized'][1]*H,cam)
        wave=math.sin(2*PI*t1/spec['swing_period']-.57)*(1-.31*v)
        return dict(shot=key,camera=cam,u=u,anchor=anchor,angle=spec['swing_degrees']*wave,t1=t1)

    def frame(self, t, hide=()):
        s=self.state(t); key=s['shot']; cfg=CFG[key]
        n=cfg['layers']; out=self.bg(n[0],s['camera'])
        if key=='wide':
            a=cfg['mist_xywh'].copy()
            a[0]+=s['mist_dx']
            a[1]+=8*s['u']
            b=cfg['plant_xywh'].copy()
            b[0]+=s['plant_dx']
            b[1]+=3*math.sin(t*1.5)
            if n[1] not in hide:self.stage(out,n[1],a,.76+.18*math.sin(.75*t))
            if n[2] not in hide:self.stage(out,n[2],b)
        else:
            wind=cfg['wind_xywh'].copy(); w=s['t1'] 
            wind[0]+=26*w+5*math.sin(w*1.3)
            wind[1]-=9*w
            op=.74*math.exp(-((w-1.65)/.84)**2)+.48*math.exp(-((w-4.2)/.59)**2)
            if n[2] not in hide:self.stage(out,n[2],wind,min(op,1))
            if n[1] not in hide:self.posed_lantern(out,n[1],s['anchor'],cfg['lantern_height'],s['camera'][0],math.radians(s['angle']),cfg['ring_pivot_normalized'])
        return out.convert('RGB')

def render(scene, output):
    count=round(D['seconds']*FPS)
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','medium','-crf','21','-maxrate','3M','-bufsize','6M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(output)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(count):
            p.stdin.write(scene.frame(i/FPS).tobytes())
    finally:
        p.stdin.close()
    if p.wait(): raise RuntimeError('FFmpeg did not encode successfully')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('Chiec-den-tren-doi-che.mp4'))
    parser.add_argument('--frame',type=float,help='Render only this timestamp to a PNG; pass --out.')
    a=parser.parse_args(); scene=Scene()
    if a.frame is None: render(scene,a.out)
    else: scene.frame(a.frame).save(a.out)
