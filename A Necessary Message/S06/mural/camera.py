"""The four views are registered to a single stage at the broad view F2360."""
from lens import *
WORLD={'Hilt':sr(.2466,493.07,93.04,-.0385),'Silk':sr(.4986,817.98,610.86,.0258),
       'Sight':sr(.3431,659.75,225.24,.0569),'Song':sr(1.)}
def read(k):
 def rows(tag):return np.loadtxt(str(QA/('camera_'+tag+'.csv')),delimiter=',')
 if k=='Song':return np.concatenate([rows(k+'_2316'),rows(k+'_2365')])
 return rows(k)
@lru_cache(1)
def solve():
 out={}
 for k in SHOTS:
  measurements=read(k)
  assert len(measurements)==len(interval(k))
  for rec in measurements:
   n=int(rec[0])
   s,x,y,a=rec[1:5]
   center=sr(s,x,y,a)@[960.,540.,1.]
   if k in ('Hilt','Silk'):
    s=1.
    # Panning camera. The apparent slant from sparse features belongs to the ink.
    a=0.
   if k=='Sight':
    a=0.
    if n==2259:s=1.0207;center=U([1275.,599.5])
   if k=='Song':
    a=0.
    # Once the incoming wash covers most pixels, extend the last verified velocity.
    if n>=2409:
     s=.92159-(n-2408)*.00224
     center=U([964.65-.04*(n-2408),535.-.012*(n-2408)])
   u=sr(s,0.,0.,a)
   u[:,2]=center-u[:,:2]@[960.,540.]
   if n in HOLD:u=out[n-1].copy()
   out[n]=u
 return out
def local(n):return solve()[n].copy()
def stage(n):return chain(local(n),inv(WORLD[shot(n)]))
def project(n,origin=(0,0),detail=None):
 return chain(stage(n),WORLD[detail or shot(n)],move(*origin))
def bounds0(k):
 pts=np.vstack([transform(corners(),inv(local(n))) for n in interval(k)])
 return [int(q) for q in [*np.floor((pts.min(axis=0)-18.)/20.)*20.,*np.ceil((pts.max(axis=0)+18.)/20.)*20.]]
@lru_cache(4)
def bounds(k):
 return tuple(bounds0(k))
def extent(k):
 l,t,r,b=bounds(k)
 return (r-l,b-t)
def origin(k):return bounds(k)[:2]
def coords(k,rect=None):
 l,t,r,b=bounds(k) if rect is None else rect
 return np.meshgrid(np.arange(l,r,dtype=U),np.arange(t,b,dtype=U))
def region(k,l,t,r,b):
 x,y=origin(k)
 return np.s_[t-y:b-y,l-x:r-x]
def focus(n):
 intro={2254:.54,2255:.96,2256:2.05,2257:4.3,2258:8.2,2259:11.6,2260:6.0,2261:3.5,2262:2.,2263:1.,2264:.5}
 return float(intro.get(n,0.))
def finalfocus(n):
 return np.interp(n,[2403,2404,2405,2406,2410,2413,2415],[0.,.82,1.9,4.,10.,16.,16.])
def save_camera():
 vals=[]
 for k in SHOTS:
  print(k,bounds(k),extent(k),np.round(parts(WORLD[k]),4))
  for n in interval(k):vals.append([n,*parts(local(n)),*parts(stage(n))])
 np.savetxt(str(QA/'trajectories.csv'),vals,fmt='%.8f',delimiter=',',header='frame,detail_s,detail_x,detail_y,detail_angle,stage_s,stage_x,stage_y,stage_angle')
 (D/'scene.json').write_text(json.dumps({k:dict(frames=SHOTS[k],world=WORLD[k].tolist(),artBounds=bounds(k)) for k in SHOTS},indent=1),encoding='utf8')
if __name__=='__main__':save_camera()
