"""Depth-independent radiometry for the moving lens image.
A density curve tracks the disappearance of the field. The remaining glare
is solved only over 12x12 light cells, rejecting dark ink and moving edges.
No silhouette, grave contour or loose tip travels inside a light card."""
from relief import *
from shutter import gate as aperture
HAZE=D/'haze'
HAZE.mkdir(exist_ok=True)
LUMA=[5377,5380,5407,5434,5452,5468,5487,5496,5509,5516,5531,5542,5553,5564,5573,5575,5581,5586,5593,5597,5600,5604,5607,5610,5612,5615,5617,5618,5619]
LIGHT=[.952,.957,.956,.959,.954,.924,.897,.872,.836,1./1.23,.773,.737,.712,.69,.683,.66,.543,.47,.338,.249,.191,.143,.104,.076,.053,.029,.018,.012,.0]
POWER=PchipInterpolator(LUMA,LIGHT)
def opacity(n):return float(POWER(min(max(n,SCENERY),5619)))
def densities(st):
 black=np.zeros((816,1920,3),'uint8')
 st.track('Dusk',black,15.,[[n,0.,132.,1.,1.-opacity(n),0.] for n in range(SCENERY,5620)])
def scenery():
 return Scene([LAND/'layers.json',SURFACE/'layers.json'],0,1080)
def ground(sc,n):
 canvas=sc.render(n)
 # Match the deterministic mix of the final compositor before estimating
 # how much warm or cool energy has crossed the lens.
 b=canvas[132:948]
 c.addWeighted(b,opacity(n),b,0.,0.,b)
 return b
def radiometry(source,img,n):
 top,bottom,_,_=aperture(n)
 # Subpixel fine detail is deliberately too small to be measured here.
 # Reject the moving stroke and the opening apertures at both edges.
 ref=source[::2,::2].astype('float32')
 subject=img[::2,::2].astype('float32')
 delta=ref-subject
 w=np.ones(ref.shape[:2],dtype='float32')
 w[651//2:766//2,917//2:1158//2]=.12
 w[676//2:736//2,990//2:1158//2]=.025
 w[439//2:645//2,923//2:1054//2]=.26
 w[:(top-132)//2+2]=0;w[(bottom-132)//2-1:]=0
 # Bright flare is colour-smooth even where the ray crosses a dark branch.
 # Estimate it from adjacent samples unless the whole cell shifts exposure.
 def tiny(a):return c.resize(a,(160,68),interpolation=c.INTER_AREA)
 def read(matrix,mass,s):
  signal=tiny(matrix*mass[:,:,None])
  weight=tiny(mass)
  v=c.GaussianBlur(signal,(5,5),s)
  p=c.GaussianBlur(weight,(5,5),s)
  return v/np.maximum(.0001,p[:,:,None])
 model=read(delta,w,.76)
 large=c.resize(model,(960,408),interpolation=c.INTER_CUBIC)
 loss=np.abs(large-delta).max(2)
 w*=1.-.965*fade(loss,6.,23.)
 w*=1.-.85*fade(-delta[:,:,2],21.,54.)
 # Allow thin fall-off near occultation of the sun. No atmospheric card
 # contains an arbitrary per-frame cutout from the source.
 model=read(delta,w,.515)
 zero=read(subject,w,.73)
 # Extrapolate into the partially covered outer cells so no fringe appears.
 lo=np.clip((top-132+6)//12,0,67);hi=np.clip((bottom-132-6)//12,0,67)
 for p in [model,zero]:
  p[:lo]=p[lo];p[hi+1:]=p[hi]
 return model,zero
def measure():
 sc=scenery()
 dates=[5377,5379,5383,5387,5391,5396,5401,5405,5411,5417,5422,5428,5434,5441,5448,5453,5458,5462,5469,5476,5485,5495,5508,5517,5529,5541,5558,5574,5588,5596,5606,5615]
 tiles=[]
 t=time.monotonic()
 for i,n in enumerate(dates):
  p=shot(n)
  a=ground(sc,n)
  d,b=radiometry(p,a,n)
  h=3.2 if n>=5520 else 1.55
  centre=u8(c.resize(d,(540,230),interpolation=c.INTER_CUBIC)*h+82.)
  c.putText(centre,str(n),(10,21),0,.65,(20,19,20),1,c.LINE_AA)
  tiles.append(centre)
  print(n,'power',round(opacity(n),3),np.percentile(d,[0,50,90,100]).round(1),'time',round(time.monotonic()-t,1),flush=True)
  if len(tiles)==8:
   save(R/('Fires_'+str(i//8)+'.jpg'),np.vstack([np.hstack(tiles[j:j+2]) for j in range(0,8,2)]))
   tiles=[]
# Rectangles in global exposure coordinates. These cropped background
# samples are work papers used to measure narrow moving marks, not artwork.
AIR=(1032,448,1872,721)
STRIP=(947,752,1198,915)
def archive():
 sc=scenery()
 count=5619-SCENERY;storage={}
 for part,(l,t,r,b) in [('air',AIR),('strip',STRIP)]:
  storage[part]=np.lib.format.open_memmap(R/(part+'.tmp'),mode='w+',dtype='uint8',shape=(count,b-t,r-l,3))
 points=[];reference=[]
 t0=time.monotonic()
 for i,n in enumerate(range(SCENERY,5619)):
  img=ground(sc,n)
  d,w=radiometry(shot(n),img,n)
  points.append(d);reference.append(w)
  for part,(l,t,r,b) in [('air',AIR),('strip',STRIP)]:
   storage[part][i]=img[t-132:b-132,l:r]
  if i%12==0 or i==count-1:print(n,'power',round(opacity(n),3),np.percentile(d,[0,50,90,100]).round(1),'time',round(time.monotonic()-t0,1),flush=True)
  if i%39==38:
   for part,a in storage.items():a.flush()
   np.savez(R/'cells.tmp.npz',delta=np.array(points),density=np.array(reference),dates=np.arange(SCENERY,n+1))
 np.savez_compressed(D/'radiance.npz',delta=np.array(points).astype('float16'),density=np.array(reference).astype('float16'),dates=np.arange(SCENERY,5619))
 for part,a in storage.items():a.flush()
 del a,storage
 for part in ['air','strip']:(R/(part+'.tmp')).replace(R/(part+'.npy'))
 print('Metered all active exposures',flush=True)
if __name__=='__main__':
 if 'measure' in sys.argv:measure()
 else:archive()
