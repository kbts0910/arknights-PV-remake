"""Film rail and overscan references for the five poses.
The last three views share the drawing and overlap in two double exposures.
"""
from camera_rig import *
from Studio.layers import textures,draw,state
SIZES=[
  (1936,1616),(2096,1256),(2744,1064),(2672,984),(2488,1160)]
PADDING=[(8,372),(82,266),(453,107),(358,124),(76,68)]
SWAY={3502:.17,3503:.49,3504:.83,3519:.13,3520:.39,3521:.69,3522:.91}
def passage(i,n):
    if (i==3 and n<=3504) or (i==4 and n<=3522):return SWAY.get(n,1.)
    return 1.
def angle_i(n):
    return 0 if n<3436 else 1 if n<3485 else 2 if n<3503 else 3 if n<3521 else 4
def middle(i):return CUTS[i][2]
def phases(i):
    a,b,_=CUTS[i]
    return range(a,b+1)
def pose_at(i,n):
    a,b,_=CUTS[i]
    n=surface_at(n)
    return max(a,min(b,n))
@lru_cache(maxsize=1)
def readings():
    data=np.loadtxt(TRACK/'measured.csv',delimiter=',')
    fitted={i:{} for i in range(5)}
    for row in data:
        motion=transform(*row[2:5])
        i,n=map(int,row[:2])
        if i==0:motion[0,2]=-4434.
        if i==4 and n in (3546,3547):
            s=2.8493
            scale=s/motion[0,0]
            motion=transform(s,*(motion[:2,2]*scale+ORIGIN*(1.-scale)))
        if i==4 and n==3519:motion=transform(3.856,-655.,-308.)
        fitted[i][n]=motion
    return fitted
def lens(i,n=None):
    return readings()[i][pose_at(i,middle(i) if n is None else n)].copy()
def world(i):return mat(*PADDING[i])@lens(i)
def optics(i,n):return lens(i,n)@np.linalg.inv(world(i))
def capture(i,n,f,off=0,rows=None,method=c.INTER_LINEAR):
    w,h=SIZES[i]
    X=mat(0.,-off)@np.linalg.inv(optics(i,n))
    return warp(f,X,(w,h if rows is None else rows),interp=method)
def canvas(i):
    return read(MATS/(SEQUENCE[i]+'_canvas.png'))
def display(i,n,field=None):
    return warp(canvas(i) if field is None else field,optics(i,n),FIELD,c.BORDER_REPLICATE,c.INTER_LINEAR)
def texture(i,tag):
    return MATS/(SEQUENCE[i]+'_'+tag+'.png')
def blank():
    return np.zeros((816,1920),np.uint8)
def names():return SEQUENCE
def proof_stamp(i,n,f):
    scale=.37
    t=c.resize(f,None,fx=scale,fy=scale,interpolation=c.INTER_AREA)
    c.putText(t,str(n),(4,27),c.FONT_HERSHEY_SIMPLEX,.7,(76,218,251),1,c.LINE_AA)
    return t
