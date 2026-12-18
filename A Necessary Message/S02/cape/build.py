"""Rebuild the animated components for F500 to F604 at 25 frames per second.

Run with the Python environment in A Necessary Message. All generated output
goes to this folder. Previous-shot art is read only and is not required once
the layers have been built.
"""
from pathlib import Path
import sys
import json
import numpy as np
ROOT=Path(__file__).resolve().parent
PROJ=ROOT.parents[1]
OUT=ROOT/'art'
sys.dont_write_bytecode=True
sys.path.insert(0,str(PROJ/'.tools'))
sys.path.insert(0,str(PROJ/'S01'))
sys.path.insert(0,str(ROOT))
import cv2 as cv
from coat import shot,wash
from poses import POSES,SLIT,LOCK
from ink import *
cv.setNumThreads(3)

# Held animation with an independent paper cadence.
# Independent per-pose tip displacement. Only affects the layer in front
# of the coat. Values can be exaggerated for pencil tests and wind revisions.
TIP_OFFSETS={502:(.31,-.21),509:(-.38,.19),515:(.32,-.12),521:(.75,.12),
    524:(.51,-.11),531:(-.53,.06),537:(.42,-.25),540:(.72,.16),543:(.37,.14),
    549:(-.44,.28),552:(-.38,.16),556:(-.16,-.28),559:(.19,.12),563:(.58,-.13)}
END=604
GRAIN=[500,501,508,514,521,527,534,540,547,553,560,566,573,579,587,592,599]
SKY=sorted(set([n for n in POSES+GRAIN if 502<=n<570]))
def final(n,track):
    return next((v-1 for v in track if v>n),END)
def pose_keys(n,last,x=0,y=0,a=1.):
    return [[i,x,y,1.,a,0.] for i in sorted({n,last})]

class Plates:
    def __init__(self):
        self.meta=[]
    def add(self,name,z,img,keys,crop=True):
        if img.shape[2]==3:img=cv.cvtColor(img,cv.COLOR_BGR2BGRA)
        if not img[:,:,3].any():return
        if crop:
            x,y,w,h=cv.boundingRect(img[:,:,3])
            left=max(0,x-2)
            top=max(0,y-2)
            img=img[top:y+h+2,left:x+w+2].copy()
            keys=[[n,x+left,y+top,s,a,r] for n,x,y,s,a,r in keys]
        path=OUT/(name+'.png')
        assert cv.imwrite(str(path),img,[cv.IMWRITE_PNG_COMPRESSION,3])
        self.meta.append(dict(name=name,file=path.relative_to(PROJ).as_posix(),z=z,keys=keys))
    def cel(self,name,z,n,last,img,x=0,y=0,a=1.):
        self.add(name+'_'+str(n),z,img,pose_keys(n,last,x,y,a))
    def close(self):
        self.meta.sort(key=lambda m:(m['z'],m['keys'][0][0]))
        data={"layers":self.meta}
        at=ROOT/'layers.json'
        tmp=at.with_suffix('.tmp')
        tmp.write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False),encoding='utf8')
        tmp.replace(at)
        print(len(self.meta),'plates,',round(sum((PROJ/m['file']).stat().st_size for m in self.meta)/1e6,1),'MB',flush=True)

def handoff(p):
    # Match the final F499 pin lattice in S01 on a premultiplied copy.
    n=499
    cel,dx,dy,curl,lower,_=shot.POSE[-1]
    y,x=np.mgrid[0:560:29j,0:1480:75j].astype('float32')
    left=clip((810.-x)/475.)
    crest=np.sin(x/290.+n*.34)*left
    tx=dx*(1-left)+shot.WIND*crest*5
    ty=dy*(1-left)+shot.WIND*(left*(curl+(lower-curl)*clip((y-228)/140.))+crest*5)
    tx*=clip(x/150.)
    ty*=clip(np.minimum(y,560-y)/135.)
    mapx=np.arange(1480,dtype='float32')-cv.resize(tx,(1480,560),interpolation=cv.INTER_CUBIC)
    mapy=np.arange(560,dtype='float32')[:,None]-cv.resize(ty,(1480,560),interpolation=cv.INTER_CUBIC)
    src=shot.get('separate/body_'+str(cel)).astype(np.float32)
    src[:,:,:3]*=src[:,:,3:]/255.
    mix=cv.remap(src,mapx,mapy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    mix[:,:,:3]*=255./np.maximum(.001,mix[:,:,3:])
    p.cel('carry_tree',5,500,501,shot.get('tree'),round((490-n)*2.22))
    p.cel('carry_sky',4,500,501,shot.get('wash/wash_499'),1060)
    p.cel('carry_coat',10,500,501,byte(mix))
    p.cel('carry_locks',15,500,501,shot.get('separate/lock_499'),900)
    p.cel('carry_gust',16,500,501,shot.get('separate/gust_499'),900)

def background(p):
    # Held positions track the grain of the underlying landscape. Over this
    # a second set of paper plates turns in the wind at its own rhythm.
    keys=[]
    landscape=shot.get('separate/wash_paper')
    for n in [500]+[v for v in POSES if v<=565]:
        t=499 if n==500 else n
        last=min(565,final(n,POSES))
        if last<n:continue
        keys.extend(pose_keys(n,last,-round(172+.93*(t-465))))
    p.add('paper_truck',1,landscape,keys,crop=False)
    for n in GRAIN:
        if n==500:continue
        rng=np.random.default_rng(n*9241)
        x=int(rng.integers(-28,-6))
        seed=8737 if n in (573,587,599) else (4528 if n in (579,592) else n*6+5)
        paper_img=paper(seed)
        bias=float(np.interp(n,[501,553,560,566,573,579,587,592,599],[1.3,1.3,1.8,2.1,.25,1.19,.17,1.15,.13]))
        paper_img[:,:,:3]=byte(paper_img[:,:,:3].astype(np.float32)+bias)
        last=final(n,GRAIN)
        opacity=round(float(np.interp(n,[501,508,547,553,560,566],[.30,.52,.48,.53,.65,1.])),4)
        p.add('turn_'+str(n),2,paper_img,pose_keys(n,last,x,0,opacity),crop=False)
    # Low pressure, slow-moving core of the trunk under the held dry marks.
    sh=(616,420)
    main=stroke(sh,[(176,-10,4),(195,99,9),(221,198,11),(206,300,4),(192,421,15),(198,495,5)])
    b=stroke(sh,[(219,206,6),(260,142,6),(310,104,4),(360,49,1)])
    c=stroke(sh,[(216,144,6),(235,55,4),(253,-7,2)])
    d=stroke(sh,[(198,312,4),(145,279,3),(76,270,3),(-14,273,2)])
    m=soft(np.maximum.reduce([main,b,c,d]),8.)
    ground=np.full(sh,45.,np.float32)
    painted=rgba(np.dstack((ground+4.,ground,ground-2.)),m*.107)
    trunkkeys=[]
    for n,(dx,dy) in TRUNK.items():
        strength=round(float(np.interp(n,[502,552,556,563,571,577],[1.,1.,.74,.33,.15,.035])),4)
        trunkkeys.extend(pose_keys(n,final(n,POSES),dx,dy-56,strength))
    p.add('trunk_base',5,painted,trunkkeys)

def export():
    OUT.mkdir(exist_ok=True)
    p=Plates()
    handoff(p)
    background(p)
    v=cv.VideoCapture(str(PROJ/'A Necessary Message.mp4'))
    if not v.isOpened():raise FileNotFoundError('A Necessary Message.mp4')
    v.set(1,502)
    for n in range(502,END+1):
        if not v.grab():raise EOFError(n)
        if n not in POSES and n not in SKY:continue
        if n>=592:continue
        f=v.retrieve()[1][256:816]
        last=final(n,POSES)
        stain=np.zeros((560,860,4),np.uint8)
        if n in SKY:
            stain=wash.build_overlay(n,f)
            p.cel('sky',4,n,min(569,final(n,SKY)),stain,1060)
        if n not in POSES:continue
        if n in SLIT:
            source=f[:,900:1400]
            if n in LOCK:
                strand,gust,lock=fray(n,source)
            else:
                lock=np.zeros(source.shape[:2],np.float32)
            hem,flap,clasp,alpha,sil=cloth(n,f[:,:1220],lock)
            if n in TRUNK:
                p.cel('bark',6,n,last,tree_print(n,f[:,:420],alpha))
            if n in [515,518,521,524,556,559,563]:
                p.cel('streamer',7,n,last,loose(n,f[:,:245],alpha))
            if n<=577:
                p.cel('fleck',8,n,last,windfall(n,f[:,1040:],lock,alpha,gust),1040)
            if n in LEFT_FANS:
                p.cel('spindrift',9,n,last,left_fan(n,f[:,:465],alpha))
            p.cel('hem',10,n,last,hem,a=WET.get(n,1.))
            p.cel('mantle',11,n,last,flap,a=WET.get(n,1.))
            p.cel('facing',12,n,last,clasp,a=WET.get(n,1.))
            if n in LOCK:
                p.cel('locks',15,n,last,tail_bend(strand,*TIP_OFFSETS.get(n,(0,0))),900)
                p.cel('gust',16,n,last,wind_print(n,source,gust,alpha,lock,stain),900)
        else:
            # Last two very faint broken impressions left when the garment
            # has vanished. No residual background or silhouette is stored.
            local=f[:,265:1240]
            y,x=np.indices(local.shape[:2],dtype='float32')
            area=smooth((x-10.)/161.)*smooth((957.-x)/120.)
            dry=pressure(local,area,n*37,126.,2.,11.5 if n==587 else 15.1,1.07)
            p.cel('residue',13,n,last,dry,265)
        print(n,last,len(p.meta),flush=True)
    v.release()
    p.close()

if __name__=='__main__':
    export()
