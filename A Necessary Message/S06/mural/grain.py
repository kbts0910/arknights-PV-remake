"""Ink spread and halftone grain, in pixels on a physical 1920-wide plate."""
from art import *
def screen(size,seed,step=4.7):
 h,w=size
 x=np.arange(w,dtype=U)[None,:];y=np.arange(h,dtype=U)[:,None]
 rng=np.random.default_rng(seed)
 # A rotated diamond dot with slight fibre irregularity.
 phase=2.*np.pi/step
 a=x*phase+y*.054
 b=y*phase-x*.054
 field=(np.cos(a)*np.cos(b)+1.)*.5
 return clip(.51+1.14*(field-.50)+dotfield(rng,(w,h),1.7)*.10)
def dots(a,seed,step=4.7,strength=.85,spread=1.8,density=1.05):
 ink=blur(a,spread)
 q=screen(a.shape,seed,step)
 curve=np.power(ink,.831)*density
 print0=fade(curve-q,-.085,.074)
 print0*=fade(ink,.006,.069)
 print0=np.maximum(print0,fade(a,.84,.99)*.89)
 return clip(a+(print0-a)*strength)
def ringgrain(a):
 x,y=np.meshgrid(np.arange(1920,dtype=U),np.arange(132,888,dtype=U))
 g=load('ring.png').astype(U)/255.
 band=.78*g[:,:,1]+.22*g[:,:,2]
 band=band[:a.shape[0]]
 b=np.zeros_like(a);b[:,520:960]=band
 b[:,961:1401]=band[:,::-1]
 x0=np.abs(x-960.)
 # Main sides and perimeter are different operations from the wet ornaments.
 r=(((x-960.)/327.)**2+((y-538.)/355.)**2)**.5
 ridge=fade(r,.79,.916)*fade(r,1.23,1.096)
 lattice=screen(a.shape,3138,5.137)
 rng=np.random.default_rng(841)
 chips=clip(.78+dotfield(rng,(1920,756),11)*.13+dotfield(rng,(1920,756),86)*.16)
 under=fade(abs(r-1.),.135,.016)*chips
 # Keep the observed scraped-away passages instead of completing an unbroken oval.
 mid=fade(x0,96.,234.)*fade(y,340.,410.)*fade(y,762.,642.)
 lower=fade(y,683.,828.)
 press=np.maximum(a,b*ridge)
 emphasis=fade(y,385.,199.)+.85*lower
 wear=under*(.21+.61*emphasis)*(1.-mid*.76)
 specks=fade(wear-lattice,-.13,.09)*fade(under,.037,.22)
 press=np.maximum(press,specks*.812)
 # At the upper centre the navy impression joins both halves.
 crest=fade(y,335.,161.)*fade(x0,388.,244.)
 press=np.maximum(press,b*crest)
 return clip((press-.012)*1.055)
def lower_ring():
 x,y=np.meshgrid(np.arange(520,1400,dtype=U),np.arange(697,948,dtype=U))
 data=load('ring.png');m=(.81*data[:,:,1].astype(U)+.19*data[:,:,2].astype(U))/255.
 g=m[697-132:]
 a=np.hstack([g,g[:,::-1]])
 r=(((x-960.)/327.)**2+((y-538.)/355.)**2)**.5
 lattice=screen(a.shape,3281,5.123)
 rng=np.random.default_rng(998)
 pressure=fade(abs(r-1.),.141,.024)*clip(.74+.22*dotfield(rng,(880,251),32)+.15*dotfield(rng,(880,251),9))
 b=fade(pressure-lattice,-.108,.081)*fade(pressure,.026,.15)
 a*=fade(abs(r-1.),.286,.114)
 return np.maximum(a,b*.89)*fade(y,703.,838.)
def silver(a):
 v=load('Crown_coverage.png')
 raw=v[:,:,2].astype(U)/255.
 mirror=np.zeros_like(raw);mirror[:,1:]=raw[:,:0:-1]
 qa=np.maximum(np.minimum(raw,mirror)*.8,.34*raw)
 area=cv.dilate(blur(a,.93),None,iterations=6)
 x,y=np.meshgrid(np.arange(a.shape[1]),np.arange(a.shape[0]))
 guard=fade(area,.016,.189)*fade(abs(x-960.),780.,681.)
 wet=np.maximum(a,qa*guard)
 rough=dots(wet,494,6.4,.74,1.45,1.22)
 return np.maximum(a*.75,rough)
def titlepress(a,seed):
 grit=dots(a,seed,4.38,.64,1.14,1.11)
 return np.maximum(grit,a*.77)
def echo(a,steps,seed):
 # Expose a moving metal punch at discrete shutter times.
 tmp=np.zeros_like(a)
 rng=np.random.default_rng(seed)
 for i,s in enumerate(steps):
  weight=.76/(i+1.)**.39
  m=warp(a,move(float(rng.uniform(-.41,.41)),float(s)),a.shape[1::-1])
  np.maximum(tmp,m*weight,out=tmp)
 if seed%3==0:
  tmp=cv.dilate(tmp,np.ones((2,1),np.uint8))
 grain=dotfield(rng,tmp.shape[1::-1],1.1)
 return clip(tmp*(.56+grain*.36))*fade(a,.93,.49)
