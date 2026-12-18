"""Brush geometry and pressure. Only drawn masks and synthetic colour enter the cels."""
from plates import *
import re
def fade(v,low,high):
 t=unit((v-low)/(high-low));return t*t*(3.-2.*t)
def blur(a,s):return cv.GaussianBlur(a,(0,0),s) if s>.18 else a
def words(svg):
 parts=re.findall(r'[A-Z]|-?(?:\d+(?:\.\d*)?|\.\d+)',svg)
 i=0;points=[];op='M'
 while i<len(parts):
  if parts[i].isalpha():op=parts[i];i+=1
  if op=='Z':break
  j=i+dict(M=2,L=2,Q=4,C=6)[op]
  a=U(parts[i:j]).reshape(-1,2)
  if op in ['M','L']:points.append(a[0])
  else:
   start=points[-1]
   t=np.linspace(0.,1.,max(8,int(np.linalg.norm(a-start)*.22)))[1:,None]
   if op=='Q':points.extend((1-t)**2*start+2*t*(1-t)*a[0]+t**2*a[1])
   else:points.extend((1-t)**3*start+3*t*(1-t)**2*a[0]+3*t*t*(1-t)*a[1]+t**3*a[2])
  i=j
  if op=='M':op='L'
 return U(points)
def size(rect):
 l,t,r,b=rect;return r-l,b-t
def stroke(rect,*paths,radius=0,soft=.65,local=False):
 w,h=size(rect)
 mask=np.zeros((h,w),np.uint8)
 for name in paths:
  shade=0 if name.startswith('!') else 255
  q=words(name.lstrip('!'))
  if not local:q-=rect[:2]
  p=np.int32(np.rint(q*16.))
  if radius:
   cv.polylines(mask,[p],False,shade,radius,cv.LINE_AA,4)
  else:cv.fillPoly(mask,[p],shade,cv.LINE_AA,4)
 return blur(U(mask)/255.,soft)
def grain(rect,seed):
 w,h=size(rect)
 rng=np.random.default_rng(5000+seed)
 small=cv.resize(U(rng.normal(0.,1.,(h//6+1,w//5+1))),(w,h),interpolation=cv.INTER_CUBIC)
 return U(rng.normal(0.,1.,(h,w))*.67+small*.44)
def pigment(col,a):
 if np.ndim(col)==1:col=np.broadcast_to(U(col),(*a.shape,3))
 elif np.ndim(col)==2:col=np.repeat(col[:,:,None],3,2)
 return np.dstack([u8(col),u8(255.*unit(a))])
def intensity(src):
 if np.ndim(src)==1:return float(U(src)@U([.114,.587,.299]))
 if np.ndim(src)==2:return U(src)
 return U(cv.cvtColor(U(src),cv.COLOR_BGR2GRAY))
def density(paper,ink,col):
 # Optical pressure in the direction of the assigned ink.
 p=intensity(paper);s=intensity(ink);v=intensity(col)
 d=p-v
 return unit((p-s)*np.sign(d)/np.maximum(abs(d),19.))
def brush(base,ref,rect,mask,*,tint=(27.,22.,21.),chalk=False,rich=.95,
          tender=False,seed=9):
 # Fit a single contour with transmitted light or dark pigment. A partly
 # rubbed bristle may cross both a lit and a shaded part of the same object.
 x,y=field(rect)
 mat=base[slice0(rect)]
 goal=ref[slice0(rect)]
 grain0=grain(rect,seed)
 c=U(tint)+grain0[:,:,None]*(3.8 if not chalk else 2.25)
 z=intensity(goal);b=intensity(mat)
 delta=(z-b)*(1. if chalk else -1.)
 a=density(mat,goal,c)
 # Keep broken filaments, suppress flat differences between two different
 # paintings of the wall. Where paper is bare, preserve the finest dust.
 shade=(z-blur(z,3.6))*(1. if chalk else -1.)
 fine=fade(shade,1.1,19.)
 load=fade(delta,8.,49.)
 if tender:ink=.40+.60*np.maximum(fine,load)
 else:ink=.13+.87*np.maximum(fine,fade(delta,29.,105.))
 a*=ink*fade(delta,2.,16. if tender else 20.)
 a*=mask*rich*unit(1.02+.034*grain0)
 return pigment(c,a)
def crop(src,pad=3):
 area=src[:,:,3].copy()
 l,t,w,h=cv.boundingRect(np.uint8(area>1))
 assert w>0 and h>0
 x=max(l-pad,0);y=max(t-pad,0)
 out=src[y:t+h+pad,x:l+w+pad].copy()
 # Transparent texels carry only a 2px fringe, never full-colour readings.
 m=np.uint8(out[:,:,3]>0)
 halo=cv.dilate(m,None,iterations=2)-m
 color=cv.bitwise_and(out[:,:,:3],out[:,:,:3],mask=m)
 edge=cv.dilate(color,None,iterations=2)
 out[m==0,:3]=0
 out[halo>0,:3]=edge[halo>0]
 return out,x,y
class Sheet:
 def __init__(self,out='layers'):
  self.stack=Stack(D,316,351,y0=256,shape=PLANE)
  self.byframe={};self.out=out
 def stamp(self,name,rect,rgba,n,end=None,category='gust',extra=None):
  last=DUR[n] if end is None else end
  tag='B09_'+name+'_'+str(n)
  assert tag not in self.stack.files
  tex,ix,iy=crop(rgba)
  x=rect[0]+ix;y=rect[1]+iy
  assert 0<=x<x+tex.shape[1]<=1920
  assert 0<=y<y+tex.shape[0]<=560
  assert n>=316 and last<=351
  self.stack.still(tag,tex,z=50.,first=n,last=last,x=x,y=y,role=category,**(extra or {}))
  self.stack.files[tag]=True
  for k in range(n,last+1):
   self.byframe.setdefault(k,[]).append((tex,[x,y,1.,1.,0.]))
 def render(self,n,base):
  p=base.copy()
  for tex,k in self.byframe.get(n,[]):draw(p,tex,k,256)
  return p
 def finish(self):
  self.stack.dump(self.out+'.json',remove=REMOVE,origin=256,h=560,first=316,last=351)
  print(self.out,len(self.stack.layers),'tracks',len(REMOVE),'old ranges',flush=True)
