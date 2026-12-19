"""Register the engraving, the sword and both title lines to the source, and match the paper.

The cels keep their authored shapes, keys and holds. A smooth displacement,
measured once against the local source, carries the wave through the ornament
and the small slips of the lettering. The unburnt paper follows the source
level cell by cell while the strokes keep their tone.
Bake with python -m S02.raven.register [field] [paper]. The renderer reads
only register.npz and exposure.npz.
"""
from functools import lru_cache
from Studio.source import ROOT,c,np,grab,unit,u8
from Studio.layers import draw,textures

FIRST,LAST=625,845
OPEN=605  # the paper level is matched from the first title frame
STORE=ROOT/'S02/raven/register.npz'
LEVELS=ROOT/'S02/raven/exposure.npz'
CELLS=(160,68)
INK=100.  # engraving tone that the paper lift leaves in place
GROUPS=(('R06','R07'),('R21',))
GRID=(240,102)  # one sample every 8 pixels of the 1920 x 816 canvas
LIMIT=14.
HALF=(960,408)

@lru_cache(96)
def white(path):
 t=textures.get(path).copy()
 t[:,:,:3]=255
 return t

def cel(scene,o,p):
 # Premultiplied colour and coverage of one cel on the canvas.
 rgb=np.zeros((816,1920,3),np.uint8)
 cov=np.zeros((816,1920,3),np.uint8)
 draw(rgb,textures.get(o['file']),p,scene.origin)
 draw(cov,white(o['file']),p,scene.origin)
 return rgb,cov[:,:,0]

def group(o):
 return next((i for i,names in enumerate(GROUPS) if o['name'][:3] in names),None)

def coverage(scene,n,g):
 cov=np.zeros((816,1920),np.float32)
 for o,p in scene.byframe.get(n,()):
  if p is None or p[3]<1e-4 or group(o)!=g:continue
  a=cel(scene,o,p)[1].astype(np.float32)/255.
  cov=cov+a*(1-cov)
 return cov

KERNEL=c.getStructuringElement(c.MORPH_ELLIPSE,(9,9))
def tone(bgr):
 # Ink below the local paper level, and white type above it, at half size.
 g=c.resize(c.cvtColor(bgr,c.COLOR_BGR2GRAY),HALF,interpolation=c.INTER_AREA)
 paper=c.GaussianBlur(c.morphologyEx(g,c.MORPH_CLOSE,KERNEL),(0,0),2).astype(np.float32)
 floor=c.GaussianBlur(c.morphologyEx(g,c.MORPH_OPEN,KERNEL),(0,0),2).astype(np.float32)
 f=g.astype(np.float32)
 return unit((paper-f)/60.),unit((f-floor)/45.)*unit((f-170.)/40.)

def measure(ref,own,weight,rows):
 # Source position y shows the cel content found at y + flow(y).
 flow=c.calcOpticalFlowFarneback(u8(ref*255),u8(own*255),None,.5,4,15,5,7,1.5,c.OPTFLOW_FARNEBACK_GAUSSIAN)
 w=(ref*weight).astype(np.float32)
 w[:rows[0]]=0;w[rows[1]:]=0
 s=c.GaussianBlur(w,(0,0),9)+1e-6
 field=np.dstack([c.GaussianBlur(flow[...,i]*w,(0,0),9)/s for i in (0,1)])
 field*=2*unit(s/.04)[...,None]
 mag=np.hypot(field[...,0],field[...,1])
 field*=np.minimum(1.,LIMIT/np.maximum(mag,1e-6))[...,None]
 return c.resize(field,GRID,interpolation=c.INTER_AREA),float(np.median(np.hypot(flow[...,0],flow[...,1])[w>.2]))*2 if (w>.2).any() else 0.

def bake():
 from Studio.edit import project,aperture
 scene=project('S02/raven')
 fields=np.zeros((LAST-FIRST,len(GROUPS),GRID[1],GRID[0],2),np.float16)
 for n,ref in grab(range(FIRST,LAST),False):
  a,b=aperture(n)
  rows=(max(0,(a-132)//2+6),min(408,(b-132)//2-6))
  src=tone(ref[132:948])
  own=tone(scene.render(n))
  log=[]
  for g in range(len(GROUPS)):
   weight=c.resize(coverage(scene,n,g),HALF,interpolation=c.INTER_AREA)
   weight=c.dilate(weight,KERNEL)
   f,err=measure(src[g],own[g],weight,rows)
   fields[n-FIRST,g]=f
   log.append(f'{err:5.2f}')
  print(n,*log,flush=True)
 np.savez_compressed(STORE,field=fields)

CLOSE=c.getStructuringElement(c.MORPH_ELLIPSE,(9,9))
def sheet(bgr):
 # Paper level per channel at half size, once the engraving is closed away.
 half=c.resize(bgr,HALF,interpolation=c.INTER_AREA)
 return c.morphologyEx(half,c.MORPH_CLOSE,CLOSE).astype(np.float32)

def exposure():
 # Unburnt paper only: the sword, the type and every charred edge are left out.
 from Studio.edit import project,aperture
 from S02.verse.player import heat,heat_layer
 scene=project('S02/raven')
 shrink=lambda q:c.resize(q,HALF,interpolation=c.INTER_AREA)
 cell=lambda q:c.resize(q,CELLS,interpolation=c.INTER_AREA)
 sums=[]
 for n,ref in grab(range(OPEN,LAST),False):
  a,b=aperture(n)
  src=sheet(ref[132:948]);mine=sheet(scene.render(n))
  w=unit((np.minimum(src.mean(2),mine.mean(2))-140.)/30.)
  w[:max(0,(a-132)//2+6)]=0;w[min(408,(b-132)//2-6):]=0
  hide=shrink(coverage(scene,n,1))
  for o,p in scene.byframe.get(n,()):
   if p is not None and o['name'].startswith('R07'):
    hide=np.maximum(hide,shrink(cel(scene,o,p)[1].astype(np.float32)/255.))
  if n>=746:
   burn,edge=heat_layer(n,*heat())
   hide=np.maximum(hide,unit(4*shrink(np.maximum(burn,edge[:,:,3].astype(np.float32)/255.))))
  w*=1-c.dilate(hide,CLOSE,iterations=3)
  sums.append(np.dstack([cell(w)]+[cell(w*src[:,:,i]) for i in range(3)]+[cell(w*mine[:,:,i]) for i in range(3)]))
  print(n,f'{w.mean():.3f}',flush=True)
 settle(np.array(sums,np.float32))

def settle(sums):
 # Share support over neighbouring frames, then nearby cells, then the whole sheet.
 from scipy.ndimage import gaussian_filter,gaussian_filter1d
 sums=gaussian_filter1d(sums,1.5,axis=0,mode='nearest')
 mean=lambda q:q[...,1:]/np.maximum(q[...,:1],1e-4)
 paper=np.zeros((len(sums),CELLS[1],CELLS[0],6),np.float32)
 for i,s in enumerate(sums):
  near=gaussian_filter(s,(3,3,0));far=gaussian_filter(s,(18,18,0))
  trust=unit(near[...,:1]/.25)
  m=trust*mean(near)+(1-trust)*mean(far)
  # Without any unburnt paper nearby, leave the cel untouched.
  m[...,:3]=np.where(far[...,:1]>.02,m[...,:3],m[...,3:])
  paper[i]=m
 np.savez_compressed(LEVELS,paper=paper.astype(np.float16))

@lru_cache(1)
def levels():
 with np.load(LEVELS) as data:return data['paper']

def lift(im,n):
 # Move the paper towards the source level. Engraving below INK keeps its tone,
 # and the lift falls off quadratically through the half tones of the strokes.
 if not OPEN<=n<LAST:return im
 q=c.resize(levels()[n-OPEN].astype(np.float32),(1920,816),interpolation=c.INTER_LINEAR)
 target,current=q[...,:3],q[...,3:]
 x=im.astype(np.float32)
 s=unit((x-INK)/np.maximum(current-INK,20.))**2
 return u8(x+(target-current)*s)

@lru_cache(1)
def store():
 with np.load(STORE) as data:return data['field']

@lru_cache(4)
def lattice(n,g):
 f=c.resize(store()[n-FIRST,g].astype(np.float32),(1920,816),interpolation=c.INTER_CUBIC)
 return np.arange(1920,dtype=np.float32)+f[...,0],np.arange(816,dtype=np.float32)[:,None]+f[...,1]

def render(scene,n,exposed=True):
 if not FIRST<=n<LAST:
  im=scene.render(n)
  return lift(im,n) if exposed else im
 def custom(im,o,p,k):
  g=group(o)
  if g is None:return False
  x,y=lattice(n,g)
  rgb,cov=cel(scene,o,p)
  rgb=c.remap(rgb,x,y,c.INTER_LINEAR)
  a=c.remap(cov,x,y,c.INTER_LINEAR).astype(np.float32)[...,None]/255.
  im[:]=u8(im*(1-a)+rgb)
  return True
 im=scene.render(n,custom)
 return lift(im,n) if exposed else im

if __name__=='__main__':
 import sys
 if 'field' in sys.argv[1:] or len(sys.argv)<2:bake()
 if 'paper' in sys.argv[1:] or len(sys.argv)<2:exposure()
