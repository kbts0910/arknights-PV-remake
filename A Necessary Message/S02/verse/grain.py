"""Paper flecks and ink fog separate from the silk, reconstructed as procedural particle volumes."""
from .paint import *
from .fire import noisy
def rate():
 # Infer the spatial distribution of the spatter, not the location of its individual flecks.
 series=[];ts=[]
 for n in range(808,1114):
  if tick[n]==tick[n-1]:continue
  frame=scan()[n-740]
  gray=c.cvtColor(frame,c.COLOR_BGR2GRAY)
  median=c.medianBlur(gray,3).astype(np.float32)
  minus=median-gray
  bright=unit((-minus-56)/87)
  dark=unit((minus-55)/87)
  # Diffuse the contrast of the paper through the granulation.
  detail=c.absdiff(gray,c.GaussianBlur(gray,(5,5),1.5))
  h=c.resize(np.dstack((dark,bright,unit(detail.astype(np.float32)/35))), (80,34),interpolation=c.INTER_AREA)
  for j in [0,1,2]:
   d=h[:,:,j]
   m=c.medianBlur(d.copy(),3)
   d[:]=np.minimum(d,m+.011*(5 if j==2 else 1))
  h=c.GaussianBlur(h,(0,0),.80)
  # Prevent character outlines from becoming spurious new smoke.
  h[:,:,:2]*=unit(h[:,:,:2]/.016)
  h[:,:,2]=np.clip(h[:,:,2]-.03,0,.30)
  series.append(h);ts.append(n)
  if n%32==0:print(n,h.max(axis=(0,1)),flush=True)
 d=np.stack(series)
 g=np.stack([np.mean(d[max(0,i-1):i+2],axis=0) for i in range(len(series))])
 density=(.6*d+.4*g)
 np.savez_compressed(D/'drift.npz',mass=density.astype(np.float16),t=ts)
 save(R/'drift.jpg',np.vstack([fit(np.hstack([u8(d[i+j]*1130) for j in range(4)]),2.5) for i in range(0,len(d)-4,20)]))
def paper():
 # Crumple shading rolls over the dark background under the red strands.
 box=(320,1404,1920,2318)
 x,y=coords(box)
 ink=block('fold',box,range(1011,1018))
 # High pass creases against the sky card, suppressed around the figure.
 edge=np.interp(x,[320,370,422,510,680,850,978,1071,1160,1424,1920],[2220,2100,2001,1884,1723,1610,1522,1466,1360,1310,1390]).astype(np.float32)
 floor=np.interp(x,[300,680,1200,1600,1920],[2345,2340,2162,2022,1921]).astype(np.float32)
 high=ink-c.GaussianBlur(ink,(0,0),28)
 mask=ease(y,edge+10,edge+90)*ease(y,floor-7,floor-87)
 # Enhance inky valleys in the paper relief.
 a=unit(abs(high)*.016)*mask
 col=u8(np.where(high>0,219.,5.))
 save(D/'V09_fibre_rough.png',np.dstack((col,col,col,u8(a*255))))
 # Fine pattern in the shadow of previous figures.
 box=(848,576,1918,1503)
 x,y=coords(box)
 ink=block('crease',box,range(845,855,2))
 hi=ink-c.GaussianBlur(ink,(0,0),17)
 mask=ease(x,848,960)*ease(y,601,701)*ease(y,1498,1332)*ease(x,1915,1834)
 a=unit(abs(hi)*.0103)*mask
 col=u8(np.where(hi>0,246.,12.))
 save(D/'V10_fibre_linen.png',np.dstack((col,col,col,u8(a*255))))
def snow():
 s=Stack(D,800,1113)
 def under(name,x,y,z,ef):
  s.track(name,D/(name+'.png'),z,[[n,x,y-screen(n),1,envelope(ef,n),0] for n in range(ef[0][0],ef[-1][0]+1)])
 under('V09_fibre_rough',320,1404,5.15,[(997,0),(1007,.04),(1014,.15),(1021,.14),(1030,.13),(1037,.10),(1053,.09),(1074,.13),(1113,.06)])
 under('V10_fibre_linen',848,576,3.2,[(830,0),(848,.62),(864,.37),(898,.18),(942,.05),(995,0)])
 # Re-use soft snow flecks on a few winding paths at different scales.
 rng=np.random.default_rng(605)
 samples=[]
 for k in range(10):
  h,w=rng.uniform(2,20),rng.uniform(2,7)
  y,x=np.indices((96,96),dtype=np.float32)
  y-=48;x-=48
  r=(x-.29*y)**2/w**2+y*y/h**2
  r=np.exp(-r*.56)
  t=np.full(r.shape,235,np.uint8)
  samples.append(save(D/('spark_%02d.png'%k),np.dstack((t,t,t,u8(246*r)))))
 for j in range(104):
  start=int(rng.integers(829,1101));sx=rng.uniform(-200,2000);sy=rng.uniform(60,960)
  end=min(start+int(rng.integers(14,55)),1113)
  xs=rng.uniform(-8,7);ys=rng.uniform(-12,-3)
  mag=rng.uniform(.52,1.12);p=rng.uniform(.06,.29)
  knots=[]
  for n in range(start,end+1):
   t=step(n)-step(start)
   x=sx+t*xs+16*np.sin(j+t*.22)
   y=sy+t*ys
   knots.append([n,x,y,mag,p*max(0,min(1,t/7,(end-n)/11)),0])
  s.track('V12_dust_%03d'%j,samples[j%10],9,knots)
 s.dump('effects.json')
@functools.lru_cache(None)
def dynamics():
 data=dict(np.load(D/'drift.npz'))
 return data['mass'].astype(np.float32),data['t']
@functools.lru_cache(12)
def grains(k):
 rng=np.random.default_rng(44000+k)
 a=rng.random((816,1920),dtype='float32')
 b=rng.standard_normal((816,1920),dtype='float32')
 return a,b
def dust(im,n):
 if n<808 or n>1113:return im
 m,t=dynamics()
 i=min(len(t)-1,max(0,int(np.searchsorted(t,n,side='right')-1)))
 # Three out-of-phase random fields. Dust has its own motion, separate from the lattice.
 d=c.resize(m[i],(1920,816),interpolation=c.INTER_CUBIC)
 neg,pos,texture=c.split(d)
 a,b=grains(i%11)
 b=np.roll(b,(-3*i,7*i),axis=(0,1))
 a=np.roll(a,(-5*i,-11*i),axis=(0,1))
 m=unit((1.74*neg-a)*41.)
 w=unit((1.89*pos+a-1.)*41.)
 p=.83*m+.86*w
 grain=1.45+texture*34.
 offset=(grain*b+w*(198.+13*b)+m*(13.+7*b))
 # Screen-space tint. Upper right pigments remain independent from the red atlas.
 a=(1.-p)
 for k in range(3):
  im[:,:,k]=u8(im[:,:,k]*a+offset)
 return im
if __name__=='__main__':
 if not 'curves' in sys.argv:rate();paper()
 snow()
