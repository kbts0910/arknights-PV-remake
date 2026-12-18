"""Paint low, warm atmospheric washes and advect the cloud detail above them.
The solar disc and the paper around the gate have their own exposures.
The source is accessed only by prepare(); playback reads the cel materials."""
from .wind import *
SHADE=D/'horizon'
SHADE.mkdir(exist_ok=True)
# px per frame measured on the moving half-tones.
DRIFT=np.array([
 (3712,1.85,-27.6),(3714,1.41,-20.8),(3718,1.24,-13.1),(3723,.91,-10.11),(3730,.72,-8.45),
 (3736,.79,-7.03),(3747,.5,-5.17),(3757,.47,-4.14),(3764,.29,-3.09),(3771,.13,-2.69),
 (3777,.05,-1.37),(3782,.015,-.73),(3787,-.06,-.12),(3801,-.065,-.08),(3840,-.015,-.14),
 (3864,.016,-.12),(3881,.018,-.15),(3911,.011,-.19)])
PINS=[3712,3715,3719,3723,3728,3733,3738,3744,3750,3756,3763,3769,3775,3781,
      3788,3794,3799,3805,3811,3817,3823,3830,3837,3844,3851,3859,3866,3874,3881,3887,3892,3898,3903,3908,3911]
@lru_cache(1)
def travel():
 # Mean cloud advects separately from the fixed veil at the edges.
 v=PchipInterpolator(DRIFT[:,0],DRIFT[:,1:],axis=0)(np.arange(3712,3912))
 return np.cumsum(v,axis=0)
def offset(n):
 # Measured holds reduce the apparent camera step. The clouds continue to roll.
 h=.0 if n not in HOLDS else .86
 return (1.-h)*travel()[n-3712]+h*travel()[max(0,n-3713)]
# n, centre x/y, half-power radius, edge exponent, peak opacity
SOL=[
 (3712,1732,727,153,2.50,.0),(3748,1733,731,146,2.45,.0),
 (3772,1735,732,118,2.33,.32),(3791,1734,729,95,2.48,.68),(3801,1734,728,82,2.54,.82),
 (3811,1733,724,71,2.47,.90),(3820,1734,725,58,2.49,.92),(3829,1735,727,51,2.54,.94),
 (3840,1736,731,43,2.75,.948),(3849,1738,731,38,2.69,.946),(3862,1738,731,36,2.74,.94),
 (3870,1738,732,35,2.8,.94),(3879,1736,731,44,3.15,.945),(3888,1731,728,64,4.25,.962),
 (3897,1726,726,87,5.35,.975),(3906,1721,724,113,5.8,.99),(3911,1718,723,129,6.2,.995)]
@lru_cache(1)
def sol():
 a=np.array(SOL)
 return PchipInterpolator(a[:,0],a[:,1:],axis=0)
@lru_cache(4)
def sunfield(n):
 x,y,r,p,scale=sol()(n)
 y0,x0=390,1392
 yy,xx=np.indices((816-y0,1920-x0),'float32')
 d=np.hypot(xx+(x0-x),yy+(y0-y))
 alpha=(scale/(1.+(d/r)**p)*unit((314.-d)/99.)).astype('float32')
 tint=np.empty((*alpha.shape,3),'float32')
 tint[:]=[238.,248.,250.]
 tint[:,:,0]-=unit(d*.55/r)*6.
 tint[:,:,1]-=unit(d*.55/r)*5.
 return (slice(y0,None),slice(x0,None)),tint,alpha
def blot(n):
 m=avoid(n,10+round(ease(n,3884,3911)*23.))
 # Marks on the very top and bottom continue above and below the gate.
 for x in (842,1082):
  m[:57,x-61:x+61]=1;m[-57:,x-61:x+61]=1
 m=c.morphologyEx(m,c.MORPH_CLOSE,np.ones((12,12),'uint8'))
 # Uprights, flexible ornaments and distant birds all need replacement sky.
 for k in SHOTS:
  if n<first(k):continue
  piece=stamp(k,n)
  if piece is None:continue
  box,a=piece
  dil=12 if k in GUIDES else 5
  hole=c.dilate((a>5).astype('uint8'),np.ones((1+2*dil,1+2*dil),'uint8'))
  np.maximum(m[box],hole,out=m[box])
 # Supplement the shape with small flying highlights that cross the fold.
 band=22 if n<=3890 else 41
 x,y,w,h=410,0,1095,816
 q=frame(n)
 v=c.addWeighted(q[:,:,1],.83,q[:,:,2],.17,0)
 sm=c.resize(v,(640,272),interpolation=c.INTER_AREA)
 high=c.morphologyEx(sm,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(23,23)))
 dark=c.resize(high,(1920,816),interpolation=c.INTER_LINEAR).astype('float32')-v
 escape=(dark>21).astype('uint8')
 escape[:30]=0;escape[-24:]=0;escape[:,:47]=0;escape[:,-43:]=0
 escape=c.morphologyEx(escape,c.MORPH_OPEN,np.ones((3,3),'uint8'))
 return np.maximum(m,c.dilate(escape,np.ones((7,7),'uint8')))
def refill(img,mask):
 # Smooth Dirichlet continuation. A coarse-to-fine relaxation keeps the
 # shadow of a closed letter from being extruded into a linear streak.
 a=img.astype('float32');g=(1.-mask.astype('float32'))[:,:,None]
 levels=[]
 w,h=img.shape[1::-1]
 for k in range(6):
  levels.append((a,g))
  if k==5:break
  valid=c.pyrDown(g[:,:,0])[:,:,None]
  a=c.pyrDown(a*g)/np.maximum(valid,.0001)
  g=valid
 u=c.GaussianBlur(a*g,(0,0),1.5)/np.maximum(.0001,c.GaussianBlur(g[:,:,0],(0,0),1.5)[:,:,None])
 for level,(a,g) in enumerate(reversed(levels)):
  if u.shape!=a.shape:u=c.resize(u,a.shape[1::-1],interpolation=c.INTER_CUBIC)
  anchor=a*g
  for _ in range(6 if level<=3 else 4):
   u=c.GaussianBlur(u,(7,7),1.18)*(1.-g)+anchor
 return u
def paint(n):
 q=frame(n)
 # Work at half scale to eliminate grain and compression from the wash.
 size=(960,408)
 v=c.resize(q,size,interpolation=c.INTER_AREA).astype('float32')
 m=(c.resize(blot(n),size,interpolation=c.INTER_AREA)>0).astype('uint8')
 m=c.dilate(m,np.ones((4,4),'uint8'))
 box,t,a=sunfield(n);ys,xs=box
 zone=(slice(ys.start//2,None),slice(xs.start//2,None))
 a=c.resize(a,v[zone].shape[1::-1],interpolation=c.INTER_AREA)
 tint=c.resize(t,v[zone].shape[1::-1],interpolation=c.INTER_AREA)
 # Pull out the flare, continue the missing centre beneath the solar disc.
 bg=(v[zone]-tint*a[:,:,None])/np.maximum(.04,1.-a[:,:,None])
 bg[:,:,0]=np.clip(bg[:,:,0],39.,247.)
 bg[:,:,1]=np.clip(bg[:,:,1],79.,248.)
 bg[:,:,2]=np.clip(bg[:,:,2],206.,251.)
 use=unit(a/.12)[:,:,None]
 v[zone]=bg*use+v[zone]*(1.-use)
 m[zone][a>.71]=1
 # The very last bird comes in from the edge. Reduce excessive filling on
 # that border; preserve the paper falloff and the edge of the flare.
 if n>3830:
  yy,xx=np.indices(m.shape,'float32')
  end=ease(xx,914.,961.)*ease(yy,285.,384.)
  mirror=v[:,::-1].copy()
  mirror[:,:,0]+=3.
  v+=(mirror-v)*end[:,:,None]*.77*m[:,:,None]
  m[(end>.45)&(a.max()>.0)]=0
 field=refill(v,m)
 field=c.GaussianBlur(field,(5,5),.82)
 if n>=3887:
  # Once the lens leaves the lettering the mid-field has almost no
  # high-frequency cloud specularity. Carry the previous colour through.
  ref=read(CLIP/'wash_3881.png')
  b=c.resize(ref,(960,408),interpolation=c.INTER_CUBIC).astype('float32')
  yy,xx=np.indices(m.shape,'float32')
  fade=ease(n,3887,3905)*ease(xx,151.,343.)*ease(xx,807.,630.)
  tint=np.float32([4.,10.,1.])*ease(n,3884,3911)
  field+=(b+tint-field)*(fade*.91)[:,:,None]
 # The low spatial frequencies of the glow stay fixed to the camera.
 small=c.resize(field,(240,102),interpolation=c.INTER_AREA)
 base=c.GaussianBlur(small,(0,0),3.75)
 clear=c.resize(base,(960,408),interpolation=c.INTER_CUBIC)
 residual=field-clear
 yy,xx=np.indices(field.shape[:2],'float32')
 # Broad daylight belongs to the wash. Corners ride with the paper.
 free=unit(np.minimum(np.minimum(xx,959.-xx)/47.,np.minimum(yy,407.-yy)/27.))
 mask=ease(free,0.,1.)[:,:,None]
 paper=residual*(1.-mask)
 cloud=residual*mask
 return base,cloud,paper,field,m
def prepare():
 holds=[]
 for n in PINS:
  b,d,v,field,m=paint(n)
  save(CLIP/f'wash_{n}.png',u8(b))
  save(CLIP/f'cloud_{n}.png',np.clip(np.rint(d*38.+32768.),0,65535).astype('uint16'))
  holds.append(v)
  if n in (3712,3738,3775,3799,3823,3844,3866,3892,3911):
   save(Q/f'horizon_{n}.jpg',u8(field));save(Q/f'marks_{n}.jpg',m*255)
  print('paint',n,float(np.mean(m)),flush=True)
 v=np.stack(holds)
 # Use four edge bases to follow the soft wash through the colour change.
 for n in [3712,3769,3823,3866,3911]:
  weight=np.exp(-((np.array(PINS)-n)/12.)**2)
  pp=np.tensordot((weight/np.sum(weight)).astype('float32'),v,axes=(0,0))
  save(CLIP/f'paper_{n}.png',np.clip(np.rint(pp*38.+32768.),0,65535).astype('uint16'))
if __name__=='__main__':prepare()
