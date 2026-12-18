"""Broken chalk and chalk dust.
Pull only short, high-pass rubbing samples from empty margin areas. The stamp bank
contains no sky gradients, birds or ornament. Build a separate animated wash.
"""
from paint import *
TIMES=[622,624,627,631,634,638,641,647,649,652,656,659,663,666,668,672,674,677,681,685,688,690,693,697,699,702,706,710,713,715,718,722,724,727,731,735,738,740,743,747,749,752,755,760,764,769,775,781,790,801,815,829]
def library():
 chips=[]
 for n,im in wide([622,624,627,631,634,647,649,652,656,659,663,666,668,674,681,685,690,693,702,715]):
  y=im[:,:,1].astype(U)
  for x in [6,1839]:
   for t in range(147,572,41):
    p=y[t:t+64,x:x+64].copy()
    h=p-blur(p,10)
    if np.percentile(p,.35)<102 or p.std()>17 or h.std()<4.95:continue
    if (h<-24).mean()>.035:continue
    # Reject compact dense connected strokes.
    k=cv.connectedComponentsWithStats((p<np.median(p)-33).astype('uint8'))[2][1:]
    if len(k) and k[:,4].max()>62:continue
    chips.append(np.clip(h,-68,39))
 if len(chips)<8:raise RuntimeError('insufficient clean paper marks')
 return chips
def sheet(chips,k):
 rng=np.random.default_rng(6713+17*k)
 z=np.zeros((H+128,W+128),U)
 a=np.arange(64)
 fade=maskfade(a,0,8)*maskfade(a,64,56)
 mask=(fade[None,:]*fade[:,None]).astype(U)
 # Vary orientation and stamp cadence. The ground has its own, wider strokes.
 for i in range(1320):
  x=int(rng.uniform(-56,W));y=int(rng.uniform(-56,H))
  m=.15+.85*maskfade(abs(x-930),372,895)
  if rng.random()>m:continue
  piece=chips[rng.integers(len(chips))]
  if rng.integers(2):piece=piece[:,::-1]
  if rng.integers(2):piece=piece[::-1]
  if rng.random()<.27:piece=piece.T
  g=float(rng.uniform(.60,1.12))
  z[64+y:128+y,64+x:128+x]+=piece*mask*g
 z=z[64:-64,64:-64].copy()
 # Faint scraped stems and broken brush hairs build up outside the filigree.
 scratch=np.zeros_like(z)
 for i in range(2200):
  x,y=rng.integers(0,W),rng.integers(0,H)
  weight=.21+.82*min(1.,abs(x-960)/800)**2
  if rng.random()>weight:continue
  theta=rng.uniform(-np.pi,np.pi)
  if i%3==0:theta+=rng.normal(-.3,.6)
  dx,dy=np.cos(theta),np.sin(theta)
  point=np.float32((x,y))
  length=max(3,rng.normal(11,8));width=max(1,rng.normal(2,1.5))
  turn=rng.uniform(-.9,.9)
  axis=np.float32((dx,dy));cross=np.float32((-dy,dx))
  shade=float(rng.uniform(-38.,12.))
  for q in range(rng.integers(1,6)):
   start=point+cross*rng.normal(0,width)+axis*rng.normal(0,3)
   pts=np.array([start,start+axis*length*.52+cross*length*turn*.14,start+axis*length])
   cv.polylines(scratch,[np.int32(pts)],False,shade+float(rng.normal(0,8)),1)
 z+=scratch*clip(.48+.4*field(rng,1)+.23*field(rng,4))
 # Preserve single dark powder grains. Downsampled colour would lose this texture.
 grime=rng.random(z.shape,dtype=U)
 z-=np.where(grime<.004,(.35+.65*field(rng,7))*80,0)
 z=np.clip(z,-74,51)
 # Quantise sparse opacity. Both light and dark grain can be edited as one paper pass.
 lum=np.where(z<0,31,255)
 alpha=np.where(z<0,-z/163,z/53)
 alpha=np.round(clip(alpha)*57)/57.
 return write('frost_%02d'%k,rgba(lum,alpha),False)
def variation(plan):
 chips=library();tiles=[]
 for k in range(9):tiles.append(sheet(chips,k))
 for i,n in enumerate(TIMES):
  j=(i*4+[0,1,3,0,5][i%5])%len(tiles)
  if i>0 and prev==j:j=(j+2)%len(tiles)
  prev=j
  end=TIMES[i+1]-1 if i+1<len(TIMES) else 846
  power=float(np.interp(n,[622,626,634,641,643,649,652,656,663,668,676,685,699,712,727,745,760,772,846],
    [.57,.54,.32,.49,.82,.81,.9,.97,.98,.95,.87,.8,.729,.64,.63,.48,.37,.32,.3]))
  plan.cel('R05_Frost_%03d'%n,tiles[j],5.6,n,end,power)
def brush(plan):
 rng=np.random.default_rng(1955)
 ts=[606,609,612,615,618,622,624,627,631]
 for i,n in enumerate(ts):
  w,h=1460,236
  sh=(w,h)
  paper=np.zeros((h,w),U)
  for q in range(940):
   x=int(rng.uniform(-10,w));y=int(rng.uniform(3,h+30))
   if x>765 and n<615:continue
   length=max(5,int(rng.uniform(6,27)))
   thick=int(rng.uniform(2,12))
   angle=float(rng.uniform(-96,76))
   opening=float(rng.uniform(32,200))
   cv.ellipse(paper,(x,y),(length,thick),angle,0.,opening,float(rng.normal(-17,17)),int(rng.uniform(1.8,4)))
  flakes=field(rng,(5,1),sh)*.23+field(rng,8,sh)*.22+field(rng,1,sh)*.47
  paper*=clip(.54+flakes)
  y=np.arange(h)[:,None]
  x=np.arange(w)[None,:]
  shade=maskfade(y,24,108)*maskfade(x,1458,1051)
  shade*=1.0 if n<=612 else .72+.28*maskfade(x,741,18)
  tone=np.where(paper<0,49,250)
  alpha=clip(abs(paper)*shade/119)
  asset=write('grove_%03d'%n,rgba(tone,alpha))
  e=ts[i+1]-1 if i+1<len(ts) else 633
  glow=[.28,.56,.76,.86,.82,.81,.77,.53,.34][i]
  plan.cel('R05_Grove_%03d'%n,asset,5.74,n,e,glow,0,356)
if __name__=='__main__':
 p=Plan();variation(p);brush(p);p.finish('patina')
