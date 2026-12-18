"""Compare a local workprint with the release. Never used by the renderer."""
import argparse
import numpy as np
import cv2 as cv
from compare import PATH,SRC,MOV,Image,ImageDraw,font,code,ROOT
from functools import lru_cache
from pathlib import Path
@lru_cache(maxsize=4)
def track(path):
    obj=cv.VideoCapture(str(path))
    if not obj.isOpened():raise FileNotFoundError(path)
    return obj
def fetch(path,f):
    if path.is_dir():
        im=cv.imread(str(path/f"{f:04d}.png"))
        if im is None:raise FileNotFoundError(path/f"{f:04d}.png")
        return im
    c=track(path)
    c.set(cv.CAP_PROP_POS_FRAMES,f)
    ok,im=c.read()
    if not ok:raise ValueError((path,f))
    return im
def row(f,window,previous,current,k=1):
    x,y,w,h=window
    panels=[SRC,*([previous] if previous.is_file() else []),current]
    shots=[fetch(p,f)[y:y+h,x:x+w] for p in panels]
    if k!=1:
        w=round(w*k);h=round(h*k)
        shots=[cv.resize(a,(w,h),interpolation=cv.INTER_AREA) for a in shots]
    strip=Image.new("RGB",(w*len(shots),54),"#161c1d")
    d=ImageDraw.Draw(strip)
    for j,label in enumerate(["原片",*(["第三版"] if previous.is_file() else []),"调整后 · Blender "+("成片" if current.is_file() else "试渲")]):
        d.text((j*w+22,26),label,font=font(20),anchor="lm",fill='#c5f970' if j==len(shots)-1 else 'white')
    d.text((strip.width-22,26),f"{code(f)}     F {f:04d}",font=font(18),anchor="rm",fill='#b0bcbc')
    return np.vstack([np.asarray(strip)[:,:,::-1],np.hstack(shots)])
def proof(name,items,previous,current):
    im=np.vstack([row(f,region,previous,current,k) for f,region,k in items])
    p=PATH/(name+'.png')
    assert cv.imwrite(str(p),im,[cv.IMWRITE_PNG_COMPRESSION,4])
    print(p)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--previous',type=Path,default=ROOT/'renders/Cut-03.mp4')
    p.add_argument('--current',type=Path,default=MOV)
    p.add_argument('--focus',choices=['models','helix','scale','all'],default='all')
    opt=p.parse_args();prev,current=opt.previous,opt.current
    if opt.focus in ('scale','all'):
        people=[(f,(x,71,650,710),1.) for f,x in [(4100,868),(4650,1253),(3000,877),(3600,1234)]]
        proof('Dorothy',people[:1],prev,current)
        proof('Passes-Scale',people,prev,current)
    if opt.focus in ('models','all'):
        proof('Coupling',[(7631,(356,180,879,716),1.),(7486,(776,186,879,716),1.)],prev,current)
    if opt.focus in ('helix','all'):
        proof('Binding',[(f,(0,0,1920,1080),.4375) for f in (5312,5344,5365,5383,5395)]+[(f,(443,250,1034,614),.8124) for f in (5410,5439)],prev,current)
