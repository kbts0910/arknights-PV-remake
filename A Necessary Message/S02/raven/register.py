"""Keep the title lettering rigid, let the engraving undulate as in the source, and match the paper.

The lettering cels are drawn as authored: one fixed shape with its slow dolly.
The engraving and the sword are stipple cels, each printed with its own random
wind, so switching cels every frame made them jitter. Each cel is first brought
back to the rest shape in review/density.jpg. It is then displaced by the
source's own undulation, measured once against the same rest shape and pooled
over a few frames so that only the slow movement remains. The unburnt paper
follows the source level cell by cell while the strokes keep their tone.
Bake with python -m S02.raven.register [field] [paper]. The renderer reads
only register.npz and exposure.npz.
"""
from functools import lru_cache
from Studio.source import ROOT,c,np,grab,unit,u8
from Studio.layers import draw,textures

FIRST,LAST=625,845
OPEN=605  # the paper level is matched from the first title frame
ENTER=15  # frames over which the undulation fades in after FIRST
STORE=ROOT/'S02/raven/register.npz'
LEVELS=ROOT/'S02/raven/exposure.npz'
REST=ROOT/'S02/raven/review/density.jpg'
CELLS=(160,68)
INK=100.  # engraving tone that the paper lift leaves in place
ENGRAVING=('R06','R07')
BACKDROP=('R01','R02','R03')
GRID=(240,102)  # one sample every 8 pixels of the 1920 x 816 canvas
LIMIT=14.
HALF=(960,408)
POOL=2.  # frames, gaussian time constant of the source undulation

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

def engraved(o):return o['name'][:3] in ENGRAVING

def cover(scene,n,test):
 # Coverage of every visible cel that passes test, at half size.
 cov=np.zeros((816,1920,3),np.uint8)
 for o,p in scene.byframe.get(n,()):
  if p is not None and p[3]>=1e-4 and test(o):draw(cov,white(o['file']),p,scene.origin)
 return c.resize(cov[:,:,0],HALF,interpolation=c.INTER_AREA).astype(np.float32)/255.

KERNEL=c.getStructuringElement(c.MORPH_ELLIPSE,(9,9))
def ink(bgr):
 # Stipple density of the source at half size: ink below the local paper level.
 g=c.resize(c.cvtColor(bgr,c.COLOR_BGR2GRAY),HALF,interpolation=c.INTER_AREA)
 paper=c.GaussianBlur(c.morphologyEx(g,c.MORPH_CLOSE,KERNEL),(0,0),2).astype(np.float32)
 return c.GaussianBlur(unit((paper-g.astype(np.float32))/60.),(0,0),2)

def level(q,w):
 # Scale a density map so that its strong strokes read near 1.
 k=np.percentile(q[w>.3],95) if (w>.3).sum()>500 else q.max()
 return np.clip(q/max(float(k),1e-3),0.,1.2)

def spread(ref,own,w,rows):
 # Flow from ref to own: position y of ref shows the content of own at y + flow(y).
 # Returned as a weighted sum and its support on the grid, so frames can be pooled.
 flow=c.calcOpticalFlowFarneback(u8(level(ref,w)*200),u8(level(own,w)*200),None,.5,4,15,5,7,1.5,c.OPTFLOW_FARNEBACK_GAUSSIAN)
 w=w.astype(np.float32).copy()
 w[:rows[0]]=0;w[rows[1]:]=0
 num=np.dstack([c.GaussianBlur(flow[...,i]*w,(0,0),9) for i in (0,1)])*2
 den=c.GaussianBlur(w,(0,0),9)
 return c.resize(num,GRID,interpolation=c.INTER_AREA),c.resize(den,GRID,interpolation=c.INTER_AREA)

def settle(num,den):
 field=num/(den[...,None]+1e-6)*unit(den/.04)[...,None]
 mag=np.hypot(field[...,0],field[...,1])
 return field*np.minimum(1.,LIMIT/np.maximum(mag,1e-6))[...,None]

@lru_cache(1)
def rest():
 p=c.imread(str(REST),0)
 return c.resize(p,HALF,interpolation=c.INTER_AREA).astype(np.float32)/255.

def bake():
 from scipy.ndimage import gaussian_filter1d
 from Studio.edit import project,aperture
 from S02.verse.player import heat,heat_layer
 scene=project('S02/raven')
 shape=rest()
 base=c.GaussianBlur(shape,(0,0),2)
 count=LAST-FIRST
 cels=np.zeros((count,GRID[1],GRID[0],2),np.float32)
 num=np.zeros_like(cels);den=np.zeros((count,GRID[1],GRID[0]),np.float32)
 for n,ref in grab(range(FIRST,LAST),False):
  i=n-FIRST
  a,b=aperture(n)
  rows=(max(0,(a-132)//2+6),min(408,(b-132)//2-6))
  # 1. The cel back to the rest shape: rest position y shows the cel at y + u(y).
  own=c.GaussianBlur(cover(scene,n,engraved),(0,0),2)
  here=c.dilate(base,KERNEL)
  u,s=spread(base,own,here,(0,408))
  cels[i]=settle(u,s)
  # 2. The source against the rest shape, on clear paper only: no type, birds or burn.
  hide=cover(scene,n,lambda o:not engraved(o) and o['name'][:3] not in BACKDROP)
  if n>=746:
   burn,edge=heat_layer(n,*heat())
   fire=np.maximum(burn,edge[:,:,3].astype(np.float32)/255.)
   hide=np.maximum(hide,unit(4*c.resize(fire,HALF,interpolation=c.INTER_AREA)))
  keep=1.-unit(2*c.dilate(hide,KERNEL,iterations=3))
  w,s=spread(ink(ref[132:948]),base,here*keep,rows)
  num[i]=w;den[i]=s
  print(n,f'{float(np.abs(cels[i]).mean()):.2f}',f'{float(keep.mean()):.2f}',flush=True)
 # Pool the source over neighbouring frames, so only its slow undulation remains.
 wave=settle(gaussian_filter1d(num,POOL,axis=0,mode='nearest'),gaussian_filter1d(den,POOL,axis=0,mode='nearest'))
 gx,gy=np.meshgrid(np.arange(GRID[0],dtype=np.float32),np.arange(GRID[1],dtype=np.float32))
 fields=np.zeros((count,GRID[1],GRID[0],2),np.float16)
 for i in range(count):
  # Rendered position y shows rest content at y + w(y), found in the cel at that point + u.
  wx,wy=wave[i,...,0],wave[i,...,1]
  ux=c.remap(cels[i,...,0],gx+wx/8.,gy+wy/8.,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  uy=c.remap(cels[i,...,1],gx+wx/8.,gy+wy/8.,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  # Fade in from the authored cels at FIRST.
  fields[i]=np.dstack([wx+ux,wy+uy])*float(unit((i+1)/ENTER))
 np.savez_compressed(STORE,field=fields,wave=wave.astype(np.float16),cels=cels.astype(np.float16))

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
  hide=cover(scene,n,lambda o:o['name'][:3] in ('R21','R07'))
  if n>=746:
   burn,edge=heat_layer(n,*heat())
   hide=np.maximum(hide,unit(4*shrink(np.maximum(burn,edge[:,:,3].astype(np.float32)/255.))))
  w*=1-c.dilate(hide,CLOSE,iterations=3)
  sums.append(np.dstack([cell(w)]+[cell(w*src[:,:,i]) for i in range(3)]+[cell(w*mine[:,:,i]) for i in range(3)]))
  print(n,f'{w.mean():.3f}',flush=True)
 level_paper(np.array(sums,np.float32))

def level_paper(sums):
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

@lru_cache(2)
def lattice(n):
 f=c.resize(store()[n-FIRST].astype(np.float32),(1920,816),interpolation=c.INTER_CUBIC)
 return np.arange(1920,dtype=np.float32)+f[...,0],np.arange(816,dtype=np.float32)[:,None]+f[...,1]

def render(scene,n,exposed=True):
 if not FIRST<=n<LAST:
  im=scene.render(n)
  return lift(im,n) if exposed else im
 def custom(im,o,p,k):
  # Only the engraving and the sword move. The lettering is drawn as authored.
  if not engraved(o):return False
  x,y=lattice(n)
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
