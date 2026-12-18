"""Separate cloud masses and fit each one's drifting projection."""
from clouds import *
from functools import lru_cache
from Studio.layers import draw,textures
NAMES=['Near','Far']
def kind(j):return NAMES[j]
def place(j,base):return D/(base+str(j))
def skyfield(j):
 q=read(skydata(j))
 broken=np.zeros(q.shape[:2],'uint8')
 for x,y,r in ([(841,836,21),(743,792,12),(865,759,9)] if j==0 else [(1515,470,25),(1628,419,13),(1293,490,10)]):
  c.circle(broken,(x+PAD,y+PAD),r,255,-1)
 q=c.inpaint(q,broken,6,c.INPAINT_TELEA)
 # The haze at the aperture is independent of clouds. Continue spare
 # cloud paint into the eight pixels touched by edge falloff.
 if not j:
  q[:PAD-6]=q[PAD-6]
  q[PAD+831:]=q[PAD+830]
 return q

def shape(j):
 # Strokes overlap well past the visible feather. This also gives the
 # editor room to move individual masses without uncovering black edges.
 h=0 if not j else -110
 return [
  ('HighAsh',4,[-100,-100,727,-100,862,142+h,529,282+h,212,372+h,-100,420+h],1.),
  ('Ceiling',5,[336,-100,1585,-100,1527,212+h,1351,294+h,1104,398+h,767,366+h,515,203+h],1.),
  ('EastShade',6,[1341,-100,2054,-100,2054,497+h,1713,400+h,1487,374+h,1380,228+h],1.),
  ('Smoulder',7,[-100,226+h,440,174+h,915,356+h,995,579+h,649,782+h,105,609+h,-100,557+h],1.),
  ('AmberShelf',8,[995,166+h,1425,124+h,1597,303+h,2016,300+h,2025,680+h,1794,676+h,1327,612+h,1024,687+h],1.),
  ('WestSmoke',9,[-110,50+h,39,110+h,172,266+h,265,316+h,453,475+h,447,578+h,306,677+h,245,919,-101,919],1.),
  ('SouthCloud',10,[253,441+h,511,469+h,711,482+h,997,383+h,1228,681+h,1197,953,140,927,304,639+h],1.),
  ('Furnace',11,[1175,487+h,1375,456+h,1638,515+h,1898,480+h,2074,534+h,2075,955,1058,927],1.)]

def keys(rig,points,x,y,stride=1):
 # Similarity transform at the mass centroid, fitted to the full
 # perspective camera. Individual mountains of vapour slide past each other.
 p=np.float64(points)
 z=p[:,0]+1j*p[:,1]
 centre=z.mean()
 radius=np.sum(np.abs(z-centre)**2)
 a,b=extent(rig.j)
 poses=[]
 for n in range(a,b+1):
  out=matrix_apply(rig.H(1,n),p)
  w=np.float64(out[:,0])+1j*np.float64(out[:,1])
  gain=((w-w.mean())*np.conj(z-centre)).sum()/radius
  origin=w.mean()+gain*(x+1j*y-centre)
  poses.append([n,float(origin.real),float(origin.imag)+132.,abs(gain)*stride,1.,-np.angle(gain,deg=True)])
 return poses

def prepare(j):
 sky=stack(place(j,'ceiling'),*extent(j))
 rig=Rig(j)
 prefix=kind(j)
 atlas=skyfield(j)
 low=c.resize(atlas,(SIZE[0]//8,SIZE[1]//8),interpolation=c.INTER_AREA)
 # Colour gradient sampled at cell centres. All fine clouds are separate.
 p=np.float32([[120,80],[1800,80],[1800,710],[120,710]])
 sky.track(prefix+'Horizon',low,2,keys(rig,p,3.5-PAD,3.5-PAD,8.))
 for title,z,pts,alpha in shape(j):
  v=np.float32(pts).reshape(-1,2)
  m=poly(v+PAD,23.,atlas.shape[:2])
  # The soft cloud shadow on the bright sky should not be sampled
  # against black when different projections overlap.
  x,y,r,b=bbox(m>.002,2)
  rgba=np.dstack([atlas[y:b,x:r],u8(255.*m[y:b,x:r])])
  sky.track(prefix+title,rgba,z,keys(rig,v,x-PAD,y-PAD))
 sky.dump()

def make(j):
 prepare(j)
 group=Scene([place(j,'ceiling')/'layers.json'])
 rig=Rig(j)
 a,b=clean(j)
 boards=[];stats=[]
 for n,pic in frames([a,(a+REF[j])//2,REF[j],(b+REF[j])//2,b]):
  s=group.render(n)
  occ=np.maximum(rig.bronze(n),rig.curb(n))
  valid=c.dilate(np.uint8(occ>.01),np.ones((16,16),'uint8'))==0
  d=c.absdiff(s,pic)
  print('sky',n,np.round(d[valid].mean(0),3),np.round(np.percentile(d[:,:,1][valid],[50,97,99.5]),2),flush=True)
  s[~valid]=0
  d[~valid]=0
  boards.append(fit(np.hstack([s,u8(5.*d)]),.36))
 save(R/('CloudLayers%d.jpg'%j),np.vstack(boards))
if __name__=='__main__':
 for j in (0,1):make(j)
