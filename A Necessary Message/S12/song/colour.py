"""Re-expose the common painting through the two remaining lenses.

Each plate has a separate opacity control. The shallow depth of field at
the head and tail of the wide shot follows the measured x/y pupil values.
"""
from twin import *
B_LIGHT=[4376,4381,4385,4391,4399,4406,4411,4414,4416]
C_LIGHT=[4417,4418,4420,4421,4423,4428,4437,4448,4460,4469,4470,4480,4492,4499,4504,4510,4514,4516,4518,4519,4520]
SCHEDULE={'B':B_LIGHT,'C':C_LIGHT}
@lru_cache(None)
def pupils():
 rows=np.loadtxt(str(QA/'focus.csv'),delimiter=',')
 return {int(n):(sx,sy) for n,s,x,y,sx,sy,err in rows}
def pupil(q,n):
 if q=='B':return (.35,.35) if n<4414 else (.41,.43)
 if n in (4423,4424,4511):return (.51,.51)
 if n in pupils():return pupils()[n]
 return (.30,.30)
def available(n,q,source,expected):
 x,y=screen()
 values=gray(source).astype(U)
 guess=gray(expected).astype(U)
 diff=values-guess
 if q=='B':
  # The moving PEACE and comet are white chalk. The thin lettering on
  # the right is charcoal. Preserve unlettered samples between strokes.
  w=remove_white(n,source)
  mask=(~w)|((values<203)&(x<534)&(diff<58.))|((values>169)&(x>1499))
  mask&=~((x<509)&((values>219.)&(diff>17.)))
  return U(mask)
 warm=orange(n,source,6)
 sides=margins(n)
 z=(~warm)&((~sides)|(diff>-20.)|(values>192.))
 z&=~(sides&(values<77.)&(diff<-15.))
 if n>4517:
  z&=~((y>362)&(y<842)&(x>286)&(x<1711)&(values<138.)&(diff<-24.))
 return U(z)
def reink(art,q,n,v):
 m=local(q,n)
 pupil0=pupil(q,n)
 view=warp(art,m,SIZE)
 softview=wave(view,pupil0)
 ok=available(n,q,v,softview)
 # Use 60 x 34 spatial samples, well below the resolution of any
 # contours. Robust interpolation skips the changing text and pen shafts.
 plate=adjust(art,q,n,v,ok,pupil0,cell=(60,34))
 return plate
def build(q,a,b,out):
 schedule=SCHEDULE[q]
 used=[n for n in schedule if a<=n<=b]
 p=Plan()
 indices={(4379 if n==4376 else n):n for n in used}
 art=material()
 pieces,_,_=manual_paths(CITY,q)
 for n,v in grab(indices):
  plate=reink(art,q,n,v)
  commit(p,q,pieces,plate,indices[n],schedule,schedule[-1])
  print(q,n,pupil(q,n),len(p.layers),flush=True)
 p.finish(out)
def combine(name,subsets):
 p=Plan()
 for f in subsets:p.layers.extend(json.loads((D/(f+'.json')).read_text(encoding='utf8'))['layers'])
 p.finish(name)
def proof(q):
 names=['sweep','glints','march','air'] if q=='B' else ['wide','air']
 sc=scene(names)
 stamps=[4376,4378,4379,4385,4393,4406,4415,4416] if q=='B' else [4417,4420,4428,4440,4458,4470,4478,4498,4503,4515,4518,4520]
 tiles=[]
 for n,v in grab(stamps):
  z=sc.render(n)
  err=cv.absdiff(z,v)
  ok=available(n,q,v,z)>.5
  diff=u8(U(err)*4.)
  diff[~ok]//=7
  tiles.append(np.hstack([block(a,n,416) for a in [v,z,diff]]))
  if n in (4379,4393,4416,4428,4458,4478,4503,4520):dump('stage%d'%n,z)
  print(q,n,'MAE',np.round(err[ok].mean(),3),'p95',np.percentile(err[ok],95),flush=True)
  if len(tiles)>=4:
   dump('stage_'+q+str(n),np.vstack(tiles))
   tiles=[]
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='paint':build(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
 elif mode=='join':combine(sys.argv[2],sys.argv[3:])
 elif mode=='proof':proof(sys.argv[2])
