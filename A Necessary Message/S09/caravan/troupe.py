"""Dress the five poses, animate their camera tracks and expose them.
The head, cloth and prop cels stay separate even while the shutter is
open. Groups of adjacent poses share an exposure. Rapid hand-off frames
use the source-over inversion at the end to cross-fade two entire casts.
"""
from shutter import *
from ensemble import SETS
from Studio.layers import over
GROUPS=[
 [(3400,3435,0)],
 [(3436,3484,0)],
 [(3485,3485,3485),(3486,3487,3486),(3488,3489,3488),(3490,3492,3490),
  (3493,3499,0),(3500,3501,3501),(3502,3502,3502),(3503,3504,3503)],
 [(3502,3502,3502),(3503,3503,3503),(3504,3504,3504),(3505,3507,3506),
  (3508,3510,3509),(3511,3517,0),(3518,3519,3519),(3520,3520,3520),
  (3521,3522,3521)],
 [(3519,3519,3519),(3520,3520,3520),(3521,3521,3521),(3522,3522,3522),
  (3523,3524,3524),(3525,3526,3525),(3527,3528,3527),(3529,3535,0),
  (3536,3539,3538),(3540,3543,3542),(3544,3545,3545),(3546,3546,3546),
  (3547,3547,3547),(3548,3548,0)]]
STAGES=[5,5,5,22,42]
SPARE=63
SHIFT={}
DRESS={}
INTENSITY={}
# Small residuals from a joint registration of the two moving subjects
# (handoff.py). Every entry is in screen pixels, compare at native size.
EXCHANGE={
 (2,3485):(5.1,1.78,-52.0,-7.86),
 (2,3502):(.9,-.36,-26.03,-7.86),(3,3502):(14.12,10.34,28.52,9.65),
 (2,3503):(-4.35,4.04,-39.52,-9.95),(3,3503):(7.31,8.82,21.8,8.29),
 (2,3504):(-2.42,4.34,-39.52,-9.95),(3,3504):(-.87,.25,16.47,7.12),
 (3,3519):(-1.58,-.96,16.7,8.7),(4,3519):(-1.66,-1.53,-41.78,7.11),
 (3,3520):(-.58,-.41,24.54,12.89),(4,3520):(-1.1,2.3,-33.46,4.),
 (3,3521):(-20.71,-8.03,35.36,14.63),(4,3521):(-1.51,.2,-26.8,3.58),
 (3,3522):(-28.75,-21.88,45.81,15.79),(4,3522):(-1.89,.03,-21.23,3.71),
 (4,3545):(-.12,.03,-16.91,-6.58),(4,3546):(1.66,-.11,-21.88,-13.84),
 (4,3547):(.07,-.24,-30.04,-34.63)}
OVERLAPS={(3,3502):.196,(3,3503):.5252,(3,3504):.8073,
          (4,3519):.1136,(4,3520):.3567,(4,3521):.6219,(4,3522):.8317}
def clamp(a,b,lo,hi):return max(lo,min(hi,a)),max(lo,min(hi,b))
@lru_cache(maxsize=1)
def measurements():
    rows=np.loadtxt(TRACK/'shutter.csv',delimiter=',')
    return {(int(row[0]),int(row[1])):row for row in rows}
def haze(i,n):
    if i<2:return 1.
    if (i,n) in OVERLAPS:return OVERLAPS[i,n]
    return float(measurements()[i,surface_at(n)][3])
def shock(i,m):
    if not m:return np.zeros((3,3))
    if (i,m) in EXCHANGE:
        _,_,sx,sy=EXCHANGE[i,m]
        dx,dy=D([sx,sy])/optics(i,m)[0,0]
        return D([[0.,0.,dx],[0.,0.,dy],[0.,0.,0.]])*INTENSITY.get((i,m),1.)
    row=measurements()[i,m]
    d,dx,dy=row[4:7]*row[2]
    gain={
      (2,3486):.86,(2,3488):.84,(2,3490):.81,(2,3501):.9,
      (3,3502):.78,(3,3503):.89,(3,3519):.88,(3,3521):.8,
      (4,3524):.96,(4,3527):.84,(4,3545):.91}
    return D([[d,0.,dx],[0.,d,dy],[0.,0.,0.]])*gain.get((i,m),1.)*INTENSITY.get((i,m),1.)
def bounds(i,a,b,sharp):
    w,h=SIZES[i]
    if sharp:return (0,0,w,h)
    p=np.concatenate([points(np.linalg.inv(optics(i,n)),[[-SPARE,-SPARE],[1920+SPARE,816+SPARE]]) for n in range(a,b+1)])
    left,top=np.maximum([0,0],np.floor(p.min(0))).astype(int)
    right,bottom=np.minimum([w,h],np.ceil(p.max(0))).astype(int)
    return left,top,right,bottom
def tint(i,name):
    return DRESS.get((i,name),[1.,1.,1.])
def place(i,name,n,xy):
    X=optics(i,n)@mat(*xy)
    pos=SHIFT.get((i,name),None)
    if pos: X=X@mat(*timed(pos,n))
    s,x,y=fields(X)
    if (i,n) in EXCHANGE:
        dx,dy,_,_=EXCHANGE[i,n]
        x+=dx
        y+=dy
    return [n,x,y+132.,s,haze(i,n),0.]
def cut(src,mask,fence):
    # A low-resolution paint extension gives the next cel its own backing.
    # Keep the two-pixel antialiasing margin out of this fill operation.
    blocked=shrink(fence,3)
    if blocked.any():
        h,w=mask.shape
        size=(max(3,w//6),max(3,h//6))
        visible=np.minimum(255.,P(255-blocked))*P(mask)/65025.
        m=c.resize(visible,size,interpolation=c.INTER_AREA)
        if m.max()>.3:
            down=np.zeros((size[1],size[0],3),np.float32)
            for j in range(3):
                down[:,:,j]=c.resize(src[:,:,j]*visible,size,interpolation=c.INTER_AREA)/np.maximum(.001,m)
            base=u8(carry(down,unit(m*1.2)))
            under=c.resize(base,(w,h),interpolation=c.INTER_CUBIC)
            src=src.copy()
            region=blocked>252
            src[region]=under[region]
    a=blur(spread(mask,1),.61)
    return np.dstack((src,a))
def pieces(i):
    src=canvas(i)
    w,h=SIZES[i]
    occupied=np.zeros((h,w),np.uint8)
    layers=[('paper',None),*SETS[i].items()]
    for z,(name,path) in reversed(list(enumerate(layers,STAGES[i]))):
        a=np.zeros((h,w),np.uint8)
        if path is None:a[:]=255
        else:c.fillPoly(a,[np.int32(path)],255,lineType=c.LINE_AA)
        x,y,ww,hh=c.boundingRect(a)
        x0,x1=clamp(x-SPARE,x+ww+SPARE,0,w)
        y0,y1=clamp(y-SPARE,y+hh+SPARE,0,h)
        crop=np.s_[y0:y1,x0:x1]
        img=cut(src[crop],a[crop],occupied[crop])
        color=tint(i,name)
        if np.any(D(color)!=1.):
            img[:,:,:3]=u8(img[:,:,:3]*P(color))
        yield name,z,img,x0,y0
        np.maximum(occupied,a,out=occupied)
def expose(pic,motion,xy):
    if not np.any(motion):return pic
    # Warp the premultiplied colour, then unassociate for Blender.
    dx,dy=xy
    M=mat(-dx,-dy)@motion@mat(dx,dy)
    data=pic.copy()
    for channel in range(3):
        data[:,:,channel]=c.multiply(data[:,:,channel],data[:,:,3],scale=1./255.)
    out=shutter(data,M,1.)
    valid=out[:,:,3]>1
    for channel in range(3):
        chan=c.divide(out[:,:,channel],out[:,:,3],scale=255.)
        chan[~valid]=0
        out[:,:,channel]=chan
    return out
def cross(image,prior,alpha):
    # If a stack is exposed at alpha f, this isolates its colour weight.
    # Overlap with upper layers is already included in prior coverage.
    top=P(prior)/255.
    cov=P(image[:,:,3])/255.
    gain=(1.-top)/np.maximum(.001,1.-alpha*top)
    image[:,:,3]=u8(cov*gain*255.)
    prior[:]=u8((top+(1.-top)*cov)*255.)
def next_name(i,name,key):
    return f'{SEQUENCE[i]}_{name}_{key}' if key else f'{SEQUENCE[i]}_{name}_still'
def run(i):
    board=Board()
    w,h=SIZES[i]
    poses=GROUPS[i]
    zones={a:bounds(i,a,b,key==0) for a,b,key in poses}
    prior={a:np.zeros((h,w),np.uint8) for a,b,key in poses if haze(i,a)<1.}
    for name,z,pic,x0,y0 in pieces(i):
        cache={}
        for a,b,key in poses:
            left,top,right,bottom=zones[a]
            u,v=max(x0,left),max(y0,top)
            r,s=min(x0+pic.shape[1],right),min(y0+pic.shape[0],bottom)
            if u>=r or v>=s:continue
            sample=pic[v-y0:s-y0,u-x0:r-x0]
            if not np.any(sample[:,:,3]):continue
            f=haze(i,a)
            assert abs(haze(i,b)-f)<1e-6
            stem=next_name(i,name,key)
            if stem in cache:
                path,du,dv=cache[stem]
                keys=[place(i,name,n,(du,dv)) for n in range(a,b+1)]
                board.put(stem+'_'+str(a),z,path,keys,trim=False)
                continue
            image=expose(sample,shock(i,key),(u,v))
            if f<1.:
                image=image.copy()
                cross(image,prior[a][v:s,u:r],f)
                if not np.any(image[:,:,3]):continue
            xx,yy,ww,hh=c.boundingRect(image[:,:,3])
            l,t=max(0,xx-2),max(0,yy-2)
            du,dv=u+l,v+t
            img=image[t:yy+hh+2,l:xx+ww+2]
            keys=[place(i,name,n,(du,dv)) for n in range(a,b+1)]
            path=board.put(stem,z,img,keys,trim=False)
            cache[stem]=path,du,dv
        print(SEQUENCE[i],name,len(cache),flush=True)
    board.marked(SEQUENCE[i])
    print(SEQUENCE[i],len(board.layers),'layers',flush=True)
def build(groups):
    for i in groups:run(i)
if __name__=='__main__':build(list(map(int,sys.argv[1:])) or range(5))
