"""Coordinate system for F1124. A held exposure has no relative travel."""
from camera import source,F0,D,R
from Studio.source import *
from Studio.layers import Stack,Scene,state
import json
FIRST,LAST=1097,1221
HOLDS=(1099,1124,1148,1172,1197,1221)
def tick(n):
 return n-F0-sum(n>=k for k in HOLDS)+sum(F0>=k for k in HOLDS)
def scale(n):return 1+.00086*tick(n)
def pose(n,ax,x=0,y=0):
 q=tick(n)
 return x*scale(n)+q*ax,y*scale(n)-.976*q,scale(n)
def move(stack,name,img,z,x,y,ax,first=FIRST,last=LAST,alpha=1.,keyframes=()):
 ts=sorted(k for k in set([first,last,*keyframes]+[t for n in HOLDS for t in (n-1,n)]) if first<=k<=last)
 keys=[]
 for n in ts:
  xx,yy,s=pose(n,ax,x,y)
  keys.append([n,xx,yy,s,alpha(n) if callable(alpha) else alpha,0])
 return stack.track(name,img,z,keys)
def matte(bg,points,z=1.2):
 m=np.zeros(bg.shape[:2],np.float32)
 c.fillPoly(m,[np.int32(points)],1.)
 return c.GaussianBlur(m,(0,0),z) if z>0 else m
def rgba(img,a):
 out=np.empty((*a.shape,4),np.uint8)
 out[:,:,:3]=u8(img)
 out[:,:,3]=u8(unit(a)*255.)
 return out
def coords(shape):
 y,x=np.indices(shape[:2],dtype='float32')
 return x,y
def ramp(x):
 q=unit(x)
 return q*q*(3.-2*q)
def remap(im,n,ax,x0,y0,w,h):
 u,v,s=pose(n,ax,x0,y0)
 return c.warpAffine(im,np.array([[s,0.,u],[0.,s,v]]),(w,h),flags=c.INTER_CUBIC|c.WARP_INVERSE_MAP,borderMode=c.BORDER_REFLECT_101)
def field(shape,kx,ky=None,rng=None):
 h,w=shape[:2]
 if ky is None:ky=kx
 if rng is None:rng=np.random.default_rng(467)
 a=rng.standard_normal((max(2,int(h/ky)),max(2,int(w/kx))),dtype='float32')
 return c.resize(a,(w,h),interpolation=c.INTER_CUBIC)
