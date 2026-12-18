"""Register clouds independently from the monument, then paint the missing sky."""
from rig import *
PAD=76
SIZE=(1920+PAD*2,816+PAD*2)
def shift(x,y):
 return np.float64([[1,0,x],[0,1,y],[0,0,1]])
def skydata(j):return R/('CloudStudy%d.png'%j)
def register(j):
 rig=Rig(j)
 a,b=clean(j)
 ids=sorted(set([a,a+1,b-1,b,REF[j]]+[hold(n) for n in range(a+3,b,6 if j==0 else 4)]))
 block=[]
 for n,pic in frames(ids):
  # Ignore every surface nearer than the amber cloud ceiling.
  matte=np.maximum(rig.bronze(n),rig.curb(n))
  good=np.uint8(matte<.015)
  if j:
   for polyline in [[611,575,735,560,734,534,611,550],[1402,472,1511,456,1505,423,1406,432]]:
    p=rig.project(polyline,n,2)
    c.fillPoly(good,[np.int32(np.round(p))],0)
  good=c.erode(good,np.ones((9,9),'uint8'))
  A=shift(PAD,PAD)@np.linalg.inv(rig.H(1,n))
  a=c.warpPerspective(pic,A,SIZE,flags=c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
  select=c.warpPerspective(good,A,SIZE,flags=c.INTER_NEAREST)
  a[:,:,0]=np.minimum(a[:,:,0],254)
  a[select==0]=255
  block.append(a)
  if n%5==0:print('cloud',j,n,flush=True)
 strips=[];holes=[]
 for i in range(0,SIZE[1],60):
  p=np.stack([im[i:i+60] for im in block],axis=-1)
  count=(p[:,:,0]<255).sum(axis=2)
  p.sort(axis=-1)
  # Low median avoids rare flashes without losing the glaze.
  y,x=np.indices(count.shape)
  target=np.float32(np.maximum(0,count-1))*.47
  lo=target.astype('int32')
  hi=np.minimum(lo+1,np.maximum(0,count-1))
  q=p[y,x,:,lo].astype('float32')
  strips.append(u8(q+(p[y,x,:,hi]-q)*(target-lo)[:,:,None]))
  holes.append(count==0)
 return np.vstack(strips),np.vstack(holes)

def fill(unpainted,absent,j):
 # A multiscale diffusion fills the areas buried under the stone cloak.
 # Keep visible texture exactly on its side of the edge.
 good=(~absent).astype('float32')
 base=unpainted.astype('float32')
 wash=good[:,:,None]*base
 mixed=np.full_like(wash,(67,102,203))
 for s in (180.,90.,45.,22.,10.,5.,2.):
  # Broad unsupported holes receive neighbouring warm colour.
  value=blur(wash,s)
  weight=blur(good,s)
  q=value/np.maximum(.001,weight)[:,:,None]
  v=fade(weight,.005,.12)[:,:,None]
  mixed=mixed*(1.-v)+q*v
 field=base.copy()
 field[absent]=mixed[absent]
 # Very fine texture is useful if the statue is adjusted in the editor.
 grain=np.random.RandomState(2719+j).normal(0,1.05,absent.shape).astype('float32')
 field[absent]+=grain[absent,None]
 return u8(field)

def paint():
 for j in (0,1):
  q,bad=register(j)
  print(j,'missing',int(bad.sum()),flush=True)
  p=fill(q,bad,j)
  save(skydata(j),p)
  save(R/('CloudCoverage%d.png'%j),u8(255.*(~bad)))
if __name__=='__main__':paint()
