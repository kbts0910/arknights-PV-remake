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
# The toe and instep are registered separately so a grounded foot leaves the
# crop with the tracked ground. A trailing heel can then pass in front.
CUES={
 350:[('retreat',655,-137,.91,1,.84),('swing',566,-57,.91,3,.94)],
 356:[('plant',322,-13,.91,.5,.96)],
 359:[('sole',119,-47,.87,.39,1)],
 362:[('settle',65,0,1,0,1),('swing',630,-31,.886,-.27,.96)],
 365:[('release',0,0,1,0,1),('lift',955,0,1,0,1)],
 368:[('release',-170,-116,.94,-1,.95),('pivot',962,0,1,0,1)],
 371:[('angle',887,0,1,0,1)],
 374:[('press',685,0,1,0,1)],
 377:[('toe',430,0,1,0,1)],
 381:[('heelback',505,0,1,0,1),('heel',120,0,1,0,1)],
 384:[('retreat',122,0,1,0,1),('stride',643,0,1,0,1)],
 387:[('retreat',-63,-102,.96,.5,.94),('suspended',830,0,1,0,1)],
 390:[('high',824,0,1,0,1)],
 393:[('land',619,0,1,0,1)],
 396:[('plant',395,0,1,0,1)],
 399:[('sole',177,0,1,0,1)],
 402:[('settle',25,6,1.09,1,1),('swing',661,0,1,0,1)],
 406:[('release',-29,12,1.12,3,1),('lift',1017,15,1.116,-.36,1)],
 409:[('release',-215,-102,1.08,1,.94),('pivot',1014,26,1.073,.29,1)],
 412:[('angle',913,29,1.077,.45,1)],
 415:[('press',702,23,1.088,1.61,1)],
 418:[('toe',507,85,1.26,-4,1)],
 421:[('toe',326,3,1.18,.5,1),('heel',-59,-107,1.11,-11,.89)],
 424:[('toe',177,-109,1.14,5,1),('stride',486,3,1.17,-3.87,1)],
 427:[('retreat',-216,-65,1.1,-2,.92),('suspended',754,-39,1.19,.29,1)],
 431:[('high',721,-37,1.17,-1.7,1)],
 434:[('land',572,-23,1.13,1.19,1)],
 437:[('plant',380,18,1.07,-1,1)],
 441:[('sole',135,-67,1.05,1,1)],
 443:[('settle',-134,-124,1.03,-4,.9),('swing',447,-84,.99,-3,1)],
 446:[('release',-96,-99,.95,-4,.94),('lift_446',837,-90,.98,-3,1)],
 449:[('pivot_449',937,-69,1.02,0,1)],
 452:[('angle_452',858,-53,1,0,1)]
}
def pose(n):return max((k for k in CUES if k<=n),default=350)

@lru_cache(None)
def asset(name):
    if name in ('lift_446','pivot_449','angle_452'):
        from .glaze import shape
        return shape(name,asset(name.split('_')[0]))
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
        ext=124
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

