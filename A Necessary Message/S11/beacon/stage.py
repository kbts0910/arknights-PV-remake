"""Project each depth past its clean endpoints for both sides of a dissolve."""
from heavens import *
from Studio.layers import over
def prolong(rig,b,n,src,k):
 if k:
  rel=rig.H(k,n)@np.linalg.inv(rig.H(k,src))
  return c.warpPerspective(b,rel,(1920,816),flags=c.INTER_CUBIC,borderMode=c.BORDER_REFLECT_101)
 # Sample the skin of the sculpture at the destination exposure. Invert
 # the fitted movement on a 24-pixel grid. The reference frame and all
 # coordinates remain in the 1920 by 816 editorial active field.
 v,u=np.indices((34,80),dtype='float32')
 screen=np.column_stack([u.ravel(),v.ravel()])*24.+11.5
 canonical=screen.copy()
 for _ in range(2):
  projected=rig.project(canonical,n)
  canonical+=screen-projected
 d=(rig.project(canonical,src)-rig.project(canonical,n)).reshape(34,80,2)
 m=c.resize(d,(1920,816),interpolation=c.INTER_CUBIC)
 m[:,:,0]+=np.arange(1920,dtype='float32')[None,:]
 m[:,:,1]+=np.arange(816,dtype='float32')[:,None]
 return c.remap(b,m,None,c.INTER_CUBIC,borderMode=c.BORDER_REFLECT_101)

def shots(rig,k,subset=None):
 j=rig.j
 a,b=clean(j)
 ids=[n for n,last in takes(*extent(j)) if subset is None or n in subset]
 if not ids:return
 rawids=[min(b,max(a,n)) for n in ids]
 for src,pic in frames(rawids):
  for n in ids:
   if src!=min(b,max(a,n)):continue
   if n==src:yield n,n+int(n+1 in HOLDS),pic
   else:yield n,n,prolong(rig,pic,n,src,k)

def mattecut(src,bg,gate,threshold=7.,allow=.04):
 a=src.astype('float32')
 q=bg.astype('float32')
 d=a-q
 # The channel-wise bound is the minimum opacity needed to represent
 # the measured mixture in 8-bit straight alpha.
 bound=np.max(np.maximum(d/(256.-q),-d/(1.+q)),axis=2)
 energy=np.max(np.abs(d),axis=2)
 p=np.maximum(bound,unit(energy/114.))
 p*=fade(energy,threshold*.48,threshold*1.5)
 return restore(src,bg,gate,p,suppress=allow)

def under(scene,n,img=None):
 if img is None:return scene.render(n)
 for o,pose in scene.byframe.get(n,[]):draw(img,textures.get(o['file']),pose)
 return img

def overlap(bg,q,x,y):
 over(bg[y:y+q.shape[0],x:x+q.shape[1]],q)

class Cuts:
 def __init__(self,st,n,end,rgba,prefix,offset=(0,0)):
  self.st=st;self.n=n;self.end=end;self.prefix=prefix
  self.rgba=rgba;self.left=rgba[:,:,3].copy()
  self.x,self.y=offset
 def cut(self,name,z,pts=None,soft=1.,gate=None):
  if pts is not None:
   curves=[np.float32(c).reshape(-1,2) for c in pts] if isinstance(pts[0],np.ndarray) and pts[0].ndim==2 else [np.float32(pts).reshape(-1,2)]
   points=np.concatenate(curves,axis=0)-np.float32([self.x,self.y])
   d=round(soft*3+3)
   x,y=np.maximum(0,np.floor(points.min(0)).astype(int)-d)
   r,b=np.minimum([self.left.shape[1],self.left.shape[0]],np.ceil(points.max(0)).astype(int)+d+1)
   if x>=r or y>=b:return
   p=np.zeros((b-y,r-x),'float32')
   for v in curves:p=np.maximum(p,poly(v,0,p.shape,(x+self.x,y+self.y)))
   p=blur(p,soft)
   if gate is not None:p*=gate[y:b,x:r]
  elif gate is not None:
   x,y,r,b=bbox(gate>.001,1);p=gate[y:b,x:r]
  else:
   x,y,r,b=bbox(self.left,1);p=1.
  if x>=r or y>=b:return
  a=self.left[y:b,x:r]
  w=u8(a*p)
  if not np.any(w>2):return
  a[:]=u8((a.astype('float32')-w)*255./np.maximum(1.,255.-w))
  x0,y0,x1,y1=bbox(w,1)
  piece=self.rgba[y+y0:y+y1,x+x0:x+x1].copy()
  piece[:,:,3]=w[y0:y1,x0:x1]
  piece[piece[:,:,3]==0,:3]=0
  self.st.still(self.prefix+name+'_'+str(self.n),piece,z,self.n,self.end,x+x0+self.x,y+y0+self.y+132)
