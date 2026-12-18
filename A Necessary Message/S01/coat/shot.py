"""Wind through the cape, 25 fps. Public render(n) accepts a source frame number."""
from pathlib import Path
from functools import lru_cache
import numpy as np
import sys
ROOT=Path(__file__).resolve().parent
if str(ROOT.parents[1]/'.tools') not in sys.path:
    sys.path.insert(0,str(ROOT.parents[1]/'.tools'))
import cv2 as cv
from .tooth import stains,HEIGHT,LEFT
from .curves import locks,gusts
from .accents import entries

WIND=1.0
PARALLAX=1.0
HAIR=1.0
# cel, lateral collar shift, rise, streamer's bend, lower hem lift, loose hair swing
POSE=[
(490,  6, 12, -5, 13,-15), # 449
(496, -5,-20,-20,  4,  7),
(496,  3,  4,  1, -1, -6),
(502, 25, 37, 14, 39, 14),
(502,  0,  8, 22, 51, 16),
(465,  0,  0,  0,  0,  0),
(471, 17,  3, -8,  4, -9),
(471,  0,  0,  0,  0,  0),
(477, -8,-19,  5,  4,-10),
(477,  0,  0,  0,  0,  0),
(477, 16,  1,  2,-23, -5),
(484,  0,  0,  0,  0,  0),
(490,  9, 25,-26,  3,  3),
(490,  0,  0,  0,  0,  0),
(490,  6, 19,  6, 17,-28),
(496,  0,  0,  0,  0,  0),
(496,  8,  0, 24, 33, 35)]
TIMES=[408,409,412,415,418,421,424,427,431,434,437,441,443,446,449,452,456,459,462,465,468,471,474,477,481,484,487,490,493,496,499]

@lru_cache(9)
def get(name):
    path=ROOT/(name+'.png')
    f=cv.imread(str(path),cv.IMREAD_UNCHANGED)
    if f is None:raise FileNotFoundError(path)
    return f

def over(dst,src):
    a=src[:,:,3:].astype(np.float32)*(1/255.)
    dst[:]=dst+(src[:,:,:3].astype('float32')-dst)*a

def render(n):
    frame=n
    key=max(0,np.searchsorted(TIMES,n,side='right')-1)
    n=TIMES[key]
    cel,dx,dy,curl,lower,tip=POSE[key-14 if key>=14 else (key-14)%13]
    split=n in locks
    if split:tip=0 # only the fabric now uses this lattice
    # Independent camera truck and trunk parallax.
    offset=round(172+.93*(n-465)*PARALLAX)
    offset=int(np.clip(offset,0,430))
    scene=get('separate/wash_paper' if split else 'snow')[:,offset:offset+1920].copy()
    if split:
        # Independent held strokes in the upper-right sky. Their screen origin
        # stays fixed while the paper tracks, and the lock passes in front.
        over(scene[:,1060:],get('accents/Sky_'+str(n)))
        for label,(x0,y0,x1,y1),z in entries(n):
            over(scene[y0:y1,x0:x1],get(f'accents/{label}_{n}'))
        for label,z in stains(frame):
            over(scene[:HEIGHT,LEFT:],get('accents/'+label))
    start=round(np.clip((490-n)*2.22*PARALLAX,-400,1450))
    l=max(0,start)
    r=start+420
    if not split:over(scene[:,l:r],get('tree')[:,l-start:])
    mapx,mapy=maps(n,dx,dy,curl,lower,tip)
    if split:
        # Filtering in premultiplied space avoids a black halo on the coat edge.
        src=get('../glaze/Right_'+str(cel)).astype(np.float32)
        src[:,:,:3]*=src[:,:,3:]/255.
        body=cv.remap(src,mapx,mapy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        canvas=scene[:,:1480]
        canvas[:]=np.clip(canvas*(1-body[:,:,3:]/255.)+body[:,:,:3]+.5,0,255)
        over(scene[:,900:1400],get('separate/lock_'+str(n)))
        if n in gusts:over(scene[:,900:1400],get('separate/gust_'+str(n)))
    else:
        actor=cv.remap(get('cloth_'+str(cel)),mapx,mapy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        over(scene[:,:1480],actor)
    return cv.cvtColor(scene,cv.COLOR_BGR2RGB)



def maps(n,dx,dy,curl,lower,tip):
    # A coarse pin lattice separates the garment attachment point,
    # free hem and ribbon tip. Limit movement near the shoulders.
    y,x=np.mgrid[0:560:29j,0:1480:75j].astype(np.float32)
    left=np.clip((810-x)/475,0,1)
    right=np.clip((x-1055)/150,0,1)
    rise=np.clip(y/230,0,1)
    crest=np.sin((x/290.+n*.34)) * left
    tx=dx*(1-left)+right*tip*HAIR*rise+WIND*crest*5
    ty=dy*(1-left)+WIND*(left*(curl+(lower-curl)*np.clip((y-228)/140,0,1))+crest*5)
    ty+=right*HAIR*(tip*.26*rise)
    tx*=np.clip(x/150,0,1)
    ty*=np.clip(np.minimum(y,560-y)/135.,0,1)
    mapx=cv.resize(tx,(1480,560),interpolation=cv.INTER_CUBIC)
    mapy=cv.resize(ty,(1480,560),interpolation=cv.INTER_CUBIC)
    mapx=np.arange(1480,dtype='float32')-mapx
    mapy=np.arange(560,dtype='float32')[:,None]-mapy
    return mapx,mapy
