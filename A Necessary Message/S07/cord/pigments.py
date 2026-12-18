"""Unroll the red pigments into bands of equal width. Hue and opening
have separate controls. The screen-space paper remains still underneath."""
from .tailor import *
from scipy.ndimage import distance_transform_edt
DYE=D/'dyes'
DYE.mkdir(exist_ok=True)
NORM=144
@functools.lru_cache(None)
def size(name):
 ax,u=layout(name)
 return int(round((u[-1]-u[0])*(1.8 if ax=='u' else 1.19)))+1
@functools.lru_cache(None)
def when(name):
 t=book()['time'];st=layout(name)[1]
 active=np.zeros(len(t),bool)
 for i,n in enumerate(t):
  q=uv(name,n)
  support=(q[:,:,1]-offset(n))
  active[i]=(np.min(support)<816.+35. and np.max(support)>-35.)
 indices=np.flatnonzero(active)
 q=indices[::3 if name in ("Pendant","Gather") else 4].tolist()
 if q[-1]!=indices[-1]:q.append(indices[-1])
 return t[q]
def clean_tex(im,invalid):
 # Extrapolate the colour across any invisible edge of the strip. The hole
 # remains outside the useful range and the UV never picks up white paper.
 if invalid.all():return None
 if not invalid.any():return im
 w=im.shape[1];h=im.shape[0]
 ok=(~invalid)
 # Fill along a cross-section, preserving direction of brushwork.
 rr=np.broadcast_to(np.arange(h)[:,None],invalid.shape)
 lo=np.maximum.accumulate(np.where(ok,rr,-10000),axis=0)
 hi=np.minimum.accumulate(np.where(ok,rr,10000)[::-1],axis=0)[::-1]
 row=np.clip(np.where((rr-lo)<(hi-rr),lo,hi),0,h-1)
 xx=np.arange(w)
 v=im[row,xx[None]]
 mask=ok.any(axis=0)
 left=np.maximum.accumulate(np.where(mask,xx,-10000))
 right=np.minimum.accumulate(np.where(mask,xx,10000)[::-1])[::-1]
 lab=np.where((xx-left)<(right-xx),left,right)
 return np.ascontiguousarray(v[:,lab])
def print_band(n,name):
 pts=uv(name,n,size(name))
 pts[:,:,1]-=float(offset(n))
 t=np.linspace(0.,1.,NORM,dtype='float32')[:,None]
 v=pts[:,1]-pts[:,0]
 # Use unpolluted samples just inside the painted silhouette.
 width=np.maximum(1.,np.linalg.norm(v,axis=1))
 inward=np.minimum(.43,2.14/width)
 w=inward[None]+t*(1.-2.*inward[None])
 pc=pts[None,:,0]+w[:,:,None]*v[None]
 a=c.remap(src(n),pc,None,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
 invalid=(a[:,:,0]>163)|(pc[:,:,0]<0)|(pc[:,:,0]>1919)|(pc[:,:,1]<0)|(pc[:,:,1]>815)
 # Remove accidental warm paper at the exposed turns.
 b,g,r=c.split(a.astype('int16'))
 invalid|=(b>83)&(r-b<30)
 # Fade to neighbouring paintings as the surface scrolls into view.
 margin=np.minimum(np.minimum(pc[:,:,1],815-pc[:,:,1]),1919-pc[:,:,0])
 closeness=ease(margin,1.,15.)*(~invalid)
 return clean_tex(a,invalid),c.GaussianBlur(closeness.astype("float32"),(0,0),.9)
def extract():
 result={}
 for name in STATIONS:
  if len(sys.argv)>1 and name not in sys.argv[1:]:
   result[name]=plates()[name];continue
  exposed=[];raw=[];card=[]
  for n in when(name):
   tex,sure=print_band(n,name)
   if tex is None:continue
   exposed.append(int(n));raw.append(tex);card.append(sure)
  for i,n in enumerate(exposed):
   tv=raw[i].copy()
   m=card[i].copy()
   for k in range(1,len(exposed)):
    if m.min()>.999:break
    for ix in (i+k,i-k):
     if ix<0 or ix>=len(exposed):continue
     # The area near an aperture is repainted with a fully exposed reading
     # of that station. This suppresses the vertical streak in the tail.
     x=card[ix]
     gain=np.maximum(0.,x-m)
     if gain.max()<.001:continue
     tv=c.blendLinear(tv,raw[ix],1.-gain,gain)
     m=np.maximum(m,x)
   save(DYE/f'{name}_{n}.png',tv)
  result[name]=exposed
  print(name,len(exposed),exposed[0],exposed[-1],flush=True)
 (DYE/'keys.json').write_text(json.dumps(result,indent=1),encoding='utf8')
@functools.lru_cache(1)
def plates():return json.loads((DYE/'keys.json').read_text(encoding='utf8'))
@functools.lru_cache(27)
def dry(name,n):
 a=read(DYE/f'{name}_{n}.png')
 return a
def interval(name,n):
 k=plates()[name]
 i=np.clip(np.searchsorted(k,n),1,len(k)-1)
 a=k[i-1];b=k[i]
 f=float(unit((phase(n)-phase(a))/(phase(b)-phase(a))))
 return a,b,f
@functools.lru_cache(None)
def brush(name):
 # Fine dry-brush striation following the local direction of the threads.
 w=size(name)
 rng=np.random.default_rng(829+list(STATIONS).index(name)*83)
 def field(x,y):
  return c.resize(rng.normal(size=(y,x)).astype('float32'),(w,NORM),interpolation=c.INTER_CUBIC)
 a=field(max(5,w//72),24)*1.8+field(w//5,NORM)*.65+field(w//23,NORM)*.5
 b=field(w//40,9)*1.9+field(w//9,72)*.72
 y,x=np.indices((NORM,w),'float32')
 return a,b,x,y
def dyer(name,n):
 a,b,f=interval(name,n)
 q0=dry(name,a);q1=dry(name,b)
 t=phase(n)
 u,v,x,y=brush(name)
 s=math.sin(t*.205)*.47;co=math.cos(t*.205)*.4
 # The ochre bloom crosses the red ground at a different speed from the pull.
 reach=1.22+u*s+v*co
 Y=y+.88*np.sin(x*.023+v*.11+t*.072)
 X=x+1.13*np.cos(y*.013+u*.09-t*.13)
 prev=c.remap(q0,X+f*reach,Y+v*(f*.57),c.INTER_CUBIC,borderMode=c.BORDER_REFLECT_101)
 nxt=c.remap(q1,X-(1.-f)*reach,Y-v*((1.-f)*.57),c.INTER_CUBIC,borderMode=c.BORDER_REFLECT_101)
 w=unit(f+(u*v*.027+u*.069-v*.048)*f*(1-f)*3.4)
 colour=c.blendLinear(prev,nxt,1.-w,w)
 # Retain crisp dark pigment and the fine scratches left by the brush tip.
 grain=(u*(.64+s)+v*co)*.85
 edge=colour.astype('float32')-c.GaussianBlur(colour,(0,0),1.6).astype('float32')
 arr=colour.astype('float32')+grain[:,:,None]*np.array([.8,.94,1.])+.46*edge
 return u8(arr)
if __name__=='__main__':extract()
