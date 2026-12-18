"""Find exposed plates and isolated flashes, independently of the render.
The scored sections use the light-table carrier: there is no solid black
backdrop in them. Harsh cuts and flashing incident plates elsewhere are
measured, never smoothed or substituted.
"""
from pathlib import Path
import cv2 as cv
import numpy as np
import json,sys
from concurrent.futures import ThreadPoolExecutor
from timeline import ROOT, ids, CUTS, DURATION
PROFILE={
    'structure':(2413,3014),
    'energy':(3083,3622),
    'originium':(3673,4173),
    'ecology':(4217,4686),
    'expedition':(4741,5175)
}
def bare(frame):
    p,f=frame
    a=cv.imread(str(p),cv.IMREAD_GRAYSCALE)
    assert a is not None and a.shape==(1080,1920),p
    x=a[:,779:]
    # In Cycles, an unassigned material can render as RGB 0/0/0. Filmed
    # black inks throughout the illuminated display are above that floor.
    zeros=cv.countNonZero(cv.compare(x,0,cv.CMP_EQ))
    return f,zeros

def check_plates(keys=None,folder='film',workers=6,subset=None):
    data={}
    with ThreadPoolExecutor(workers) as pool:
        for key in keys or PROFILE:
            a,z=PROFILE[key]
            d=ROOT/'cache'/folder/key
            t=[(d/f'{f:04d}.png',f) for f in ids(key) if a<=f<=z and (subset is None or f in subset)]
            counts=dict(pool.map(bare,t))
            data[key]=dict(checked=len(counts),first=a,last=z,maximum=max(counts.values(),default=0),
                           over_64px={f:num for f,num in counts.items() if num>64})
    return data

def flashes(source,film):
    # A large monotone change is not by itself a single-frame flash.
    # Require a polarity reversal at the same pixels on both sides.
    def analyze(mem):
        prev,curr=(cv.cvtColor(q,cv.COLOR_BGR2GRAY) for q in mem[:2])
        data=[(0,0)]
        for f in range(1,len(mem)-1):
            nxt=cv.cvtColor(mem[f+1],cv.COLOR_BGR2GRAY)
            jump=cv.subtract(cv.min(nxt,prev),curr)
            flare=cv.subtract(curr,cv.max(nxt,prev))
            data.append([cv.countNonZero(cv.compare(c,96,cv.CMP_GT)) for c in (jump,flare)])
            prev,curr=curr,nxt
        return np.array([*data,(0,0)])
    src,final=map(analyze,(source,film))
    out={}
    for key,(a,z) in PROFILE.items():
        m=final[a:z+1]
        excessive=m-np.maximum.reduce([src[a+k:z+k+1] for k in (-1,0,1)])
        score=excessive.max(axis=1)
        out[key]=dict(start=a,end=z,peak_excess=int(score.max()),peak_frame=a+int(score.argmax()),
                      inspections=[int(x+a) for x in np.flatnonzero(score>800)])
    return dict(measurement='Isolated single-frame excursions >96 luma steps, counted at 480x270.',
                ranges=out,peak_programme=[[int(f),list(map(int,final[f])),list(map(int,src[f]))]
                 for f in np.argsort(final.max(axis=1))[::-1][:16]])
if __name__=='__main__':
    cv.setNumThreads(1)
    if '--movie' in sys.argv:
        a,b=[np.load(ROOT/'cache/inspection'/f'{k}.npy',mmap_mode='r') for k in ['source','film']]
        assert len(a)==len(b)==DURATION
        print(json.dumps(flashes(a,b)))
    else:
        q=check_plates(sys.argv[1:])
        print(json.dumps(q))
