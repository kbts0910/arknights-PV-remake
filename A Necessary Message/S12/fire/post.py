"""Post-exposure residual checks over the few fast handoffs.
Measure only the painting, excluding the large white sweeps.
"""
from cels import *
from anchor import estimate
GROUPS=[
 (4210,4213),(4219,4228),(4229,4234),(4247,4255)]
def infer():
    old=None
    for n,p in grab([n for a,b in GROUPS for n in range(a,b+1)],crop=False):
        if n in HOLDS:continue
        tag=scope(n)
        if old!=tag:
            old=tag
            atlas=mono(inspect(tag))
        observed=mono(p)
        keep=255-reject(n,p)
        keep[:,:213]=keep[:,1707:]=0
        if n<=4228:keep[:258]=keep[758:]=0
        elif n<=4234:keep[:590,:1090]=0
        elif n>4246:keep[344:710]=0
        pred=warp(atlas,optics(tag,n),FIELD,c.BORDER_REPLICATE)
        tests=[]
        for gain in (0.,.36,.51,.68,.85,1.,1.23,1.58):
            vel=velocity(tag,n)@np.linalg.inv(optics(tag,n))
            y=shutter(pred,vel,gain)
            loc,v=estimate((y,np.full_like(y,255)),(observed,keep),tr(),324,158,5)
            if np.linalg.norm(loc)<40:loc0=loc
            tests.append([v,gain,*loc])
        print(n,np.array(sorted(tests,reverse=True)[:3]).round(3).tolist(),flush=True)
if __name__=='__main__':infer()
