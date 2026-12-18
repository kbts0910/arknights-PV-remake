"""Vector boundaries and composition of editable sprites.

All painting coordinates are native pixels. Only the JSON writer converts the
vertical origin to project y=256.
"""
from lens import *
import re
def path(spec):
 # A compact absolute SVG path subset. The default command after M is L.
 tok=re.findall(r'[A-Z]|-?(?:\d+(?:\.\d*)?|\.\d+)',spec)
 cur=np.zeros(2);points=[];i=0;op='M'
 while i<len(tok):
  if tok[i].isalpha():
   op=tok[i];i+=1
  if op=='Z':break
  j=i+dict(M=2,L=2,C=6,Q=4)[op]
  coords=np.array(tok[i:j],float).reshape(-1,2)
  if op in ('M','L'):points.append(coords[0])
  elif op=='C':
   a,b,c=coords
   count=max(5,int((np.linalg.norm(a-cur)+np.linalg.norm(b-a)+np.linalg.norm(c-b))*.19))
   t=np.linspace(0,1,count+1)[1:,None]
   points.extend(cur*(1-t)**3+3*a*t*(1-t)**2+3*b*t*t*(1-t)+c*t**3)
  elif op=='Q':
   a,b=coords;t=np.linspace(0,1,30)[1:,None]
   points.extend(cur*(1-t)**2+2*a*t*(1-t)+b*t*t)
  cur=coords[-1];i=j
  if op=='M':op='L'
 return U(points)
def shape(*parts,feather=.52,where=ORIGIN,size=PLANE,stroke=0):
 z=np.zeros((size[1],size[0]),'uint8')
 for spec in parts:
  ton=0 if spec[0]=='!' else 255
  pts=np.int32(np.rint((path(spec.lstrip('!'))-where)*8))
  if stroke:cv.polylines(z,[pts],False,ton,stroke,cv.LINE_AA,3)
  else:cv.fillPoly(z,[pts],ton,cv.LINE_AA,3)
 return blur(z,feather).astype(U)/255
def paint(col,alpha):
 if np.ndim(col)<=1:col=np.broadcast_to(np.asarray(col),(*alpha.shape,3))
 if np.ndim(col)==2:col=np.repeat(col[:,:,None],3,axis=2)
 return np.dstack([u8(col) if col.dtype!='uint8' else col,u8(255.*alpha)])
def crop(mask,pad=5,epsilon=.004):
 x,y,w,h=cv.boundingRect(np.uint8(mask>epsilon))
 if w<=0 or h<=0:raise ValueError('empty mask')
 l=max(x-pad,0);t=max(y-pad,0);r=min(mask.shape[1],x+w+pad);b=min(mask.shape[0],y+h+pad)
 return l,t,r,b
def trim(im,pad=4):
 if im.shape[2]==3:return im,0,0
 x,y,r,b=crop(im[:,:,3],pad,1.)
 return im[y:b,x:r].copy(),x,y
def save(name,im,auto=True,pad=4):
 if auto:tex,l,t=trim(im,pad)
 else:tex=im.copy();l=t=0
 if tex.shape[2]==4:
  # Alpha stays straight. Expand the colour two pixels to prevent dark antialias fringes.
  alpha=tex[:,:,3];mask=np.uint8(alpha>0)
  if np.any(mask==0):
   rim=cv.dilate(mask,None,iterations=2)-mask
   clear=cv.bitwise_and(tex[:,:,:3],tex[:,:,:3],mask=mask)
   halo=cv.dilate(clear,None,iterations=2)
   tex[mask==0,:3]=0
   tex[rim>0,:3]=halo[rim>0]
 path=ART/(name+'.png');put(path,tex)
 return path.relative_to(PROJECT).as_posix(),l,t
def span(a,b):return [a,b] if a<b else [a]
def key(n,x=0.,y=0.,s=1.,a=1.,r=0.):return [int(n),float(x),float(y),float(s),float(a),float(r)]
def anchored(n,where=(0.,0.),factor=1.,a=1.,delta=(0.,0.)):
 m=matrix(n,where,delta)
 return key(n,m[0,2],m[1,2],m[0,0]*factor,a)
class Plan:
 def __init__(self):self.layers=[]
 def place(self,tag,ref,z,frames):
  file,l,t=ref;keys=[]
  for n,x,y,s,a,r in frames:
   u,v=cv.getRotationMatrix2D((0.,0.),r,s)[:,:2]@np.float64([l,t])
   keys.append([int(n),round(float(x+u),5),round(float(y+v-256),5),round(float(s),7),round(float(a),5),round(float(r),5)])
  assert keys and all(0.<=k[4]<=1. for k in keys),tag
  self.layers.append(dict(name=tag,file=file,z=float(z),keys=keys))
 def expose(self,tag,ref,z,n,m,x=0.,y=0.,s=1.,a=1.,r=0.):
  self.place(tag,ref,z,[key(q,x,y,s,a,r) for q in span(n,m)])
 def finish(self,out):
  (D/(out+'.json')).write_text(json.dumps(dict(layers=self.layers),ensure_ascii=False),encoding='utf8')
  print(out,len(self.layers),'tracks',flush=True)
def soften(im,radius,div):
 if radius<.22 and div==1:return im
 dx=im.shape[1]%div;dy=im.shape[0]%div
 if dx or dy:im=cv.copyMakeBorder(im,0,-dy%div,0,-dx%div,cv.BORDER_REPLICATE)
 a=im[:,:,3].astype(U)/255.
 p=np.dstack((im[:,:,:3]*a[:,:,None],a))
 if div!=1:p=area(p,(im.shape[1]//div,im.shape[0]//div))
 p=blur(p,radius/div)
 c=p[:,:,3]
 return paint(p[:,:,:3]/np.maximum(c,.00001)[:,:,None],c)
FOCUS=[(1327,1327,8.75,4),(1328,1328,5.17,3),(1329,1329,3.35,2),(1330,1330,2.14,2),
       (1331,1331,1.62,1),(1332,1333,1.02,1),(1334,1476,0.,1)]
def camera(plan,tag,im,z,where=ORIGIN,focus=FOCUS,shift=None):
 art,l,t=trim(im,pad=34)
 for n,m,sigma,div in focus:
  name=tag+'_%04d'%n
  a=soften(art,sigma,div)
  ref=save(name,a)
  # Pixel centres move by half a source box when focus proxies are subsampled.
  spot=(where[0]+l+(div-1)*.5,where[1]+t+(div-1)*.5)
  keys=[anchored(frame,spot,div,delta=(0.,0.) if shift is None else shift(frame)) for frame in range(n,m+1)]
  plan.place(name,ref,z,keys)
