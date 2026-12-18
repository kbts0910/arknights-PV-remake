"""A timed multiplane drawing. Authored coordinates relative to the active canvas top left."""
from .source import *
import json,math,bisect
def floats(key):
 return [int(key[0])]+[round(float(t),6) for t in key[1:]]
class Stack:
 def __init__(self,f,first,last,y0=132,shape=(1920,816)):
  self.dir=Path(f)
  self.dir.mkdir(exist_ok=True,parents=True)
  self.first=first;self.last=last
  self.layers=[]
  self.y0=y0
  self.w,self.h=shape
  self.files={}
 def track(self,name,asset,z,keys,**props):
  if isinstance(asset,np.ndarray):
   filepath=save(self.dir/(name+'.png'),asset)
  else:filepath=ROOT/asset
  rows=[floats(k) for k in keys]
  assert all(a[0]<b[0] for a,b in zip(rows,rows[1:])),name
  for k in rows:k[2]+=self.y0-256
  path=filepath.relative_to(ROOT).as_posix()
  self.layers.append(dict(name=name,file=path,z=z,keys=rows,**props))
  return path
 def still(self,name,asset,z,first=None,last=None,x=0,y=0,alpha=1,s=1,angle=0,**props):
  first=self.first if first is None else first
  last=self.last if last is None else last
  return self.track(name,asset,z,[[n,x,y,s,alpha,angle] for n in sorted(set((first,last)))],**props)
 def dump(self,name='layers.json',**kwargs):
  (self.dir/name).write_text(json.dumps(dict(layers=self.layers,**kwargs),ensure_ascii=False),encoding='utf8')
def state(keys,n):
 if n<keys[0][0] or n>keys[-1][0]:return None
 j=bisect.bisect_right(keys,n,key=lambda k:k[0])
 b=keys[j-1]
 if b[0]==n:return list(b[1:])
 d=keys[j];v=(n-b[0])/(d[0]-b[0])
 return [x+(y-x)*v for x,y in zip(b[1:],d[1:])]
def over(dst,src,opacity=1.):
 if opacity<.0001:return
 if src.ndim==2:src=c.cvtColor(src,c.COLOR_GRAY2BGR)
 if src.shape[2]==3:
  if opacity>.9999:dst[:]=src
  else:c.addWeighted(dst,1-opacity,src,opacity,0,dst)
  return
 alp=src[:,:,3].astype(np.float32)*(opacity/255.)
 rgb=c.cvtColor(src,c.COLOR_BGRA2BGR)
 c.blendLinear(rgb,dst,alp,1-alp,dst)
def rect(im,x,y,s,a):
 h,w=im.shape[:2]
 M=c.getRotationMatrix2D((0.,0.),a,s);M[:,2]=x,y
 bounds=M@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1]])
 return M,np.floor(bounds.min(1)).astype(int),np.ceil(bounds.max(1)).astype(int)
def draw(dst,src,pose,origin=132):
 if pose is None:return
 x,y,s,opacity,*r=pose
 y+=256-origin
 angle=r[0] if r else 0.
 if opacity<1e-4 or s<1e-4:return
 H,W=dst.shape[:2];h,w=src.shape[:2]
 if abs(angle)<1e-5 and abs(s-1)<1e-6 and abs(x-round(x))+abs(y-round(y))<.001:
  x,y=round(x),round(y)
  x0,y0=max(0,x),max(0,y);x1,y1=min(x+w,W),min(y+h,H)
  if x1<=x0 or y1<=y0:return
  over(dst[y0:y1,x0:x1],src[y0-y:y1-y,x0-x:x1-x],opacity)
  return
 M,lo,hi=rect(src,x,y,s,angle)
 x0,y0=np.maximum(0,lo);x1,y1=np.minimum([W,H],hi)
 if x1<=x0 or y1<=y0:return
 M[:,2]-=[x0,y0]
 border=c.BORDER_CONSTANT if src.ndim==3 and src.shape[2]==4 else c.BORDER_REPLICATE
 im=c.warpAffine(src,M,(x1-x0,y1-y0),flags=c.INTER_LINEAR,borderMode=border)
 over(dst[y0:y1,x0:x1],im,opacity)
class Textures:
 def __init__(self,mb=400):
  self.cache={}
  self.size=0
  self.limit=int(mb*1024**2)
 def get(self,f):
  if f in self.cache:
   self.cache[f]=self.cache.pop(f)
   return self.cache[f]
  data=read(ROOT/f)
  assert data is not None,f
  self.cache[f]=data;self.size+=data.nbytes
  while self.size>self.limit and len(self.cache)>1:
   self.size-=self.cache.pop(next(iter(self.cache))).nbytes
  return data
textures=Textures()
class Scene:
 def __init__(self,files,origin=132,h=816,bg=0):
  self.byframe={}
  self.origin=origin;self.h=h;self.bg=bg
  ls=[]
  for f in files:
   if isinstance(f,dict):ls.extend(f['layers'])
   else:ls.extend(json.loads((ROOT/f).read_text(encoding='utf-8-sig'))['layers'])
  self.layers=sorted(ls,key=lambda l:l['z'])
  for obj in self.layers:
   keys=obj['keys']
   for n in range(keys[0][0],keys[-1][0]+1):
    self.byframe.setdefault(n,[]).append((obj,state(keys,n)))
 def render(self,n,custom=None):
  im=np.full((self.h,1920,3),self.bg,np.uint8)
  for o,p in self.byframe.get(n,()):
   if p is None or p[3]<.0001:continue
   if custom is not None and custom(im,o,p,n):continue
   draw(im,textures.get(o['file']),p,self.origin)
  return im
