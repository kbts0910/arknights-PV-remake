"""Paper flecks and ink fog separate from the silk, reconstructed as procedural particle volumes."""
from .paint import *
from .fire import noisy
def rate():
 # Infer the spatial distribution of the spatter, not the location of its individual flecks.
 # Count the flecks cell by cell against the ground each kind shows on: dark
 # ones over paper and dye, light ones over the black ground and dye. Over the
 # dye they are faint, so a fleck is any isolated pixel 30 levels off its
 # neighbourhood, not only the ones that stand out from white paper.
 series=[];ts=[]
 cells=(80,34)
 def isolated(m):
  _,label,stats,_=c.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
  keep=(stats[:,4]<=6)&(stats[:,2]<=3)&(stats[:,3]<=3);keep[0]=False
  return keep[label].astype(np.float32)
 for n in range(808,1114):
  if tick[n]==tick[n-1]:continue
  frame=scan()[n-740]
  gray=c.cvtColor(frame,c.COLOR_BGR2GRAY)
  median=c.medianBlur(gray,5).astype(np.float32)
  minus=median-gray
  seen=np.dstack((median>75,median<185)).astype(np.float32)
  found=np.dstack((isolated(minus>30),isolated(minus<-30)))*seen
  count=c.resize(found,cells,interpolation=c.INTER_AREA)
  area=c.resize(seen,cells,interpolation=c.INTER_AREA)
  # Where a kind cannot be seen, borrow the share of the cells around it.
  near=c.GaussianBlur(count,(0,0),2.)/np.maximum(c.GaussianBlur(area,(0,0),2.),.05)
  share=np.clip(np.where(area>.2,count/np.maximum(area,.2),near),0.,.2)
  # Diffuse the contrast of the paper through the granulation.
  detail=c.absdiff(gray,c.GaussianBlur(gray,(5,5),1.5))
  h=np.dstack((share,c.resize(unit(detail.astype(np.float32)/35),cells,interpolation=c.INTER_AREA)))
  # Prevent character outlines from becoming spurious new smoke.
  for j in [0,1,2]:
   d=h[:,:,j]
   m=c.medianBlur(d.copy(),3)
   d[:]=np.minimum(d,m+(.055 if j==2 else .02))
  h=c.GaussianBlur(h,(0,0),.80)
  h[:,:,2]=np.clip(h[:,:,2]-.03,0,.30)
  series.append(h);ts.append(n)
  if n%32==0:print(n,h.max(axis=(0,1)),h.mean(axis=(0,1)),flush=True)
 d=np.stack(series)
 g=np.stack([np.mean(d[max(0,i-1):i+2],axis=0) for i in range(len(series))])
 density=(.6*d+.4*g)
 np.savez_compressed(D/'drift.npz',mass=density.astype(np.float16),t=ts)
 save(R/'drift.jpg',np.vstack([fit(np.hstack([u8(d[i+j]*(2400,2400,1130)) for j in range(4)]),2.5) for i in range(0,len(d)-4,20)]))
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
 d=c.resize(m[i],(1920,816),interpolation=c.INTER_CUBIC)
 neg,pos,texture=c.split(d)
 # The flecks keep their place on the screen while the strands slide under
 # them (in the source most flecks are still there in the next frame). Only
 # the density moves. Each fleck is one pixel, about three quarters black or
 # half white: grey on the paper and on the black ground, a darker or paler
 # speck of the same red on the dye. The fine grain stays in motion.
 a=grains(0)[0]
 b=np.roll(grains(i%11)[1],(-3*i,7*i),axis=(0,1))
 m=unit((neg-a)*320.)
 w=unit((pos+a-1.)*320.)
 p=.72*m+.55*w
 grain=.7+texture*15.
 offset=(grain*b+w*(140.+5*b)+m*(8.+4*b))
 # Screen-space tint. Upper right pigments remain independent from the red atlas.
 a=(1.-p)
 for k in range(3):
  im[:,:,k]=u8(im[:,:,k]*a+offset)
 return im
if __name__=='__main__':
 if not 'curves' in sys.argv:rate();paper()
 snow()
