"""Base conventions for S02/raven. Keys use global frames and y=0 at source row 256."""
from source import *
import json
W,H=1920,816
TOP=124
WIDE=(W,H)
U=np.float32
X,Y=np.meshgrid(np.arange(W,dtype='float32'),np.arange(-TOP,H-TOP,dtype='float32'))
clip=lambda m:np.clip(m,0,1)
u8=lambda m:np.rint(np.clip(m,0,255)).astype(np.uint8)
def up(im,wh=WIDE):return cv.resize(im,wh,interpolation=cv.INTER_CUBIC)
def blur(im,r):return cv.GaussianBlur(im,(0,0),r) if r>=.28 else im
def field(rng,pitch,shape=WIDE):
 w,h=shape
 if np.isscalar(pitch):pitch=(pitch,pitch)
 return up(rng.standard_normal((max(2,int(h/pitch[1])),max(2,int(w/pitch[0]))),dtype='float32'),shape)
def maskfade(x,lo,hi):
 w=clip((x-lo)/(hi-lo))
 return w*w*(3-2*w)
def wide(keys):
 v=cv.VideoCapture(str(SOURCE))
 assert v.isOpened()
 v.set(1,min(keys));kset=set(keys)
 for n in range(min(keys),max(keys)+1):
  assert v.grab()
  if n in kset:yield n,v.retrieve()[1][132:948].copy()
 v.release()
def bounds(n):
 # integer reference bounds, minus one anti-aliased row
 return int(np.clip(round(256-(n-623)*1.175),132,256))-131,int(np.clip(round(815+(n-623)*1.15),815,947))-132
def rgba(color,alpha):
 if np.ndim(color)==1:color=np.broadcast_to(np.float32(color),(*alpha.shape,3))
 if np.ndim(color)==2:color=color[:,:,None]
 return np.dstack((u8(np.broadcast_to(color,(*alpha.shape,3))),u8(255*alpha)))
def ink(alpha,color=(97,94,93),gain=None):
 return rgba(np.float32(color) if gain is None else np.float32(color)+gain[:,:,None],alpha)
def spans(a,b):return [a] if a==b else [a,b]
def write(name,im,trim=True,pad=3):
 x=y=0
 if im.shape[2]==4:
  if trim:
   x,y,w,h=cv.boundingRect((im[:,:,3]>2).astype('uint8'))
   if not w or not h:raise ValueError(name+' is empty')
   l=max(x-pad,0);t=max(y-pad,0)
   im=im[t:y+h+pad,l:x+w+pad].copy();x=l;y=t
  # extend colour ~2px past the silhouette for bilinear filtering
  # keep alpha strict. White premultiplication isn't used on white speckles.
  a=im[:,:,3]
  if np.any(a==0):
   if im.shape[0]*im.shape[1]<900000:
    mask=(a>0).astype('uint8')
    edge=cv.dilate(mask,None,iterations=2)-mask
    eroded=cv.dilate(cv.bitwise_and(im[:,:,:3],im[:,:,:3],mask=mask),None,iterations=2)
    im[edge!=0,:3]=eroded[edge!=0,:3]
    im[(edge==0)&(a==0),:3]=0
   else:im[a==0,:3]=0
 path=ART/(name+'.png')
 assert cv.imwrite(str(path),im,[cv.IMWRITE_PNG_COMPRESSION,3])
 return (path.relative_to(SOURCE.parent).as_posix(),x,y)
def at(n,x=0,y=-124,s=1,a=1,r=0):return [int(n),float(x),float(y),float(s),float(a),float(r)]
class Plan:
 def __init__(self):self.l=[]
 def place(self,category,asset,z,keys):
  path,l,t=asset
  adjusted=[]
  for n,x,y,s,a,r in keys:
   if r:
    d=cv.getRotationMatrix2D((0,0),r,s)[:,:2]@[l,t];ox,oy=d
   else:ox,oy=l*s,t*s
   adjusted.append([int(n),round(float(x+ox),5),round(float(y+oy),5),round(float(s),7),round(float(a),6),round(float(r),4)])
  self.l.append(dict(name=category,file=path,z=float(z),keys=adjusted))
 def cel(self,category,asset,z,n,m,opacity=1,x=0,y=-124,s=1):
  self.place(category,asset,z,[at(k,x,y,s,opacity) for k in spans(n,m)])
 def finish(self,name):
  out=dict(layers=self.l)
  (D/(name+'.json')).write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
  print(name,'tracks',len(self.l),flush=True)
