"""Cameras for the common siege illustration. The 1920 x 1080 field in
F4310 is the reference plane. Mapping direction is world to camera.
"""
from painter import *
D=np.float64
ORIGIN=D([960.,540.])
REF=4310
LENSES=TRACK/'lenses.csv'
LOOKS=[('blade',4122,4132),('turn',4133,4184),('near',4185,4195),
 ('profile',4196,4209),('iris',4210,4228),('breach',4229,4252),
 ('citadel',4253,4281),('camp',4282,4327)]
ANCHORS=[4128,4172,4195,4209,4216,4235,4272,4310]
def view(n):
    return next((i for i,(_,a,b) in enumerate(LOOKS) if a<=n<=b),-1)
def names():return [look[0] for look in LOOKS]
def days(i):
    _,a,b=LOOKS[i]
    return range(a,b+1)
def beat(n):return n-sum(k<=n for k in HOLDS)
def frame_at(i):return ANCHORS[i]
def tr(s=1.,x=0.,y=0.):return D([[s,0.,x],[0.,s,y],[0.,0.,1.]])
def values(M):return float(M[0,0]),float(M[0,2]),float(M[1,2])
def shift(M):return (M[:2,2]+ORIGIN*(M[0,0]-1.))
def doll(s,x,y):return tr(s,*(D([x,y])+ORIGIN*(1.-s)))
def blend(A,B,t):return A*(1.-t)+B*t
def sample(path,n):
    keys=sorted(path)
    if n<=keys[0]:return path[keys[0]]
    if n>=keys[-1]:return path[keys[-1]]
    idx=int(np.searchsorted(keys,n))
    a,b=keys[idx-1:idx+1]
    return blend(path[a],path[b],(n-a)/(b-a))
def world_box(M):
    xy=points(np.linalg.inv(M),[[0.,0.],[1920.,1080.]])
    return xy.reshape(-1)
def mono(image):return c.cvtColor(image,c.COLOR_BGR2GRAY)
def union(mask,r):return c.dilate(mask,np.ones((2*r+1,)*2,np.uint8))
def carpet(path,clock):
    np.savetxt(path,D([[n,*values(clock[n]),*world_box(clock[n])] for n in sorted(clock)]),fmt='%.9f',delimiter=',',
        header='frame,scale,x,y,world_left,world_top,world_right,world_bottom')
@lru_cache(maxsize=8)
def load_table(path):
    data=np.loadtxt(path,delimiter=',')
    return {int(row[0]):tr(*row[1:4]) for row in data}
def lens(n):return load_table(LENSES)[surface_at(n)].copy()
def material(tag):return MATS/(tag+'.png')
