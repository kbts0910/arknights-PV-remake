"""Local colour keys, ink pressure and soft-cut mattes, in active canvas coordinates."""
from study import *

def blur(a,s):
 if s<.1:return a
 if s<=7:return c.GaussianBlur(a,(0,0),s)
 q=min(max(1,min(a.shape[:2])//2),int(s/3+.99))
 x=fit(a,1/q)
 return c.resize(c.GaussianBlur(x,(0,0),s/q),(a.shape[1],a.shape[0]),interpolation=c.INTER_LINEAR)

def fade(x,lo,hi):
 v=unit((x-lo)/(hi-lo))
 return v*v*(3-2*v)

def poly(pts,soft=0,sz=(1080,1920),offset=(0,0)):
 m=np.zeros(sz,np.uint8)
 v=np.rint(np.array(pts).reshape(-1,2)-np.float32(offset)).astype('int32')
 c.fillPoly(m,[v],255,c.LINE_AA)
 return blur(m.astype('float32')/255.,soft)

def curve(pts,steps=8):
 # Cubic cardinal spline with a handle on either side of a corner.
 p=np.array(pts,'float32').reshape(-1,2)
 r=np.hstack([np.roll(p,1,axis=0),p,np.roll(p,-1,axis=0),np.roll(p,-2,axis=0)]).reshape(-1,4,2)
 v0,v1,v2,v3=(r[:,j,None] for j in range(4))
 t=np.linspace(0,1,steps,endpoint=False,dtype='float32')[None,:,None]
 return (.5*(2*v1+(-v0+v2)*t+(2*v0-5*v1+4*v2-v3)*t**2+(-v0+3*v1-3*v2+v3)*t**3)).reshape(-1,2)

def tween(keys,n):
 times=sorted(keys)
 j=np.searchsorted(times,n)
 a,b=times[max(0,j-1)],times[min(len(times)-1,j)]
 left,right=np.float32(keys[a]),np.float32(keys[b])
 if n==b or a==b:return right
 return left+(right-left)*((n-a)/(b-a))

def cut(a,src,bg=None,pad=0):
 # Recover straight colour from the estimated underpaint, without carrying
 # any uncovered paper into the animated patch. Alpha is local ink density.
 a=unit(a).astype('float32')
 if bg is not None:
  t=bg.astype('float32')
  src=u8(t+(src.astype('float32')-t)/np.maximum(.025,a)[:,:,None])
 good=a>.002
 rgb=src.copy()
 rgb[~good]=0
 if pad:
  border=~good
  for k in range(pad):
   rgb[border]=c.dilate(rgb,None)[border]
 return np.dstack([rgb,u8(a*255)])

def bbox(mask,pad=0):
 x,y,w,h=c.boundingRect(mask.astype('uint8'))
 return max(0,x-pad),max(0,y-pad),min(mask.shape[1],x+w+pad),min(mask.shape[0],y+h+pad)

def stamp(st,name,img,z,n,stop=None,x=0,y=0,pad=1,alpha=1,scale=1):
 if img.shape[2]==4:
  l,t,r,b=bbox(img[:,:,3],pad)
  if r<=l or b<=t:return None
 else:
  l=t=0;b,r=img.shape[:2]
 return st.still(name,img[t:b,l:r],z,n,n if stop is None else stop,x+l*scale,y+t*scale,alpha,scale)

def gaussian(img,s):
 if s<.3:return img
 if img.shape[2]==3:return u8(blur(img,s))
 a=img[:,:,3].astype('float32')/255
 p=blur(img[:,:,:3].astype('float32')*a[:,:,None],s)
 a=blur(a,s)
 return np.dstack([u8(p/np.maximum(a,.001)[:,:,None]),u8(a*255.)])

def restore(src,bg,gate,a,soft=0,suppress=.002,pad=0):
 # Use a geometric gate, then make pigment independent of what lay below.
 # Gate clipping should fade rather than over-saturate the edges.
 a=unit(a)
 if soft:a=blur(a,soft)
 a[a<suppress]=0
 img=cut(a,src,bg,pad)
 img[:,:,3]=u8(img[:,:,3]*gate)
 return img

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
 for o,pose in scene.byframe.get(n,[]):draw(img,textures.get(o['file']),pose,origin=0)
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
  self.st.still(self.prefix+name+'_'+str(self.n),piece,z,self.n,self.end,x+x0+self.x,y+y0+self.y)

def cover(pic,colour):
 frame=np.empty_like(pic)
 frame[:]=colour
 return frame
def exposure(alpha):
 return c.GaussianBlur(alpha,(3,3),.61)
def weighted(src,m,scale=8,levels=(24.,12.,6.,2.6,1.2)):
 # Propagate paint only from supported samples. Hidden areas use the
 # surrounding atmosphere rather than fragments of letters.
 support=m.astype('float32')
 h,w=m.shape
 def cell(a):return c.resize(a,(max(2,w//scale),max(2,h//scale)),interpolation=c.INTER_AREA)
 mass=cell(support)
 pigment=cell(src.astype('float32')*support[:,:,None])
 colour=np.zeros_like(pigment)
 colour[:]=pigment.sum(axis=(0,1))/max(.001,mass.sum())
 for s in levels:
  b=blur(mass,s)
  q=blur(pigment,s)/np.maximum(.0003,b)[:,:,None]
  a=fade(b,.002,.09)[:,:,None]
  colour=colour*(1.-a)+q*a
 return u8(c.resize(colour,(w,h),interpolation=c.INTER_CUBIC))
def remap(img,x,y):
 return c.remap(img,x.astype('float32'),y.astype('float32'),c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
def slides(clean,folder,custom=None):
 group=Scene([D/folder/'layers.json'],origin=0,h=1080)
 for n,p in frames(clean):
  yield n,p,group.render(n,custom)
