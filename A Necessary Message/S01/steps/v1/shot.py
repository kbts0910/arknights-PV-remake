"""Stepped two-leg walk cycle, 25 fps. Coordinates are in the active anamorphic strip."""
from pathlib import Path
import sys
from functools import lru_cache
import numpy as np
ROOT=Path(__file__).resolve().parent
if 'cv2' not in sys.modules:
    sys.path.insert(0,str(ROOT.parents[1]/'.tools'))
    try:import cv2 as cv
    finally:sys.path.pop(0)
else:import cv2 as cv

# Exposure sheet: (layer, x, y, zoom, rotation in degrees, density).
# Weight alternates between feet; the rear toe rolls out before the next swing.
CUES={
 350:[('toe',660,-367,.94,1,.83),('land',564,0,1,0,.84)],
 356:[('plant',338,-1,1.03,1,.97)],
 359:[('sole',145,-63,.97,-2,1)],
 362:[('sole',6,-174,.98,-1,.88),('swing',646,-28,.98,1,.95)],
 365:[('sole',-146,-310,.96,-4,1),('lift',955,0,1,0,1)],
 368:[('sole',-253,-392,.99,-4,.92),('lift',977,9,1.06,3,1)],
 371:[('angle',887,0,1,0,1)],
 374:[('press',685,0,1,0,1)],
 377:[('toe',430,0,1,0,1)],
 381:[('toe',182,-113,1.02,-5,.98),('heel',120,0,1,0,1)],
 384:[('toe',72,-247,.97,-4,1),('stride',643,0,1,0,1)],
 387:[('toe',-130,-355,1,-8,.92),('suspended',830,0,1,0,1)],
 390:[('suspended',798,31,1.1,2,1)],
 393:[('land',619,0,1,0,1)],
 396:[('plant',395,0,1,0,1)],
 399:[('sole',177,0,1,0,1)],
 402:[('sole',-11,-180,.99,-1,.97),('swing',661,0,1,0,1)],
 406:[('sole',-194,-284,1,-3,.98),('lift',990,6,1.08,3,1)],
 409:[('sole',-305,-382,1,-5,.95),('lift',1007,45,1.08,3,1)],
 412:[('angle',913,36,1.02,1,1)],
 415:[('press',691,36,1.04,3,1)],
 418:[('toe',462,45,1.21,-3,1)],
 421:[('toe',315,-33,1.04,-4,1),('heel',-65,-67,.98,-6,.80)],
 424:[('toe',111,-172,1.09,-3,.93),('stride',499,0,1.02,1,1)],
 427:[('toe',-195,-291,1,-5,.91),('suspended',789,14,1.04,-2,.98)],
 431:[('suspended',741,31,1.1,2,1)],
 434:[('land',552,17,.98,1,1)],
 437:[('plant',350,58,1.04,-4,.97)],
 441:[('sole',83,-63,1.03,-1,.98)],
 443:[('sole',-128,-189,1,-3,.84),('swing',475,-50,1.01,-1,1)],
 446:[('sole',-210,-290,1,-5,.92),('lift',968,0,1.04,-1,.97)],
 449:[('lift',1040,10,1.03,4,1)],
 452:[('angle',948,20,.98,2,1)]
}
def pose(n):return max((k for k in CUES if k<=n),default=350)

@lru_cache(None)
def asset(name):
    raw=cv.imdecode(np.fromfile(ROOT/(name+'.png'),np.uint8),-1)
    return raw

def dab(bg,key,x,y,s,r,opacity):
    tex=asset(key)
    h,w=tex.shape[:2]
    mat=cv.getRotationMatrix2D((w*.5,h*.5),r,s)
    mat[:,2]+=[x,y]
    start=max(0,x-160)
    stop=min(1920,x+w+160)
    if start>=stop:return
    mat[0,2]-=start
    # Continue the shank through the top crop.
    if key!='wake' and (y or r or s!=1):
        ext=max(32,y+55)
        tex=cv.copyMakeBorder(tex,ext,0,0,0,cv.BORDER_REFLECT_101)
        mat[:,2]-=mat[:,1]*ext
    out=cv.warpAffine(tex,mat,(stop-start,560),flags=cv.INTER_LINEAR)
    a=out[:,:,3].astype(np.float32)[:,:,None]*(opacity/255)
    region=bg[:,start:stop]
    region[:]=region+(out[:,:,:3].astype(np.float32)-region)*a+.49

def render(n):
    k=pose(n)
    paper=asset('paper')
    background=cv.copyMakeBorder(paper,0,0,711,995,cv.BORDER_REFLECT_101)
    scroll=(k*23)%425
    canvas=background[:,scroll:scroll+1920].copy()
    main=CUES[k][-1]
    px=main[1]+202
    # Ghosts of earlier prints move with the ground under the tracking camera.
    for i in range(3):
        dab(canvas,'wake',px-195-i*211,163-i*123,1+i*.14,-19+7*i,.82-i*.07)
    for cel in CUES[k]:dab(canvas,*cel)
    # Bursts of powder trail each point of contact.
    if main[0] in ('toe','sole','plant','swing','heel'):
        dab(canvas,'wake',px-108,260,1.28,-29,.35)
    return cv.cvtColor(canvas,cv.COLOR_BGR2RGB)

