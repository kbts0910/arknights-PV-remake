"""Convert the printing and paper controls to individual exposure sheets."""
from .printer import *
import os
def granular(k):
 # A small set of independent paper negatives. The shadows and lights use
 # different island sizes, to avoid the look of electronic sensor noise.
 rng=np.random.default_rng(29107+31*k)
 h,w=408,960
 p=rng.standard_normal((h,w),'float32')
 q=rng.standard_normal((h//2,w//2),'float32')
 z=rng.standard_normal((h//4,w//4),'float32')
 high=.76*p+.51*c.resize(q,(w,h),interpolation=c.INTER_CUBIC)
 high+=.51*c.resize(z,(w,h),interpolation=c.INTER_CUBIC)
 Y,X=np.indices((h,w),'float32')
 shadow=1.+.35*ease(np.abs(X-478.),312.,480.)
 hue=np.where((high>0)[:,:,None],np.uint8([172,238,255]),np.uint8([21,16,23]))
 alpha=u8(unit((np.abs(high)-.61)/2.67)*18.*shadow)
 return np.dstack([hue,alpha])
def paper(out):
 for j in range(11):
  f=save(LETTER/f'Glaze{j}.png',granular(j))
  for n in range(3712+(j*4)%11,3912,11):
   out.still(f'Veil_{n}',f,318,n,n,x=.5,y=.5,s=2.,alpha=.34+.19*ease(n,3771,3826))
 # A two-pixel penumbra on either side of the aperture.
 for n in (3668,):
  e=np.empty((2,1920,3),'uint8');e[0]=11;e[1]=10
  out.still('Upper_flare',e,322,n,3711,y=-2)
  out.still('Lower_flare',e[::-1].copy(),322,n,3711,y=816)
 for n in range(3712,3912):
  cap=painted(n)
  z=ease(n,3788,3887)
  top=cap[3].astype('float32')
  btm=cap[-4].astype('float32')
  a=np.stack([top*(.31-.13*z),top*(.48-.2*z),top*(.92-.10*z)])
  b=np.stack([btm*.93,btm*(.6-.035*z),btm*(.435-.032*z)])
  out.still(f'Upperlight_{n}',u8(a),322,n,n,y=-2)
  out.still(f'Lowerlight_{n}',u8(b),322,n,n,y=815)
def expose(out,n):
 u,v,p=projection(n,foreground(n))
 sx,sy=transform(n)
 tags=c.remap(index_map(prefix(n)),sx,sy,c.INTER_NEAREST,borderMode=c.BORDER_REPLICATE)
 a=p[:,:,3]
 for j,key in enumerate(pieces(prefix(n)+'Plate'),1):
  mask=c.inRange(tags,j,j)
  q=c.bitwise_and(a,mask)
  x,y,w,h=c.boundingRect(q)
  if w*h<1:continue
  sl=(slice(y,y+h),slice(x,x+w))
  b=p[sl].copy();b[:,:,3]=q[sl]
  b[b[:,:,3]==0,:3]=0
  out.still(f'{key}_{n}',b,240+j,n,repeat(n),x=x+u,y=y+v)
def make(start=3685,stop=3912):
 t=time.perf_counter()
 out=Stack(LETTER,start,stop-1)
 for i,n in enumerate(exposures(start,stop)):
  if '--follow' in sys.argv:
   start_at=time.monotonic()
   while not (KEYS/f'reg_{n}.npy').is_file():
    if time.monotonic()-start_at>240:raise TimeoutError(n)
    time.sleep(1.5)
  expose(out,n)
  if i%10==0 or n==stop-1:print(n,round(time.perf_counter()-t,1),flush=True)
 if start==3685 and stop==3912:
  paper(out)
  out.dump()
 else:out.dump(f'layers_{start}_{stop}.json')
 print('Printed',len(out.layers),flush=True)
def collect():
 # The shared exposure list is sorted by physical depth before saving.
 out=Stack(D,3668,3911)
 for f in [SHADE,AERIAL,LETTER]:
  data=json.loads((f/'layers.json').read_text(encoding='utf8'))
  out.layers.extend(data['layers'])
 out.layers.sort(key=lambda r:r['z'])
 out.dump()
 print('Dawn',len(out.layers),flush=True)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='collect':collect()
 elif len(sys.argv)>1 and sys.argv[1].isdigit():make(*map(int,sys.argv[1:]))
 else:
  make()
  collect()
