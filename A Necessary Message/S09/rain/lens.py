"""Rain study. Coordinates use the full, native 1920 × 1080 screen."""
from source import *
import json,sys
from functools import lru_cache
# The dark lead lasts two exposures. F3285 already contains the first cuff.
HOLD=(3296,3321,3345,3370,3394)
def tick(n):return n-sum(n>=q for q in HOLD)
def freeze(n):return n-1 if n in HOLD else n
def u8(a):return np.rint(np.clip(a,0,255)).astype('uint8')
def clip(v):return np.clip(v,0.,1.)
def fade(v,a,b):
 t=clip((v-a)/(b-a))
 return t*t*(3-2*t)
def blur(a,r):
 return a if r<.25 else cv.GaussianBlur(a,(0,0),r)
def up(a,size=SIZE):return cv.resize(a,size,interpolation=cv.INTER_CUBIC)
def area(a,size):return cv.resize(a,size,interpolation=cv.INTER_AREA)
def warp(a,m,wh,inv=False,interp=cv.INTER_LINEAR,border=cv.BORDER_CONSTANT):
 return cv.warpAffine(a,m,wh,flags=(cv.WARP_INVERSE_MAP if inv else 0)|interp,borderMode=border)
def put(path,im):
 path=Path(path);path.parent.mkdir(exist_ok=True,parents=True)
 assert cv.imwrite(str(path),im,[cv.IMWRITE_PNG_COMPRESSION,3])
def load(name,mode=cv.IMREAD_UNCHANGED):
 im=cv.imread(str(QA/name),mode)
 assert im is not None,'missing '+name
 return im
def gray(y):return cv.cvtColor(y,cv.COLOR_BGR2GRAY)
def dotfield(rng,shape,pitch):
 w,h=shape
 if np.isscalar(pitch):pitch=pitch,pitch
 return up(rng.standard_normal((max(int(h/pitch[1]),2),max(int(w/pitch[0]),2)),dtype=U),(w,h))
def move(x,y):return np.asarray([[1.,0.,x],[0.,1.,y]],float)
def sr(s,x=0.,y=0.,theta=0.):
 m=cv.getRotationMatrix2D((0.,0.),theta,s);m[:,2]=[x,y];return m
def parts(m):return float(np.hypot(*m[0,:2])),float(m[0,2]),float(m[1,2]),float(np.rad2deg(np.arctan2(m[0,1],m[0,0])))
def inv(m):return cv.invertAffineTransform(np.asarray(m,float))
def chain(*ms):
 a=np.eye(3)
 for m in ms:
  t=np.asarray(m)
  if t.shape==(2,3):t=np.vstack((t,[0.,0.,1.]))
  a=a@t
 return a[:2]
def transform(points,m):return points@m[:,:2].T+m[:,2]
def corners(x0=0,y0=132,x1=1920,y1=948):return U([[x0,y0],[x1,y0],[x1,y1],[x0,y1]])
def inside(points,rect):
 x,y=points.T;l,t,r,b=rect
 return (x>=l)&(x<=r)&(y>=t)&(y<=b)
def fit(p,q,eps=2.4):
 m,h=cv.estimateAffinePartial2D(np.ascontiguousarray(p,dtype=U),np.ascontiguousarray(q,dtype=U),method=cv.RANSAC,ransacReprojThreshold=eps,maxIters=3000,confidence=.998,refineIters=12)
 if m is None:return np.eye(2,3),np.zeros(len(p),bool)
 return m,h.ravel()>0

def rectmap(rect):
 l,t,r,b=rect
 return np.meshgrid(np.arange(l,r,dtype=U),np.arange(t,b,dtype=U))
def box(rect):
 l,t,r,b=rect
 return np.s_[t:b,l:r]
def samples(frames):
 return [n for n in frames if n not in HOLD]
