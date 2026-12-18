"""Combine only the rendered Blender plates. No source video is opened here."""
import sys,os
from lens import *
from timeline import CUES,DISSOLVE,OS_LEVEL,shot_at,DAMAGE
from entrance import reels,corridor,directory
from dossier import archive,bound
from sweep import screen,sync_loss
from lab_print import infusion,pills,cells
from evidence import incident,dye
from splice import transfer
os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'scripts'))
from finish import process as first_visit
from porcelain import finish_shelves
cue={f:(7451 if a==7446 else a,k) for a,z,k,_ in CUES for f in range(a,z+1)}
cue.update({f:(f,'c') for f in DAMAGE})
del cue[7447]
@lru_cache(maxsize=16)
def caption(f,k):
    rgba=read('dialogue',f)
    mask=rgba[:,:,3]
    x,y,w,h=cv.boundingRect(mask)
    assert w>0 and h>0,f
    x0,y0=max(x-12,0),max(y-12,0)
    mask=mask[y0:y+h+12,x0:x+w+12].astype('float32')/255
    if k=='b':mask=clip(blur(mask,.427)*1.022)**.799
    if k=='c':
        if f in DAMAGE:
            rng=np.random.default_rng(f)
            h1,w1=mask.shape
            u=X[:,:w1];v=Y[:h1,:]
            noise=rng.normal(0,1,(1,w1)).astype('float32')
            shake=rng.normal(0,1,(h1,1)).astype('float32')
            if f==7449:
                v=v+noise*4.8
                mask=remap(mask,u,v,cv.BORDER_CONSTANT)
                mask=.62*blur(mask,.28,1.3)+.38*blur(mask,.4,4.4)
            elif f in (7445,7446,7439):
                v=v+noise*(1.22 if f==7445 else .54)
                mask=remap(mask,u+shake*.54,v,cv.BORDER_CONSTANT)
                if f==7445:
                    mask*=cv.resize(rng.random((1,48),dtype='float32'),(w1,h1))*1.79-.43
                mask=clip(blur(mask,.69)*1.92)
            elif f==7656:
                mask=blur(remap(mask,u+shake*.61,v,cv.BORDER_CONSTANT),1.53,.69)
            elif f in (7448,7450):
                ghost=remap(mask,u,v+(5.84 if f==7448 else -8.35),cv.BORDER_CONSTANT)
                mask=remap(mask,u+shake*.52,v+noise*(.41 if f==7448 else .171),cv.BORDER_CONSTANT)
                mask=blur(.91*mask+.16*ghost,.38,.69)
        if f>=7439:
            mask=clip(blur(mask,.438)*1.062)
    alpha=mask**(.866 if k not in ('b','c') else .916)
    halo=clip(blur(mask,2.59)*1.427)**.841 if k not in ('b','c') else 0
    return x0+240,y0+990,((1.-alpha)*(1.-halo))[:,:,None],(alpha*255)[:,:,None]

def dialogue(a,f):
    if f not in cue:return a
    x,y,coverage,ink=caption(*cue[f])
    h,w=ink.shape[:2]
    region=a[y:y+h,x:x+w]
    region[:]=to8(region*coverage+ink)
    return a

@lru_cache(maxsize=6)
def imprint(frame,soft):
    rgba=read('os',frame)
    areas=[]
    for roi in (np.s_[80:255,24:602],np.s_[922:998,1540:1906]):
        mask=rgba[roi][:,:,3].astype('float32')/255
        mask=blur(mask,5.8 if soft else .39)
        areas.append((roi,mask))
    return areas
def corners(a,f):
    t=curve(f,*OS_LEVEL)
    if t<=0:return a
    white=f>=6140
    if 5461<=f<=5490 or 6145<=f<=6174 or 7663<=f<=7692 or f==7824:
        frame=f;t=1.
    else:
        frame=7692 if f>=7693 else 6200 if white else 1025
        if f in (5459,5460):return a
        if 6628<=f<=6635:t=1
    for roi,m in imprint(frame,1501<=f<=1817):
        w=t*m
        v=(252,252,253) if white else (3,4,3)
        a[roi]=wash(a[roi],v,w)
    return a

def grade(k,a,f):
    if k=='preface' or k=='outro':return blur(a,.57)
    if k=='reels':return reels(a,f)
    if k=='corridor':return corridor(a,f)
    if k=='directory':return directory(a,f)
    if k in ('kristen','structure','energy','originium','ecology','expedition'):return archive(a,f)
    if k=='bound':return bound(a,f)
    if k=='infusion':return infusion(a,f)
    if k=='pills':return pills(a,f)
    if k=='cells':return cells(a,f)
    if k=='incident':return incident(a,f)
    if k=='ink':return dye(a,f)
    if k=='transfer':return transfer(a,f)
    return a

def combine(f):
    keys=shot_at(f)
    if keys==['visit']:return finish_shelves(f) if f>=673 else first_visit(f)
    a=None
    for key in keys:
        if key=='emblem':
            plate=read(key,f)
            if a is None:a=cv.cvtColor(plate,cv.COLOR_BGRA2BGR)
            else:a=over(a,plate)
            continue
        base=grade(key,read(key,f),f)
        if a is None:a=base
        else:a=blend(a,base,curve(f,*DISSOLVE[key]))
    if 1025<=f<=7833:a=corners(a,f)
    if 6105<=f<=6139:a=sync_loss(a,f)
    if 6140<=f<=6635 or 7663<=f<=7833:a=screen(a,f)
    if 1025<=f<=6108:a=grain(a,f,.79)
    if 1025<=f<=7833:a=dialogue(a,f)
    return a

if __name__=='__main__':
    from timeline import ranges
    from concurrent.futures import ThreadPoolExecutor
    dest=ROOT/'cache'/'grade'
    dest.mkdir(parents=True,exist_ok=True)
    def write(f):
        a=combine(f)
        assert a.shape==(H,W,3)
        assert cv.imwrite(str(dest/f'{f:04d}.png'),a,[cv.IMWRITE_PNG_COMPRESSION,1])
    with ThreadPoolExecutor(max_workers=5) as pool:list(pool.map(write,ranges(sys.argv[1])))
