"""Display-referred photochemical finish. No access to reference imagery."""
from functools import lru_cache
from math import sin,cos,exp
import cv2 as cv
import numpy as np
from timeline import ROOT
cv.setNumThreads(1)
W=1920
H=1080
Y=np.arange(H,dtype=np.float32).reshape(-1,1)
X=np.arange(W,dtype=np.float32).reshape(1,-1)
U=np.arange(256,dtype=np.float32)
PLATES=ROOT/'cache/film'
def read(k,f):
    path=PLATES/k/f'{f:04d}.png'
    im=cv.imread(str(path),cv.IMREAD_UNCHANGED)
    shape=(90,1440) if k=='dialogue' else (H,W)
    if im is None or im.shape[:2]!=shape:raise ValueError(f'Invalid plate at {path}')
    return im

def curve(f,*keys):
    return float(np.interp(f,*zip(*keys)))

def clip(a):return np.clip(a,0.,1.)
def smooth(a):
    a=clip(a)
    return a*a*(3.-2.*a)
def to8(a):return np.clip(a+.5,0,255).astype('uint8')

def mask(x,y,w,h,soft):
    a=smooth((X-x)/soft)*smooth((x+w-X)/soft)
    b=smooth((Y-y)/soft)*smooth((y+h-Y)/soft)
    return a*b

def spot(x,y,w,h):
    return np.exp(-((X-x)/w)**2)*np.exp(-((Y-y)/h)**2)

def look(im,src,dst,shift=(0,0,0)):
    base=np.interp(U,src,dst)
    table=to8(base[:,None]+np.array(shift)[None,:])
    return cv.LUT(im,table[None,:,:])

def blend(a,b,w):
    if np.ndim(w)==0:return cv.addWeighted(a,1.-w,b,w,0)
    m=np.broadcast_to(w,a.shape[:2]).astype('float32',copy=False)
    return cv.blendLinear(a,b,1.-m,m)

def over(bg,rgba,opacity=1.):
    return blend(bg,cv.cvtColor(rgba,cv.COLOR_BGRA2BGR),rgba[:,:,3].astype('float32')*(opacity/255.))

def wash(im,c,m):
    if np.ndim(m)==0:return blend(im,np.full_like(im,c),m)
    return blend(im,np.full_like(im,c),m)

def blur(im,s,sy=None):
    if sy is None:sy=s
    if max(s,sy)<.27:return im
    s=max(.1,s);sy=max(.1,sy)
    h,w=im.shape[:2]
    r=min(8,max(1,int(min(s,sy)/2.32)))
    if r>1:
        tiny=cv.resize(im,(max(1,w//r),max(1,h//r)),interpolation=cv.INTER_AREA)
        tiny=cv.GaussianBlur(tiny,(0,0),s/r,sigmaY=sy/r)
        return cv.resize(tiny,(w,h))
    return cv.GaussianBlur(im,(0,0),s,sigmaY=sy)

def focus(im,x,y,w,h,sigma,feather=32,strength=1):
    l,t=max(0,int(x)),max(0,int(y))
    r,d=min(im.shape[1],int(x+w)),min(im.shape[0],int(y+h))
    if r<=l or d<=t:return im
    area=im[t:d,l:r]
    a=smooth((X[:,l:r]-x)/feather)*smooth((x+w-X[:,l:r])/feather)
    b=smooth((Y[t:d]-y)/feather)*smooth((y+h-Y[t:d])/feather)
    area[:]=blend(area,blur(area,sigma),a*b*strength)
    return im

def remap(im,x,y,border=cv.BORDER_REFLECT_101,linear=cv.INTER_LINEAR):
    x,y=np.broadcast_arrays(x,y)
    return cv.remap(im,x.astype('float32',copy=False),y.astype('float32',copy=False),linear,borderMode=border)

def excursion(im,x0,y0,range_,n=7):
    if range_<.001:return im
    h,w=im.shape[:2]
    acc=np.zeros_like(im,dtype=np.float32)
    for offset in np.linspace(-range_,range_,n,dtype=float):
        scale=1+float(offset)
        aff=np.array([[scale,0,x0*(1-scale)],[0,scale,y0*(1-scale)]],dtype='float32')
        cv.accumulate(cv.warpAffine(im,aff,(w,h),borderMode=cv.BORDER_REFLECT_101),acc)
    return cv.convertScaleAbs(acc,alpha=1/n)

def rgb(im,dx,dy=0):
    h,w=im.shape[:2]
    b,g,r=cv.split(im)
    if np.ndim(dx)==0 and np.ndim(dy)==0:
        def move(q,k):
            return cv.warpAffine(q,np.float32([[1,0,k*dx],[0,1,k*dy]]),(w,h),borderMode=cv.BORDER_REFLECT)
        return cv.merge((move(b,-1),g,move(r,1)))
    x=X[:,:w];y=Y[:h]
    return cv.merge((remap(b,x+dx,y+dy),g,remap(r,x-dx,y-dy)))

def halo(im,strength,threshold=176,size=13):
    h,w=im.shape[:2]
    small=cv.resize(im,(w//4,h//4),interpolation=cv.INTER_AREA)
    light=cv.subtract(small,(threshold,)*4)
    light=cv.resize(cv.GaussianBlur(light,(0,0),size/4),(w,h))
    return cv.addWeighted(im,1,light,strength,0)

@lru_cache(maxsize=10)
def stock(strength):
    # Non-repeating shutter positions within a fixed sheet of fine grain.
    rng=np.random.default_rng(7714)
    return np.uint8(np.clip(np.rint(rng.standard_normal((1440,2370),dtype=np.float32)*strength+128),0,255))

def grain(im,f,s=1):
    if s<=0:return im
    i=(f*133+f*f*101)%349;j=(f*169+f*f*43)%443
    a=stock(s)[i:i+im.shape[0],j:j+im.shape[1]]
    return cv.addWeighted(im,1,cv.cvtColor(a,cv.COLOR_GRAY2BGR),1,-128)

def gate(a,top=162,bottom=932,tone=0):
    a[:top]=tone
    a[bottom:]=tone
    return a
