"""Moving blue-grey brush silhouettes of the two rows of thorns."""
from .ice import *
TWIG=D/'thorns'
TWIG.mkdir(exist_ok=True)
@functools.lru_cache(2)
def moves(side):
 # RANSAC on woody stems. An aperiodic speed change near each footfall is preserved.
 flow=np.load(Q/'icepath.npy')
 matrix={2414:np.eye(3)}
 for n in range(2415,2482):
  k=flow[(flow[:,0]==n)&(flow[:,1]==side)]
  if step(n)==step(n-1):matrix[n]=matrix[n-1];continue
  if len(k)<5:
   A=np.array([[1.014,0.,-14.],[0,1.014,5.]])
  else:
   A,ok=c.estimateAffinePartial2D(k[:,2:4].astype('float32'),(k[:,2:4]+k[:,4:6]).astype('float32'),ransacReprojThreshold=1.65)
  if n<2419:
   A=np.array([[1.013,0.,-13.],[0,1.013,4.2]])
  matrix[n]=np.vstack([A,[0,0,1]])@matrix[n-1]
 for n in range(2413,2404,-1):
  a=step(2414)-step(n)
  matrix[n]=np.array([[1.-.014*a,0.,12.8*a],[0,1.-.014*a,-4.9*a],[0,0.,1.]])
 return matrix
def twigs(side,n):
 x=0 if not side else 1376
 im=sample(n)[:552,x:x+544]
 lum=c.cvtColor(im,c.COLOR_BGR2GRAY).astype('float32')
 diff=c.morphologyEx(lum,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(27,29)))
 light=c.GaussianBlur(diff,(0,0),3.4)
 trace=unit((light-lum-2.0)/np.maximum(light-51.,48.))
 # Retain the thicker stems dark against a dry wash of sky.
 v,u=np.indices(trace.shape,dtype='float32')
 gain=unit((496.-v)/137.)*unit(((u if side else (543.-u))-6)/93.)
 trace=unit(trace*1.20)*gain
 # The hanging fabric is painted on its own exposure sheet.
 if n==2460 and side:trace*=1.-unit((57.-abs(u-126.))/12.)*unit((93.-v)/16.)
 trace[:1]*=.7
 trace=unit((trace-.003)*1.04)
 col=np.empty_like(im)
 col[:]=[94,68,44]
 original=unit((trace-.68)*2.6)
 col=c.blendLinear(im,col,original,1.-original)
 a=np.dstack([col,u8(trace*255.)])
 a[a[:,:,3]==0]=0
 return a
def build():
 s=Stack(TWIG,2406,2481)
 marks=[2419,2426,2433,2439,2446,2453,2460,2467,2474,2481]
 for side in range(2):
  mx=moves(side)
  for j,n in enumerate(marks):
   a=twigs(side,n)
   first=(marks[j-1] if j else 2407)
   last=(marks[j+1] if j+1<len(marks) else 2481)
   x0=1376 if side else 0
   keys=[]
   for k in range(first,last+1):
    A=mx[k]@np.linalg.inv(mx[n])
    x,y=(A@np.r_[x0,0.,1.])[:2]
    size=np.linalg.norm(A[0,:2])
    angle=math.degrees(math.atan2(A[0,1],A[0,0]))
    alpha=1.
    u=step(k)
    if j and k<n:alpha=ease(u,step(first),step(n))
    if k>n:alpha=ease(u,step(last),step(n))
    # Keep the bank hidden while the black brush still occupies the horizon.
    alpha*=ease(k,2410,2415)
    alpha=min(1.,alpha*1.11)
    keys.append([k,x,y,size,alpha,angle])
   s.track(f'Thorn_{side}_{n}',a,34.+j*.001,keys)
 s.dump()
def check():
 scene=Scene([DICE/'layers.json',TWIG/'layers.json'])
 tile=[]
 for n in [2419,2423,2428,2433,2440,2445,2452,2457,2464,2470,2477,2481]:
  im=scene.render(n)
  def samplebanks(q):return fit(np.hstack([q[:390,:485],q[:390,1435:]]),.32)
  tile.append(np.hstack([samplebanks(sample(n)),samplebanks(im)]))
 save(Q/'hedges.jpg',np.vstack(tile))
if __name__=='__main__':build();check()
