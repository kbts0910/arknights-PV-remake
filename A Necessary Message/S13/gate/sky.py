"""Night wash, sunset and distant flock. Hold the upper sky in camera space."""
from .masks import *
AIR=A/'sky';AIR.mkdir(exist_ok=True)
CHANGES=[4811,4823,4833,4839,4843,4847,4850,4854]
def clouds(n):
 a=frame(n)[:544].astype('float32')
 valid=clear(n,True)[:544]&~(expand(wallsky(n)[:544]>10,5))
 # Remove small distant birds and flare trails. The filtered discrepancy
 # between adjacent sky samples is only used to locate the moving ink.
 l=light(frame(n)[:544])
 dot=c.subtract(c.GaussianBlur(l,(15,15),3.7),l)
 d=expand((dot>4)&(np.indices(l.shape)[0]>240),4)
 valid&=~d
 valid[:5]=False
 # Restore levels inside the curved spaces of the glyphs, including
 # the diffuse specular halo that moves across them.
 hi=c.resize(grid(a,valid,(48,15),.61),(1920,544),interpolation=c.INTER_CUBIC)
 filt=valid&(np.max(a-hi,axis=2)<26.)
 filt[:287]=valid[:287]
 b=spread(a,filt)
 b[:5]=b[5]
 return b
def prepare():
 rows=[]
 for n in CHANGES:
  f=clouds(n)
  # Denoise the washed paper without removing the brighter silver rims.
  f=c.GaussianBlur(f,(5,5),.9)
  save(AIR/f'horizon_{n}.png',u8(f))
  rows.append(fit(u8(f),.32))
  print(n,flush=True)
 save(S/'daybreak.jpg',np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]))
def install(st):
 for i,n in enumerate(CHANGES):
  a=n if i==0 else CHANGES[i-1]
  b=CHANGES[i+1] if i<len(CHANGES)-1 else 4883
  keys=[]
  for t in range(a,b+1):
   mix=1. if t>=n else (number(t)-number(a))/(number(n)-number(a))
   keys.append([t,0,0,1,mix,0.])
  st.track('Clouds_'+str(n),AIR/f'horizon_{n}.png',1.+i*.08,keys)
 flock(st)
def wing_art():
 poses=[]
 # Two linked quills exposed over the sun. Wing bearing is unrelated
 # to the distance travelled across the skyline.
 for i in range(8):
  a=np.zeros((96,96),'uint8')
  h=20.*math.sin(i*.785398)-11.
  x=27.-abs(h)*.13
  for side in [-1,1]:
   q=np.array([(0,-1),(x*.3*side,.56*h-5),(side*x,h),(side*x*.64,h*.85+4),(side*6,h*.26+5),(0,5)])
   c.fillPoly(a,[np.rint(q+[48,48]).astype('int32')],255,c.LINE_AA)
  c.ellipse(a,(48,50),(12,5),0,0,360,255,-1,c.LINE_AA)
  a=fit(c.GaussianBlur(a,(15,15),2.3),.25)
  poses.append(save(AIR/f'swallow_{i}.png',rgba(a,(21,19,22))))
 return poses
def flock(st):
 poses=wing_art()
 # Home position at F4855 in image pixels. Shallow arc following the flock
 # from left to right as the camera falls below the battlements.
 birds=[(1128,280,5.7,-1.22,.75),(1330,293,4.05,-1.68,.56),(1305,298,5.26,-.95,.44),
  (1105,355,5.86,-1.25,.65),(1019,359,5.54,-1.47,.56),(1063,359,5.31,-1.34,.53),
  (1141,395,4.77,-1.4,.54),(1129,424,5.22,-.82,.5),(469,383,6.22,-2.,.82),
  (769,381,6.9,-1.47,.7),(604,411,4.3,-1.4,.43),(1314,366,4.38,-1.37,.48),
  (1430,339,5.3,-1.05,.46),(1522,328,5.85,-1.31,.44),(1603,378,5.4,-1.84,.38),
  (340,307,5.54,-1.53,.48),(192,326,5.7,-1.24,.72),(1467,392,6.0,-1.6,.75)]
 for k,(x,y,v,dy,size) in enumerate(birds):
  step=3 if k%4 else 2
  for t in range(4811,4884,step):
   keys=[]
   for n in range(t,min(4884,t+step)):
    dt=number(n)-number(4855)
    px=x+dt*v
    py=y+dt*dy+math.sin(dt*.21+1.19*k)*2.9+interp([(4811,-19),(4835,-10),(4855,0),(4867,-4),(4873,-20),(4876,-49),(4879,-93),(4882,-165)],actual(n))
    alpha=interp([(4811,.04),(4831,.42),(4852,.46),(4875,.55)],actual(n))
    angle=14.+math.sin(dt*.3+k)*8.
    dx,dy2=c.getRotationMatrix2D((0.,0.),angle,size)[:,:2]@np.array([12.,12.])
    keys.append([n,px-dx,py-dy2,size,alpha,angle])
   index=(int((t-4811)//step)+k*3)%8
   if -20<px<1940 and py<curtain(t)+20:st.track(f'Distant_{k+1}_{t}',poses[index],3.+k*.035,keys)
if __name__=='__main__':
 if 'mount' not in sys.argv:prepare()
 st=Stack(D,4811,4894);install(st);st.dump('clouds.json')
 print(len(st.layers))
