"""Two non-overlapping title rails. No text on the clean reel."""
from functools import lru_cache
from pathlib import Path
from bisect import bisect_right
import argparse,json,os
import numpy as np
import cv2 as cv
from PIL import Image,ImageDraw,ImageFont
from layout import *
from captions import note, NOTES
cv.setNumThreads(1)
FONT=ROOT/'assets/private'
WIN=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
RAILS=CACHE/'bands'
INK='#13191b'
LIME='#c3f350'
AMBER='#ffb553'
PALE='#f1f5f2'
SUB='#b5c0bf'
DIM='#749292'
RULE='#3b494d'
EDGE=116;GAP=24
assert 2*EDGE+GAP+2*PW==3840
SECTIONS=[
 (0,'片头'),(169,'访问许可'),(420,'权限核验'),(673,'档案阵列'),(855,'档案解密'),
 (1025,'双环结构'),(1310,'特里蒙'),(1489,'科室检索'),(1818,'总辖构件科'),(2360,'结构科'),
 (3026,'能量科'),(3636,'源石技艺应用科'),(4187,'生态科'),(4700,'科学考察科'),(5196,'档案回环'),
 (5416,'四大事务科'),(5944,'莱茵标志'),(6140,'机密档案'),(6636,'海顿制药'),
 (6886,'显微观察'),(7017,'炎魔实验'),(7439,'转移记录'),(7663,'访问中止'),(7834,'片尾')]
def active_section(f):return bisect_right([x for x,_ in SECTIONS],f)-1
@lru_cache(maxsize=40)
def face(kind,size):
    file={'m':FONT/'NotoSansSC-Medium.ttf','b':FONT/'NotoSansSC-Bold.ttf',
          'mno':WIN/'consola.ttf','dig':WIN/'consolab.ttf',
          'wide':FONT/'Novecentosanswide-DemiBold.otf','latin':FONT/'arialbd.ttf'}[kind]
    if kind=='b' and not file.exists():
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
        source=os.environ.get('NOTO_SC_VF',str(WIN/'NotoSansSC-VF.ttf'))
        with TTFont(source,recalcTimestamp=False) as font:
            instantiateVariableFont(font,{'wght':700},inplace=True,updateFontNames=True)
            font.save(file)
    return ImageFont.truetype(str(file),size)
def text(d,xy,label,style,size,col,align='l'):
    fn=face(style,size)
    w=d.textlength(label,font=fn)
    d.text(xy,label,font=fn,anchor=align+'m',fill=col)
    return w
def tick(d,x,y,h=12):
    d.line((x,y-h,x,y+h),fill=RULE,width=2)
def name(d,x,y,i,label,color=PALE):
    d.rectangle((x,y-19,x+6,y+18),fill=color)
    text(d,(x+26,y+1),f'{i:02}','dig',34,color)
    width=text(d,(x+87,y-2),label,'b',37,PALE)
    return x+width+87
def rgb(c):return tuple(bytes.fromhex(c[1:]))
def opt(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
@lru_cache(maxsize=100)
def base(sec,mode):
    image=Image.new('RGB',(3840,BAND*2),INK)
    d=ImageDraw.Draw(image)
    top=34;mid=BAND+36
    # Upper strip. Number pairings are still distinct in greyscale.
    a=name(d,EDGE,top,1,'原片',SUB)
    tick(d,a+34,top,13)
    text(d,(a+64,top-2),'《明日方舟》特别映像「莱茵生命：访问」','m',31,SUB)
    a=name(d,1920+GAP//2,top,2,'Blender 复刻',LIME)
    tick(d,a+34,top,13)
    text(d,(a+68,top-2),SECTIONS[sec][1],'m',34,LIME)
    # Actual feature timecode (minutes, seconds, frames) and frame index.
    tick(d,3565,top,13)
    text(d,(3532,top+1),'25 FPS','wide',27,SUB,'r')
    text(d,(3628,top+1),'F','dig',31,DIM,'r')
    a=name(d,EDGE,mid,3,'白模与图层',SUB)
    tick(d,a+34,mid)
    text(d,(a+68,mid+1),'BLENDER  4.5','wide',25,SUB)
    a=name(d,2995,mid,4,'第三视角',AMBER)
    tick(d,a+34,mid)
    text(d,(a+64,mid-1),mode,'m',31,SUB)
    d.line((0,2*BAND-1,3840,2*BAND-1),fill='#344044',width=2)
    d.line((EDGE,BAND-3,3840-EDGE,BAND-3),fill=RULE,width=3)
    return image
@lru_cache(maxsize=512)
def message(line,level):
    m=Image.new('RGB',(2112,64),INK);d=ImageDraw.Draw(m)
    w=text(d,(1056,30),line,'m',43,opt(INK,PALE,level),'m')
    assert w<1935,(line,w)
    for x,sign in [(1056-w/2-47,-1),(1056+w/2+47,1)]:
        d.polygon([(x-11,45),(x+2,19),(x+10,19),(x-3,45)],fill=opt(INK,LIME,level))
    return m
def band(f,info):
    section=active_section(f)
    im=base(section,camera_state(info['shot'],f)).copy()
    d=ImageDraw.Draw(im)
    lens=info['lens']
    text(d,(3840-EDGE,109),'ORTHO' if lens<0 else f'{lens:.1f} mm','mno',32,AMBER,'r')
    text(d,(3840-EDGE,35),f'{f:04d}','dig',35,PALE,'r')
    text(d,(1920-GAP//2-26,35),tc(f),'mno',36,PALE,'r')
    finish=EDGE+round((f+1)*(3840-2*EDGE)/DURATION)
    d.line((EDGE,BAND-3,finish,BAND-3),fill=LIME,width=4)
    line,alpha=note(f)
    if line:im.paste(message(line,alpha),(864,BAND+3))
    return im
def record(f,folder=WORK):
    info=json.loads((folder/f'{f:04d}.json').read_text('utf8'))
    assert info['f']==f and info['shot']==pick(f)
    return info
def preview(f,folder=WORK):
    # A fast layout proof. Release assembly keeps video in YUV/BT.709.
    info=record(f,folder)
    r=band(f,info)
    out=Image.new('RGB',(3840,2160),INK)
    for j in (0,1):out.paste(r.crop((0,j*BAND,3840,(j+1)*BAND)),(0,j*1080))
    views=Image.open(folder/f'{f:04d}.jpg')
    for i,path in enumerate([ORIGINAL,REMAKE]):
        frame=cv.VideoCapture(str(path));frame.set(1,f)
        ok,img=frame.read();frame.release()
        assert ok
        img=Image.fromarray(cv.cvtColor(img,cv.COLOR_BGR2RGB))
        x=EDGE+i*(PW+GAP)
        out.paste(img.resize((PW,PH),Image.Resampling.LANCZOS),(x,BAND))
        z=views.width//2
        out.paste(views.crop((i*z,0,(i+1)*z,views.height)).resize((PW,PH),Image.Resampling.LANCZOS),(x,1080+BAND))
    return out
def write(f,folder=WORK):
    a=band(f,record(f,folder))
    dest=RAILS/f'{f:04d}.png'
    tmp=dest.with_suffix('.working.png')
    # Use an opaque lossless strip. Rasterised type never passes through JPEG.
    a.save(tmp,compress_level=1)
    tmp.replace(dest)
def generate(frames,folder,resume):
    RAILS.mkdir(exist_ok=True,parents=True)
    for i,f in enumerate(frames):
        if resume and (RAILS/f'{f:04d}.png').is_file():continue
        write(f,folder)
        if i%250==0:print('BAND',f,flush=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',default='all')
    p.add_argument('--views',default=WORK,type=Path)
    p.add_argument('--preview',action='store_true')
    p.add_argument('--resume',action='store_true')
    opt=p.parse_args()
    frames=frames_for(opt.frames)
    if opt.preview:
        for f in frames:
            a=preview(f,opt.views)
            a.resize((1600,900),Image.Resampling.LANCZOS).save(CACHE/f'proof{f}.jpg',quality=95,subsampling=0)
    else:generate(frames,opt.views,opt.resume)
if __name__=='__main__':main()
