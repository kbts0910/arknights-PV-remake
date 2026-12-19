"""Calibrate the positive/negative banks of the burn. The fire is driven
by ignition.npy. In this narrow moving band only, graph three parameters
in paper coordinates: soot loading, ember energy and a warm pigment index.
No RGB pictures here. Set an empty matte to extinguish a hot spot."""
from ..fire import *
P=D/'ember'
DATA=P/'traces'
def timing(n):return n-1 if n in (757,782,806,831) else n
def measure():
 DATA.mkdir(exist_ok=True)
 at=np.load(D/'ignition.npy')
 for n,q in grab(range(746,845),False):
  if timing(n)!=n:continue
  hole=(at<=n).astype('uint8')
  # Half-resolution signed distance field, on the paper side positive.
  hole=c.resize(hole,(960,408),interpolation=c.INTER_NEAREST)
  d=2.*np.clip(c.distanceTransform(1-hole,c.DIST_L2,3)-c.distanceTransform(hole,c.DIST_L2,3),-1200.,1200.)
  b,g,r=c.split(c.resize(q[132:948],(960,408),interpolation=c.INTER_AREA).astype('float32'))
  heat=unit((r-b-5.)/22.)
  select=unit((86.-d)/43.)*unit((27.+d)/14.)
  # Keep the ribbon on the reverse untouched. A flame has a bright
  # yellow core with green above the level of the red dye.
  flame=unit((r-b-45.)/116.)*unit((g-23.)/36.)*unit((14.-abs(d))/7.)
  # Red dye seen through the opening is the strand, not char or a flame.
  # Orange dye stays below the green of the yellow flame core.
  strand=unit((r-g-48.)/26.)*unit((128.-g)/34.)*unit((r-60.)/40.)
  flame*=1.-strand
  ember=unit(np.maximum(flame,unit((r-b-96.)/62.)*unit((g-26.)/40.)*(1.-strand)))
  shade=unit((211.+17*unit(-d/5.)-g)/193.)
  fade=.74+.26*heat
  soot=unit(shade*fade+flame*.63)
  soot=c.GaussianBlur(soot,(3,3),.55)
  weight=select*(.37+.6*unit((18.-abs(d))*.075))*unit((n-747)/8.)
  # Reduce the halo only where the paper is still intact and pale.
  weight=np.maximum(weight,select*heat*.88)*(1.-strand)
  # Byte channels are density, flame and confidence; cut off outside halo.
  fields=u8(np.dstack((soot,ember,weight))*255.)
  fields[fields[:,:,2]<2]=0
  save(DATA/f'{n}.png',fields)
  if n%10==0:print(n,flush=True)
def trace(n,at,detail=None):
 a,old=heat_layer(n,at,detail)
 if n<749:return a,old
 dat=c.imread(str(DATA/f'{timing(n)}.png'),1)
 assert dat is not None
 soot,fire,weight=c.split(c.resize(dat,(W,H),interpolation=c.INTER_LINEAR).astype('float32')/255.)
 alpha=old[:,:,3].astype('float32')/255.
 op=unit(alpha+(soot-alpha)*weight)
 rng=np.random.default_rng(timing(n)*4)
 grit=rng.standard_normal((H,W),dtype='float32')
 coal=np.float32([2.,12.,35.])
 ash=np.float32([9.,32.,55.])
 light=np.float32([30.,178.,255.])
 grade=unit((1.-soot)*1.25)
 rgb=coal+(ash-coal)*grade[:,:,None]
 rgb+=(light-rgb)*unit(fire*1.12)[:,:,None]+grit[:,:,None]*2.
 mix=unit(weight*1.12)[:,:,None]
 pig=old[:,:,:3].astype('float32')
 return a,u8(np.dstack((pig+(rgb-pig)*mix,op*255.)))
def proof():
 from Studio.edit import project,grab
 from .. import player as p
 qout=D/'ember'
 old=p.heat_layer
 for n,r in grab([759,775,796,810,816,822,829,837,842],False):
  raw=project('S02/raven').render(n)
  p.heat_layer=heat_layer
  a=p.ignite(raw,n)
  p.heat_layer=trace
  b=p.ignite(raw,n)
  target=r[132:948]
  metrics=[]
  for item in [a,b]:
   g=c.absdiff(item,target)
   metrics.extend([round(float(g.mean()),3),round(float(c.absdiff(c.resize(item,(256,109),interpolation=c.INTER_AREA),c.resize(target,(256,109),interpolation=c.INTER_AREA)).mean()),3)])
  print(n,metrics,flush=True)
  if n in (810,816,822,829):
   def pad(img):return fit(c.copyMakeBorder(img,132,132,0,0,c.BORDER_CONSTANT),.5)
   save(qout/f'plate_{n}.jpg',np.vstack([pad(item) for item in [target,a,b]]))
if __name__=='__main__':
 if 'measure' in sys.argv:measure()
 proof()
