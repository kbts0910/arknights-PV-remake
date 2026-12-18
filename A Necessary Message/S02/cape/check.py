"""Render and compare the cut from its exported layers without using any source as a plate."""
import sys,json,math
from pathlib import Path
from functools import lru_cache
import numpy as np
ROOT=Path(__file__).resolve().parent
PROJ=ROOT.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(PROJ/'.tools'))
sys.path.insert(0,str(PROJ/'S01'))
sys.path.insert(0,str(ROOT))
import cv2 as cv
from poses import POSES
from coat import shot
cv.setNumThreads(3)
QA=ROOT/'review'
QA.mkdir(exist_ok=True)

@lru_cache(15)
def fetch(rel):
    f=cv.imread(str(PROJ/rel),cv.IMREAD_UNCHANGED)
    assert f is not None,rel
    return f
def layers():
    data=json.loads((ROOT/'layers.json').read_text(encoding='utf-8'))
    seen=set()
    for m in data['layers']:
        assert m['name'] not in seen
        seen.add(m['name'])
        assert 0<m['z']<=30
        assert m['file'].startswith('S02/cape/art/')
        assert (PROJ/m['file']).is_file()
        t=499
        for n,x,y,s,a,ang in m['keys']:
            assert t<n<=604 and s==1. and 0<=a<=1. and ang==0,m
            t=n
    return sorted(data['layers'],key=lambda m:m['z'])
def render(ls,n,skip=()):
    # All project plates are straight BGRA and stationary within an exposure.
    dst=np.zeros((560,1920,3),np.float32)
    cover=np.zeros(dst.shape[:2],np.float32)
    count=0
    for m in ls:
        k=m['keys']
        if m['name'].split('_')[0] in skip or not k[0][0]<=n<=k[-1][0]:continue
        i=max(j for j,r in enumerate(k) if r[0]<=n)
        if k[i][0]!=n:
            assert k[i][1:]==k[i+1][1:],m['name']
        _,x,y,_,a,_=k[i]
        p=fetch(m['file'])
        h,w=p.shape[:2]
        x0=max(0,x)
        y0=max(0,y)
        x1=min(1920,x+w)
        y1=min(560,y+h)
        assert x0<x1 and y0<y1,m['name']
        sub=p[y0-y:y1-y,x0-x:x1-x]
        alpha=sub[:,:,3].astype(np.float32)*(a/255.)
        roi=dst[y0:y1,x0:x1]
        roi+=(sub[:,:,:3].astype(np.float32)-roi)*alpha[:,:,None]
        cov=cover[y0:y1,x0:x1]
        cov+=(1.-cov)*alpha
        count+=1
    assert cover.min()>=.99999,(n,cover.min())
    return np.clip(dst+.5,0,255).astype('uint8'),count

def label(w,n):
    p=np.full((29,w,3),(24,22,22),np.uint8)
    cv.putText(p,'F'+str(n)+'     Reference / Reconstruction',(9,21),cv.FONT_HERSHEY_SIMPLEX,.55,(208,211,213),1,cv.LINE_AA)
    return p
def write(n,ref,rep):
    sheet=np.vstack([label(ref.shape[1],n),ref,rep])
    assert cv.imwrite(str(QA/f'F{n}.jpg'),sheet,[cv.IMWRITE_JPEG_QUALITY,97])
def qa():
    ls=layers()
    marks={m['keys'][0][0] for m in ls}
    v=cv.VideoCapture(str(PROJ/'A Necessary Message.mp4'))
    v.set(1,500)
    rows=[]
    thumbs=[]
    neck=[]
    carry=cv.cvtColor(shot.render(499),cv.COLOR_RGB2BGR)
    for n in range(500,605):
        assert v.grab()
        ref=v.retrieve()[1][256:816]
        rep,count=render(ls,n)
        if n==500:
            err=cv.absdiff(carry,rep)
            print('F499 to F500 mean',round(float(err.mean()),4),'p99',np.percentile(err,99),'max',err.max(),flush=True)
        if n in marks or n in (501,604):
            write(n,ref,rep)
        if n in POSES+[500]:
            strip=np.hstack((ref,rep))
            th=cv.resize(strip,(1680,245),interpolation=cv.INTER_AREA)
            thumbs.append(np.vstack((label(1680,n),th)))
            if n<584:
                a=np.hstack((ref[:,900:1410],rep[:,900:1410]))
                neck.append(np.vstack((label(a.shape[1],n),a)))
        delta=cv.absdiff(ref,rep)
        g0=ref[:,:,1]
        g1=rep[:,:,1]
        t0=(g0[:260,1370:1840]<205).mean()
        t1=(g1[:260,1370:1840]<205).mean()
        body=delta[:,350:900].mean()
        hair=delta[:,900:1370].mean()
        sky=delta[:275,1370:1840].mean()
        tree=delta[:365,:350].mean()
        if n>500:
            change0=cv.absdiff(ref,prevref).mean()
            change1=cv.absdiff(rep,prevrep).mean()
        else:change0=change1=0.
        row=[n,count,delta.mean(),(delta>32).mean()*100,body,hair,sky,tree,g0.mean(),g1.mean(),(g0<130).mean()*100,(g1<130).mean()*100,t0*100,t1*100,change0,change1]
        rows.append(row)
        prevref=ref.copy()
        prevrep=rep.copy()
    for k in range(0,len(thumbs),5):
        cv.imwrite(str(QA/f'sheet{k}.jpg'),np.vstack(thumbs[k:k+5]),[cv.IMWRITE_JPEG_QUALITY,93])
    for k in range(0,len(neck),3):
        cv.imwrite(str(QA/f'neck{k}.jpg'),np.vstack(neck[k:k+3]),[cv.IMWRITE_JPEG_QUALITY,96])
    v.release()
    print('frames',len(rows),'layers',len(ls),'average MAE',np.round(np.mean(rows,axis=0)[2],3),flush=True)
    header='frame,visible,MAE,pct_over32,body_MAE,hair_MAE,sky_MAE,tree_MAE,G_ref,G_rep,dark_ref,dark_rep,wash_ref,wash_rep,step_ref,step_rep'
    np.savetxt(QA/'check.csv',np.array(rows),delimiter=',',header=header,comments='',fmt='%.4f')
if __name__=='__main__':
    qa()
