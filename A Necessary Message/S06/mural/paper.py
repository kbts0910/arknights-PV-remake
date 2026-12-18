"""Foreground leaves, lit debris and a second measured perspective plane."""
from flakes import *
from retouch import *
import flakes
CONTROL=['Left_coat','Companion','Breeze','Spectrum','Pocket','Dart','Tip','Ear','Throat','Middle','Braid','Pearl','Skew','Mica']
LOOSE=['Left_coat','Companion','Flicker','Edge','Spectrum','Corner','Umber','Tip','Mica','Sliver','Middle','Breeze','Pocket','Lacquer','Braid','Dart','Rod','Throat','Cinder','Ear','Pearl','Wing','Skew','Halo','Star']
@lru_cache(1)
def drift():
 out={}
 for n in interval('Song'):
  if n==2316:out[n]=sr(2.08,-1034.,-606.);continue
  if n in HOLD:out[n]=out[n-1];continue
  if n>=2406:
   m=out[2405].copy()
   m+=((n-2405)/6.)*(out[2405]-out[2399])
   out[n]=m;continue
  pairs=[]
  for label in CONTROL:
   a,b,s=flakes.raw(label,n)
   if s>.73:pairs.append((FLAKES[label][:2],[a,b]))
  assert len(pairs)>=3,n
  src,dst=np.swapaxes(np.asarray(pairs),0,1)
  m,ok=fit(src,dst,3.2)
  # Keep the pale flecks level. Suppress 1/50 degree tilt due to measurement noise.
  p=src[ok];q=dst[ok];a=p-p.mean(0);b=q-q.mean(0)
  s=(a*b).sum()/(a*a).sum()
  out[n]=sr(s,*np.mean(q-s*p,0))
 out[2360]=sr(1.)
 return out
def motion(n):return drift()[n]
def collect():
 keys=[2351,2353,2356,2359,2360,2362,2364,2366,2370,2372,2374,2377,2380,2383,2386,2391]
 stacks={t:[] for t in LOOSE}
 for n,v in grab(keys):
  for label in LOOSE:
   x,y,w,h=FLAKES[label]
   m=chain(motion(n),move(x-w,y-h))
   u=warp(v,m,(2*w+1,2*h+1),True)
   allowed=warp(np.ones(v.shape[:2],np.uint8),m,u.shape[1::-1],True)
   if allowed.mean()>.95:stacks[label].append(u)
 np.savez_compressed(str(QA/'motepaints.npz'),**{l:u8(np.median(s,axis=0)) for l,s in stacks.items()})
 np.savetxt(str(QA/'paper.csv'),[[n,*parts(motion(n))] for n in interval('Song')],delimiter=',',fmt='%.7f',header='n,s,x,y,ang')
def maskcut(img,bright=198.):
 h,w=img.shape[:2]
 x,y=np.meshgrid(np.linspace(-1.,1.,w,dtype=U),np.linspace(-1.,1.,h,dtype=U));r=(x*x+y*y)**.5
 # Feather the clear acetate, continuing the recorded warm tint to the very edge.
 keep=fade(r,1.,.68)
 shade=np.percentile(gray(img)[r>.68],32.)
 lum=gray(img).astype(U)
 t=fade(lum,min(bright-61.,shade+2.),bright)
 alpha=keep*clip(.91*t+.71*fade(r,.79,.22))
 return alpha
def lift(img,where,r,fall=0.):
 x,y,w,h=r
 l,t=x-w-where[0],y-h-where[1]
 return img[t:t+2*h+1,l:l+2*w+1].copy()
def clear(img,k,r,alpha,pad=4):
 x,y,w,h=r
 ox,oy=origin(k);l=x-w-ox;t=y-h-oy
 a0=l-pad-19;b0=t-pad-19;a1=l+2*w+1+pad+19;b1=t+2*h+1+pad+19
 a0,b0=max(0,a0),max(0,b0)
 sl=np.s_[b0:b1,a0:a1];old=img[sl].copy()
 q=np.zeros(old.shape[:2],np.uint8)
 y0,x0=t-b0,l-a0
 h0=min(alpha.shape[0],q.shape[0]-y0);w0=min(alpha.shape[1],q.shape[1]-x0)
 q[y0:y0+h0,x0:x0+w0]=np.uint8(alpha[:h0,:w0]>.056)
 # Catch a light tail whose position in the median plate differs from the front plane.
 q=cv.dilate(q,cv.getStructuringElement(cv.MORPH_ELLIPSE,(pad*2+1,2*max(1,pad//2)+1)))
 ok=cv.inpaint(old,q,5,cv.INPAINT_NS)
 img[sl]=mix(old,ok,blur(q.astype(U),1.43))
def scraps(k,img,p):
 bank=np.load(str(QA/'motepaints.npz'))
 for i,label in enumerate(LOOSE):
  b=bank[label];rect=FLAKES[label];x,y,w,h=rect
  a=maskcut(b,164. if label in ['Spectrum','Tip','Mica','Dart','Pearl','Braid','Cinder','Skew'] else 194.)
  clear(img,k,rect,a,10 if label not in ['Braid','Dart','Rod','Lacquer','Skew'] else 5)
  name='Paper_'+label
  sprite=save(name,paint(b,a))
  kk=[affinekey(n,chain(motion(n),move(x-w,y-h))) for n in interval(k)]
  p.place(name,sprite,9.12+.016*i,kk,plane='foreground')
def pick(k,img,p):
 if k=='Song':return scraps(k,img,p)
 parts0={
  'Silk':[(1501,258,32,36),(1368,611,25,15),(1281,672,24,20),(1418,735,19,23),(1582,904,20,16),(600,926,27,20),(1774,217,29,25),(1979,846,26,20),(2225,863,26,20),(603,1022,24,22)],
  'Sight':[(623,892,29,49),(1573,751,54,46),(28,931,22,25)],
  'Hilt':[]}
 for j,r in enumerate(parts0[k]):
  x,y,w,h=r;b=lift(img,origin(k),r)
  a=maskcut(b,183.)
  clear(img,k,r,a,3)
  name=k+'_Reflect_'+str(j+1).zfill(2)
  asset=save(name,paint(b,a))
  keys=[affinekey(n,where(n,k,x-w,y-h)) for n in interval(k)]
  p.place(name,asset,9.1+.02*j,keys,mesh='mural')
if __name__=='__main__':collect()
