"""Measure the current cut and keep a temporary cache of the two
independent drawings. No uploaded video frame is used as a layer."""
import sys,time,json
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
sys.path.insert(0,str(ROOT))
from Studio.source import *
from Studio.layers import *
from Studio import edit
from functools import lru_cache
P=np.float32
FRAME=np.s_[132:948,:]
SHAPE=(1920,816)
PAINT=D/'marks'
R=D/'review'
TMP=D/'staging'
for d in (PAINT,R):d.mkdir(exist_ok=True)
c.setNumThreads(2)
def grey(x):return c.cvtColor(x,c.COLOR_BGR2GRAY)
def luma(x):
    return c.transform(P(x),P([[.0722,.7152,.2126]]))
def raw(n,which):
    p=TMP/f'{which}_{n}.png'
    if p.is_file():return read(p)
    if which=='Old':
        from S02.verse.player import render
        return render(n)
    if which=='Now':return edit.project('S03/graves').render(n)
    return edit.image(n)[FRAME]
def old(n):return raw(n,'Old') if n<=1110 else None
def now(n):return raw(n,'Now')
def previous(n):
    if (TMP/f'Before_{n}.png').is_file():return raw(n,'Before')
    from S03.cross.transfer import render as former
    return former(n,old(n),now(n) if n>=1098 else None)
def resize(img,size):
    return c.resize(img,size,interpolation=c.INTER_AREA)
def enlarge(img,size):
    return c.resize(img,size,interpolation=c.INTER_CUBIC)
def blur(img,sigma):
    return c.GaussianBlur(img,(0,0),sigma)
def paper(n):
    x=read(D.parent/f'Slate_{n}.png')
    k=read(D.parent/f'brush_{n}.png') if n<1111 else np.full((816,1920),255,np.uint8)
    return x,k
def run():
    from S02.verse.player import render
    from S03.cross.transfer import render as transfer
    TMP.mkdir(exist_ok=True)
    t=time.monotonic()
    tiles=[]
    for n,f in grab(range(1097,1120),False):
        a=render(n) if n<=1110 else None
        b=edit.project('S03/graves').render(n) if n>=1098 else None
        if a is not None:save(TMP/f'Old_{n}.png',a)
        if b is not None:save(TMP/f'Now_{n}.png',b)
        q=transfer(n,a,b)
        save(TMP/f'Before_{n}.png',q)
        if n in (1097,1106,1111,1118):
            actual=edit.image(n)[FRAME]
            if not np.array_equal(q,actual):
                # The edit may already use the revised pressure maps.
                from S03.cross.refined.transfer import render as current
                layer=edit.project('S03/graves').render(n) if n>=1098 else None
                assert np.array_equal(current(n,a,layer),actual),n
        v=f[FRAME].copy()
        tile=resize(np.hstack([v,q]),(1156,246))
        c.putText(tile,str(n),(9,26),0,.64,(0,0,0),3,c.LINE_AA)
        c.putText(tile,str(n),(9,26),0,.64,(181,222,246),1,c.LINE_AA)
        tiles.append(tile)
        if len(tiles)>=5 or n==1119:
            save(R/f'current_{n}.jpg',np.vstack(tiles));tiles=[]
        if n in (1102,1105,1106,1107,1108,1110,1113):
            panels=[v,q]
            if a is not None:panels.append(a)
            panels.append(edit.project('S03/graves').render(n))
            save(R/f'input_{n}.jpg',np.vstack(panels))
        err=c.absdiff(v,q)
        print(n,'active/right',np.round([err.mean(),err[:,1000:].mean(),luma(v).mean(),luma(q).mean()],2),'sec',round(time.monotonic()-t,1),flush=True)
def clear_stage():
    if not TMP.exists() or TMP.is_symlink():return
    removed=0
    for key,a,b in [('Old',1097,1110),('Now',1098,1119),('Before',1097,1119)]:
        for n in range(a,b+1):
            path=TMP/f'{key}_{n}.png'
            if path.is_file() and not path.is_symlink():
                removed+=path.stat().st_size
                path.unlink()
    if not list(TMP.iterdir()):TMP.rmdir()
    print('Staging cleared, MiB',round(removed/2**20,2))
if __name__=='__main__':
    if 'clean' in sys.argv:clear_stage()
    else:run()
