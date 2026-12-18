"""Scene-relative paint, recovered foreground light and projected material cels."""
from press import *
from parallax import REF,project,homogeneous
from dataclasses import dataclass
@lru_cache(None)
def matrix(n):
 data=json.loads((D/'projection.json').read_text())
 return np.float32(data[str(n)])
def toplane(n,*p):return project(p,matrix(n))
def projected(n,poly):
 return project(np.float32(poly).reshape(-1,2),matrix(n)).astype('float32')
def fog(song,n,stop):
 return stack(D/song,n,stop)
def showmini(im,s,width=1920,height=1080):
 M=np.float32([[s,0.,.5*(s-1)],[0.,s,.5*(s-1)]])
 return c.warpAffine(im,M,(width,height),flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
def halfpad(im,s):
 return c.copyMakeBorder(im,1,1,1,1,c.BORDER_REPLICATE),-.5*(s+1)
def plane(st,name,bitmap,z,n,e,s=6):
 small,x=halfpad(bitmap,s)
 st.still(name+'_'+str(n),small,z,n,e,x,x,s=s)
 return showmini(bitmap,s)
@dataclass
class Material:
 name:str
 depth:float
 shape:object
 soft:float
 side:bool=True
class Forms:
 def __init__(self,n,label=None):
  self.n=n;self.name=label or shot(n).title();self.items=[]
 def add(self,name,z,shape,s=1.5,side=True):
  if len(shape) and isinstance(shape[0],np.ndarray) and shape[0].ndim==2:
   form=[np.float32(p).reshape(-1,2) for p in shape]
  else:form=[np.float32(shape).reshape(-1,2)]
  self.items.append(Material(name,z,form,s,side))
 def trace(self,name,z,points,s=1.5,d=(0.,0.),side=True):
  if isinstance(points[0],np.ndarray) and points[0].ndim==2:p=[projected(self.n,b)+np.float32(d) for b in points]
  else:p=projected(self.n,points)+np.float32(d)
  self.add(name,z,p,s,side)
 def facets(self):
  return sorted(self.items,key=lambda obj:-obj.depth)
 def broad(self,q):
  m=np.zeros((1080//q,1920//q),'uint8')
  for obj in self.items:
   if obj.side:
    for b in obj.shape:c.fillPoly(m,[np.rint((b+.5)/q-.5).astype('int32')],1)
  return m
 def inspect(self,pic):
  q=pic.copy()
  for i,v in enumerate(self.facets()):
   color=((38+i*47)%208+42,(11+i*123)%205+46,(11+i*71)%205+45)
   for p in v.shape:
    c.polylines(q,[np.rint(p).astype('int32')],True,color,2,c.LINE_AA)
    a=np.mean(p,axis=0).astype('int32')
    c.putText(q,v.name,tuple(a),0,.73,color,2,c.LINE_AA)
  return q

def tint(n,scale):
 # Blue-grey type ribbon. Its pressure changes during red flashes.
 y=scorecard().get(n,{})
 stripe=np.zeros((1080//scale,1),'float32')
 if n<4689 and n not in [4595]:
  for key in ['THE','EARTH','RIVERS','DYNASTIES']:
   for top in y.get(key,[]):
    yy=(np.arange(len(stripe),dtype='float32')+.5)*scale
    mid=top+(137 if n<4619 else 143)
    stripe[:,0]=np.maximum(stripe[:,0],fade(np.abs(yy-mid),165.,71.))
 if 4689<=n<=4713 and n>4689:
  yy=(np.arange(len(stripe),dtype='float32')+.5)*scale
  stripe[:,0]=np.maximum(fade(np.abs(yy-175),161.,45.),fade(np.abs(yy-788),155.,90.))*.76
 return stripe
def haze(st,n,stop,src,forms,s=6):
 name=forms.name
 piece=fit(src,1./s)
 inside=forms.broad(s)
 # Predict sky behind brass only from regions that the traced body never covers.
 light=c.cvtColor(piece,c.COLOR_BGR2GRAY)
 shadow=c.erode(light,c.getStructuringElement(c.MORPH_ELLIPSE,(5,5)))
 grade=c.subtract(light,shadow).astype('float32')
 energy=fade(grade,13.,2.)*(1.-inside)
 if np.sum(energy)<300:energy=fade(grade,12.,2.)
 air=weighted(piece,energy,1,(26.,13.,6.4,3.2,1.65,.8)).astype('float32')
 # Transmitted light is reconstructed separately from illuminated material.
 # Air can carry a moving low-frequency glow through an unchanging pose.
 fitmin=c.erode(piece,c.getStructuringElement(c.MORPH_ELLIPSE,(7,7))).astype('float32')
 fitmin=blur(fitmin,1.4)
 horizon=np.minimum(air,fitmin+4.)
 band=tint(n,s)
 mercury=np.minimum(np.maximum(horizon-10.,0.),np.float32([25.,21.,18.]))*band[:,:,None]*.72
 amber=np.maximum(horizon-mercury-10.,0.)*.62
 def dissolve(label,z,light):
  a=unit(np.max(light,2)/185.)
  a[a<.008]=0.
  bgr=u8(light/np.maximum(a,.005)[:,:,None])
  bgr[a<.001]=0
  pigment=np.dstack([bgr,u8(a*255.)])
  active=plane(st,name+label,pigment,z,n,stop,s)
  return pigment,active
 # The bronze is painted under both moving fields with straight-alpha transfer.
 cool,cold=dissolve('Condensation',177,mercury)
 glow,smoke=dissolve('TravelingFire',175,amber)
 def reverse(pic,im):
  trans=im[:,:,3].astype('float32')[:,:,None]/255.
  mix=im[:,:,:3].astype('float32')*trans
  return (pic-mix)/(1.-trans)
 paper=u8(reverse(reverse(air,cool),glow))
 out=plane(st,name+'Horizon',paper,3,n,stop,s)
 exposed=reverse(reverse(src.astype('float32'),cold),smoke)
 base=u8(exposed)
 return out,base,smoke,cold

def separate(st,n,e,forms,data,clean=False):
 # Each fragment group is split before the silhouette so that a flying
 # foreground shard can depart without cutting the monument behind it.
 work=Cuts(st,n,e,data,forms.name)
 for obj in forms.facets():work.cut(obj.name,obj.depth,obj.shape,soft=obj.soft)
 return work
def scattered(st,n,e,work,src,base,threshold=7.):
 # Interstitial ash and elongated sparks have no shared transform with rock.
 m=work.left
 keep=(m>0)
 if not np.any(keep):return
 # Trace luminous cores into local trails, leaving broad smoke in the atmosphere.
 glint=c.cvtColor(c.absdiff(src,base),c.COLOR_BGR2GRAY)
 bright=np.uint8((glint>=threshold)*keep)
 islands=grow(bright,3)
 y0=int(np.clip(np.mean(np.nonzero(bright)[0]) if bright.any() else 540,390,680))
 # Avoid cutting through a large component at the horizon.
 a=np.zeros_like(islands)
 a[:y0]=islands[:y0]
 b=np.zeros_like(islands)
 b[y0:]=islands[y0:]
 for label,z,v in [('UpperAsh',19,a),('LowerAsh',21,b)]:
  if not np.any(v):continue
  ink=work.rgba[:v.shape[0]].copy()
  ink[:,:,3]=m*v
  ink[ink[:,:,3]==0,:3]=0
  stamp(st,work.prefix+label+'_'+str(n),ink,z,n,e)

def radiance(st,n,e,src,ref,emitted,name):
 # Hot edges must not clip through saturated amber at a glint.
 for top,bottom,suffix in [(0,593,'High'),(593,1080,'Low')]:
  sl=np.s_[top:bottom]
  delta=c.absdiff(src[sl],ref[sl])
  overlit=np.uint8((np.max(delta,2)>7)&(np.max(src[sl],2)>150))
  if not np.any(overlit):continue
  ink=mattecut(src[sl],ref[sl],grow(overlit,1),threshold=4.,allow=.012)
  stamp(st,name+'Refract'+suffix+'_'+str(n),ink,185,n,e,0,top)
def recover(st,n,e,src,forms,patch=None,test=False):
 typ=Press(n,src)
 clean=typ.clear(src,patch)
 bg,target,veil,cold=haze(st,n,e,clean,forms)
 rgba=mattecut(target,bg,1.,threshold=4.3,allow=.022)
 work=separate(st,n,e,forms,rgba)
 scattered(st,n,e,work,target,bg)
 tone=target.copy()
 over(tone,veil);over(tone,cold)
 radiance(st,n,e,clean,tone,rgba,forms.name)
 typ.print(st,e,src,clean)
 if test:
  save(R/('Forms%d.jpg'%n),fit(forms.inspect(clean),.6))
  save(R/('Unlit%d.jpg'%n),fit(np.hstack([target,bg]),.365))
 return clean

def locked(st,n,src,prev):
 # Glints can persist across a repeated cel without freezing the smoke.
 assert n in RELIT
 q=4
 a=fit(prev,1./q);b=fit(src,1./q)
 alpha=mattecut(b,a,1.,threshold=.6,allow=.002)
 plane(st,shot(n).title()+'Transmitted',alpha,246 if n<4714 else 261,n,n,q)
def overview(st,n,src):
 scene=Scene([{'layers':st.layers}],origin=0,h=1080)
 final=scene.render(n)
 diff=c.absdiff(final,src)
 f=fit(np.hstack([src,final]),.35)
 d=fit(u8(diff.astype('float32')*6.),.45)
 save(R/('Panel%d.jpg'%n),f);save(R/('Error%d.jpg'%n),d)
 print('quality',n,round(diff.mean(),4),np.percentile(diff[:,:,1],[96,98,99,99.9]).round(1),flush=True)
 return final

def build(names,drawforms,ids=None,intro=None):
 for name in names:
  lo,hi=CUTS[name]
  samples=ids is not None
  st=fog('preview' if samples else name,lo,hi)
  expo=dict(exposed(lo,hi))
  prev=None
  for n,src in frames([t for t in expo if not samples or t in ids]):
   if n in RELIT:
    if prev is not None:locked(st,n,src,prev)
    continue
   e=n+int(n+1 in POSE)
   f=drawforms(n)
   p=intro(n,src) if intro is not None else None
   clean=recover(st,n,e,src,f,p,test=samples)
   if n+1 in RELIT:prev=src.copy()
   if samples:overview(st,n,src)
   print('paint',name,n,e,len(st.layers),flush=True)
  if not samples:st.dump()
