"""Perspective and parallax rig for the lateral chessboard dolly."""
from table_props import *
from math import exp
import csv
FIXES=CAM/'table_track.json'
PASS=[2016,2017,2018,2019,2020,2022,2024,2026,2028,2031,2035,2040,2045,2050,2054,2059,2065,2070,2075]
FOV=[2016,2076]
def objects():
    return {int(k):v for k,v in json.loads(TOOL.read_text()).items()}
def placement(stamp,n):
    i=stamp['id']
    p=P(stamp['world'])
    xy=screen_points(n,p)
    x,y=xy
    model=P(stamp['center'])
    dx,dy=xy-model
    tilt=.0073*dx if i not in (14,15,16,23) else .003*dx
    k=1.+(dy*.000185+dx*(x+model[0]-1920.)*3.75e-8)
    return xy,float(np.clip(k,.81,1.12)),float(np.clip(tilt,-8.,8.))
def affine(angle,scale):
    return c.getRotationMatrix2D((0.,0.),angle,scale)[:,:2]
def match(piece,sample,missing,damp):
    # Normalized, weighted gradients. Exclude the letters and hovering
    # sparks, and reject poses which track too little of the model.
    weight=unit((piece[:,:,3].astype(np.float32)-17.)/211.)
    valid=1.-missing
    channel=lambda a:(a[:,:,1].astype(np.float32)*.68+a[:,:,2].astype(np.float32)*.32)
    p=channel(piece)
    q=channel(sample)
    def grad(f):return blur(f,1.05)-blur(f,6.)
    value=diffuse(np.repeat(p[:,:,None],3,axis=2),weight)[:,:,1]
    u=grad(value)
    # Work around the intense irradiance at the edges of typography.
    smooth=blur(valid,4.)
    fallback=blur(valid*q,4.)/np.maximum(.01,smooth)
    v=grad(valid*q+missing*fallback)
    ccf=lambda a,b:c.matchTemplate(a,b,c.TM_CCORR)
    dot=ccf(v*valid,u*weight)
    qnorm=ccf(v*v*valid,weight)
    pnorm=ccf(valid,u*u*weight)
    overlap=ccf(valid,weight)/max(1.,weight.sum())
    total=np.sqrt(np.maximum(1.,pnorm*qnorm))
    score=dot/total
    h,w=score.shape
    x,y=coords(h,w)
    r=np.hypot(x-(w-1)*.5,y-(h-1)*.5)
    score=score*unit(overlap/.56)-.21*(r/damp)**1.53
    _,best,_,peak=c.minMaxLoc(score)
    i,j=peak
    dx=i-(w-1)//2
    dy=j-(h-1)//2
    return float(dx),float(dy),float(best),float(overlap[j,i])
def survey():
    objs=objects()
    stamps={i:read(HOME/(s['label']+'.png')) for i,s in objs.items()}
    rows=[]
    for n,f,mask in guide_frames(PASS):
        for i,stamp in objs.items():
            if i in AUGMENT:continue
            center,k,tilt=placement(stamp,n)
            x,y=center
            if x<-12. or x>1932. or y<-10. or y>823.:continue
            tile=stamps[i]
            h,w=tile.shape[:2]
            r=56 if n<=2020 else 26
            c0=P([w//2,h//2])
            M=affine(tilt,k)
            move=(M@P(stamp['sprite']))+c0
            A=np.hstack((M,move.reshape((2,1))))
            patch=straight(c.warpAffine(premul(tile),A,(w,h),flags=c.INTER_LINEAR))
            target=(int(round(x))-w//2-r,int(round(y))-h//2-r)
            coords0=mat(*-P(target))
            full=(w+2*r,h+2*r)
            local=camera(f,coords0,full)
            valid=camera(1.-mask,coords0,full)
            dx,dy,score,overlap=match(patch,local,1.-valid,r)
            rows.append([i,n,round(float(x),1),round(float(y),1),dx,dy,round(score,3),round(overlap,2)])
        print(n,flush=True)
    rows.sort()
    with (CAM/'table_track.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow(['id','n','x','y','dx','dy','confidence','visible'])
        writer.writerows(rows)
    output={}
    for i,obj in objs.items():
        estimates={n:[dx,dy] for index,n,x,y,dx,dy,s,o in rows if index==i and
                   o>.21 and s>(.20 if n<=2020 else .31) and np.hypot(dx,dy)<(57 if n<=2020 else 27)}
        if i not in AUGMENT:estimates[obj['n']]=[0.,0.]
        if not estimates:estimates={2016:[0.,0.]}
        output[i]={k:estimates[k] for k in sorted(estimates)}
    FIXES.write_text(json.dumps(output),encoding='utf8')
if __name__=='__main__':survey()
