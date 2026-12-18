"""Numerical checks and unclipped full-frame contact sheets.
The default baseline is the old transfer, even if the edit was switched
after authoring. All pressure and enamel inputs are validated on disk."""
from sample import *
from S03.cross.refined.transfer import render,coating
from S03.cross.transfer import render as original
WATCH=(1097,1098,1100,1102,1103,1104,1105,1106,1107,1108,1109,1110,1111,1113,1115,1117,1118,1119)
EYE=np.s_[213:411,1308:1540]
FAN=np.s_[382:657,769:1258]
def active(q):
    out=np.zeros((1080,1920,3),np.uint8)
    out[FRAME]=q
    return out
def addbar(im,n,caption):
    out=im.copy()
    c.putText(out,f'F{n}   /   {n/25:.2f} s    {caption}',(33,80),0,1.,(194,205,214),1,c.LINE_AA)
    return out
def baseline(n,a,b):
    if (TMP/f'Before_{n}.png').is_file():return previous(n)
    return original(n,a,b.copy() if b is not None else None)
def inspect_masks():
    atlas=read(D/'wipe_atlas.png')
    assert atlas.shape==(3264,7680)
    for n in range(1098,1111):
        r,j=divmod(n-1098,4)
        b=atlas[816*r:816*(r+1),1920*j:1920*(j+1)]
        assert np.array_equal(read(D/'brush'/f'brush_{n}.png'),b),n
    model=coating()
    assert sorted(model.byframe)==list(range(1098,1119))
    assert all((ROOT/l['file']).is_file() and (ROOT/l['file']).is_relative_to(D/'marks') for l in model.layers)
    print('Atlas verified, layers',len(model.layers),'span',min(model.byframe),max(model.byframe),flush=True)
def prove():
    inspect_masks()
    rows=[];sheets=[]
    history=None
    t=time.monotonic()
    for n,f in grab(range(1097,1120),False):
        a=old(n)
        b=now(n) if n>1097 else None
        before=baseline(n,a,b)
        revised=render(n,a,b)
        if n in (1097,1119):assert np.array_equal(revised,before),n
        ref=f[FRAME]
        e0=c.absdiff(ref,before);e1=c.absdiff(ref,revised)
        series=[luma(x) for x in (ref,before,revised)]
        def means(roi):
            return [float(q[roi].mean()) for q in series]
        def averages(roi):
            return [float(q[roi].mean()) for q in [e0,e1]]
        step=[0.]*3 if history is None else [float(c.absdiff(r,v).mean()) for r,v in zip(series,history)]
        history=series
        row=[n,*averages(np.s_[:,:]),*averages(np.s_[:,960:]),*averages(EYE),*averages(FAN),*means(np.s_[:,:]),*means(np.s_[:,960:]),*means(EYE),*means(FAN),*step]
        rows.append(row)
        if n in WATCH:
            print(n,'errors active/right/eye/fan, Y, step',np.round(row[1:12]+step,2),'sec',round(time.monotonic()-t,1),flush=True)
            stack=np.vstack([addbar(f,n,'Reference'),addbar(active(revised),n,'Revised transition')])
            save(R/f'Pair_{n}.jpg',stack)
            if n in (1105,1106,1107,1108,1110,1115):
                three=np.vstack([addbar(f,n,'Reference'),addbar(active(before),n,'Former transfer'),addbar(active(revised),n,'Revised transition')])
                save(R/f'Full_{n}.jpg',three)
        tile=np.hstack([resize(x,(480,270)) for x in (f,active(before),active(revised))])
        c.putText(tile,f'F{n}       Reference                                      Original build                                  Refined',(8,22),0,.55,(178,201,222),1,c.LINE_AA)
        sheets.append(tile)
        if len(sheets)>=4 or n==1119:
            save(R/f'Overview_{n}.jpg',np.vstack(sheets))
            sheets=[]
    arr=np.asarray(rows)
    hdr='frame,maeBefore,maeAfter,rightBefore,rightAfter,eyeBefore,eyeAfter,fanBefore,fanAfter,Yref,Ybefore,Yafter,rightYref,rightYbefore,rightYafter,eyeYref,eyeYbefore,eyeYafter,fanYref,fanYbefore,fanYafter,changeRef,changeBefore,changeAfter'
    np.savetxt(R/'scores.csv',arr,fmt='%.5f',delimiter=',',header=hdr)
    print('Active aggregate',np.mean(arr[1:-1,1:9],0),flush=True)
    print('Change MAE before/after',np.mean(abs(arr[1:,-2:]-arr[1:,-3:-2]),0),flush=True)
    print('1106',np.round(arr[9],4),flush=True)
if __name__=='__main__':prove()
