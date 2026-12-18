"""S01, ground-space contacts and two-link gait. All screen coords exclude the mattes."""
import math as m,json,cv2 as cv,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
S=D/'stride'
base=json.loads((D/'v1/scene.json').read_text())
coords=json.loads((S/'coords.json').read_text())
layers=[k for k in base['layers'] if '_Walker_' not in k['name']]
if (D/'ridge/layers.json').exists():
 layers=[k for k in layers if k['name'] not in ('A01_Ridge','A05_Halo')]+json.loads((D/'ridge/layers.json').read_text())
# Discard scale spikes from brush motion near the fade and flash.
for layer in layers:
 if layer['name']=='A01_Ridge':
  layer['keys']=[list(v)+[1] for v in [
   (56,-30,60,.918),(77,-110,71,.956),(86,-150,76,.974),(100,-211,81,1.002),
   (118,-292,91,1.035),(141,-396,102,1.079),(159,-476,113,1.114),
   (180,-572,122,1.157),(200,-670,133,1.207),(212,-734,139,1.24),
   (223,-791,144,1.267),(233,-843,149,1.293)]]
def save(n,im):
 cv.imwrite(str(S/(n+'.png')),im)
def clip(x):return np.minimum(1,np.maximum(0,x))
def pix(p):return np.asarray(p,float)
def scale(n,B):return 1.+.00032*(n-284) if B else 1.04-.00131*(n-80)
# Registration points on the top seam of the collar; independent of the ink mass.
anchors={80:(155,103),91:(160,90),103:(161,97),112:(163,98),120:(174,99),125:(168,99),129:(168,103),135:(173,101),139:(176,100),144:(173,103),149:(171,99),154:(182,97),160:(182,101),163:(180,99),186:(178,101),193:(163,101),203:(161,108),211:(173,103),216:(168,106),
228:(163,99),234:(162,99),240:(160,100),244:(163,98),247:(165,98),250:(165,95),253:(164,94),256:(164,96),260:(164,95),266:(165,94),269:(166,94),273:(165,93),281:(166,91),284:(166,91),288:(167,89),294:(167,90),300:(168,87),304:(168,86),308:(169,86),312:(170,85),324:(169,81),328:(169,81),337:(169,74),340:(169,75),344:(168,76),348:(167,76)}
# The exposed shins and feet are stripped from each body drawing.
def body(t):
 im=cv.imread(str(S/f'raw_{t}.png'))
 x,y,w=coords[str(t)];b=t>222
 Y,X=np.indices(im.shape[:2])/w
 g=cv.cvtColor(im,cv.COLOR_BGR2GRAY).astype('float32')
 alpha=clip((212.-g)/42.)
 if b:
  edge=228-(t-228)*.18 + np.interp(X,[0,95,112,180,202,232,270],[15,14,0,0,1,27,25])
  alpha*=clip((edge-Y)/6)*clip((X-19)/12)*clip((266-X)/16)
 else:
  edge=231-(t-80)*.084 + np.interp(X,[0,40,78,100,134,174,201,240],[-8,-9,-25,-11,10,0,-7,-9])
  alpha*=clip((edge-Y)/6)*clip((X-10)/8)*clip((237-X)/16)
  alpha*=clip((246-X-.32*np.maximum(0,Y-167))/8)
 alpha*=clip((Y-33)/9)
 save('coat_'+str(t),np.dstack((im,(alpha*255).astype('uint8'))))
for t in anchors:body(t)
# Painted bone stamps supersampled at 4x. Each stamp is rotated around its proximal joint.
R=4
def stroke(which):
 width=30;height=46
 canvas=np.zeros((height*R,width*R,4),np.uint8)
 def poly(xy,col):
  cv.fillPoly(canvas,[(np.asarray(xy)*R+np.array([15*R,5*R])).astype('int32')],col,lineType=cv.LINE_AA)
 if which=='heel':
  poly([(-3,-2.5),(2,-3),(3,1),(8,3.1),(10,4.7),(7,5.5),(.4,5.3),(-1,4),(-1,6),(-3,6)],(24,22,21,255))
  poly([(-1,-2),(1,-2),(1.3,2),(6,4),(3,4),(-.7,2)],(134,125,119,213))
 else:
  w=1 if which=='shin' else 1.24
  poly([(-3.5*w,-2),(3,-2),(3.6,6),(2.2,15),(1.3,22),(2.9,34),(-2.2,35),(-3.4,23),(-4.8*w,9)],(37,31,29,245))
  poly([(-2,6),(1,4),(1,14),(-1,21),(0,31),(-1,30),(-3,11)],(154,143,135,180))
  poly([(-3.4,27),(2.4,24),(2.3,27),(-3,30)],(39,35,34,230))
  poly([(-3.9,26),(-3.4,23),(1.4,19),(.3,23)],(61,57,50,250))
 noise=np.random.default_rng(22).uniform(.78,1,canvas.shape[:2])
 canvas[:,:,3]=(canvas[:,:,3]*noise).astype('uint8')
 save(which,canvas)
for k in ['shin','heel','thigh']:stroke(k)
def path(n,b):
 if b:
  d=n-230
  return pix([1034.8+1.675*d,202.8-.538*d])
 d=n-80
 return pix([1862.-3.052*d+.00342*d*d,96.7+.468*d])
def pose(n,b):
 if b:
  a=sorted(t for t in anchors if t>221 and t!=337)
  t=min(a,key=lambda t:abs(t-n))
  return t
 a=[80,91,103,112,120,125,129,135,139,144,149,154,160,163,186,193,203,211,216]
 # Repeat in sequence, preserving alignment to the wind direction.
 if n<=112:return [112,120,125,129,135,139,144,80,91,103,112,120,125,129,135,139,144,80,91][min(18,(n-56)//3)]
 if n<163:return min(a,key=lambda t:abs(n-t)) if n!=115 else 112
 return [163,135,139,144,149,154,160,186,193,203,211,216,125,129,135,139,144,149,154,160,163,186,193][(n-163)//3]
def add(name,z,art,keys):
 layers.append(dict(name=name,z=z,file='stride/'+art+'.png',keys=keys))
def row(n,q,s,a,angle=0):
 return [n,round(q[0],4),round(q[1]+256,4),round(s,7),round(a,5),round(angle,6)]
def place(n,anchor,ang,mag,opacity):
 c=m.cos(ang);s=m.sin(ang)
 pivot=mag*pix([15*c+5*s,5*c-15*s])
 return row(n,anchor-pivot,mag/R,opacity,m.degrees(ang))
def toleg(n,hip,knee,ankle,footangle,b,side,s):
 alpha=(.89 if side==0 else 1.)
 k=[]
 for u,v in [(hip,knee),(knee,ankle)]:
  dx,dy=v-u
  k.append(place(n,u,m.atan2(dx,dy),m.hypot(dx,dy)/34.,alpha if len(k) else alpha*.75))
 k.append(place(n,ankle,-footangle,s,alpha))
 return k
def solve(a,b,L):
 # Analytical two-link forward knee in the plane of travel
 v=b-a;dist=np.linalg.norm(v)
 if dist>2*L+.001:raise ValueError((dist,2*L))
 return (a+b)*.5+pix([v[1],-v[0]])*m.sqrt(max(0,L*L-(dist*.5)**2))/max(dist,.1)
def make_snow():
 im=np.zeros((54,116,4),np.uint8)
 rng=np.random.default_rng(411)
 y,x=np.mgrid[0:54,0:116]
 u=(x-56)/53.;v=(y-23+u*5)/17.
 amt=clip(1-u*u-v*v)
 noise=cv.resize(rng.normal(size=(16,29)),(116,54),interpolation=cv.INTER_CUBIC)
 sch=rng.normal(size=x.shape)
 ink=np.clip(212+14*noise+10*sch+18*v,161,239)
 for i in range(3):im[:,:,i]=ink+(2-i)*2
 im[:,:,3]=clip(.26*noise+.19*sch+amt*1.45)*np.sqrt(amt)*241
 save('wash',im)
 y,x=np.mgrid[0:14,0:40]
 shadow=np.full((14,40,4),[99,91,89,0],np.uint8)
 shadow[:,:,3]=np.clip((1.-((x-20)/20)**2-((y-7)/6)**2)*90+rng.normal(0,10,(14,40)),0,95)
 save('shadow',shadow)
make_snow()
def build(b):
 first,last=(222,361) if b else (56,230)
 label='B04' if b else 'A04'
 z=14 if b else 4
 T=20.2 if b else 18.6
 zero=239 if b else 97
 speed=pix([1.84,-.53] if b else [.52,-.42])
 def ground(n):
  return path(n,b)+pix([-3.,121.] if b else [-33.,74.])*scale(n,b)
 def camera(n):return ground(n)-speed*(n-zero)
 contacts=[[],[]]
 fog=[]
 legkeys=[[[],[],[]] for _ in range(2)]
 log=[]
 cel=None
 for n in range(first,last+1):
  t=pose(n,b);s=scale(n,b)
  fade=clip((n-222)/9) if b else 1.
  # Pelvis rises at midstance and lowers at double support. Keep the collar on a single smooth arc.
  phase=(n-zero)/T
  rise=-(1.-m.cos(phase*2*m.pi))*(1.62 if b else .86)
  collar=path(n,b)+pix([0,rise])
  if t!=cel:
   cel=t;keys=[]
   add(label+f'_Collar_{n}',z,'coat_'+str(t),keys)
  mag=s/scale(t,b)
  keys.append(row(n,collar-pix(anchors[t])*coords[str(t)][2]*mag,mag,fade))
  fog.append(row(n,ground(n)-s*(pix([58,43]) if b else pix([28,22])),s*(1 if b else .53),fade*(.96 if b else .31)))
  for side in (0,1):
   lane=side*2-1
   last_strike=zero+(m.floor((phase-side)/2)*2+side)*T
   progress=(n-last_strike)/T
   u=float(clip((progress-1.06)/.94))
   f=u**2*(3-2*u)
   footworld=speed*(last_strike-zero+T*.5+2*T*f)+lane*pix([1.6,2.85] if b else [3.2,1.5])
   lift=m.sin(u*m.pi)**1.32*(12 if b else 7.4)
   ankle=footworld+camera(n)-pix([0,lift+5.35*s*(1. if b else .62)])
   hip=collar+s*pix([-5+lane*1.9,59] if b else [-17+lane*2.6,37])
   knee=solve(hip,ankle,s*(36.9 if b else 24.5))
   # Project out-of-plane knee flexion towards the camera.
   knee=(hip+ankle)*.5+(knee-(hip+ankle)*.5)*(.47 if b else .19)
   size=s*(.77 if b else .47)
   contacts[side].append(row(n,ankle+pix([-15,0])*size,size,fade*float(clip(1-lift/6))*.76))
   rot=m.sin(u*m.pi*1.6)*m.sin(u*m.pi)*1.07
   for j,k in enumerate(toleg(n,hip,knee,ankle,rot,b,side,s*(1 if b else .62))):
    k[4]*=fade;legkeys[side][j].append(k)
   log.append([n,side,round(collar[0],2),round(collar[1],2),round(ankle[0],2),round(ankle[1],2),round(footworld[0],3),round(footworld[1],3),int(u==0),round(lift,2)])
 add(label+"_Snow",z-.08,"wash",fog)
 for k in range(2):
  add(label+"_Print_"+str(k),z-.57,"shadow",contacts[k])
  for j,piece in enumerate(['thigh','shin','heel']):
   add(label+('_Near_' if k else '_Far_')+piece,z-.43+.18*k+.01*j,piece,legkeys[k][j])
 np.savetxt(S/(label+'.csv'),log,fmt='%g',delimiter=',',header='frame,leg,neck_x,neck_y,ankle_x,ankle_y,ground_x,ground_y,planted,lift',comments='')
build(False);build(True)
# Register the painted upper body to the physical root. Limit the offset to 3px.
# Large wind streaks change the visible outline; use a fixed correction per exposure.
# The two files store screen-space measurements from the first gait pass.
def refine():
 for a,b in [(94,False),(231,True)]:
  name=S/('calibration_%d.csv'%a)
  if not name.exists():continue
  pts=np.loadtxt(name,delimiter=',')
  # horizontal residual after subtracting geometric travel; solve a constrained
  # alignment of the collar cels to avoid rocking across pose boundaries.
  n=pts[:,0].astype(int)
  root=np.array([path(f,b)[0] for f in n])
  target=pts[:,1]-root
  before=pts[:,3]-root
  obs=[l for l in layers if '_Collar_' in l['name'] and l['keys'][0][0]<=n[-1] and l['keys'][-1][0]>=n[0]]
  W=np.array([[float(l['keys'][0][0]<=k<=l['keys'][-1][0]) for l in obs] for k in n])
  d=np.diff(W,axis=0)
  # small Tikhonov penalty, smooth first difference of fitted torso registration
  H=W.T@W+5*d.T@d+.24*np.eye(len(obs))
  vec=W.T@(target-before)-5*d.T@np.diff(before)
  off=np.clip(np.linalg.solve(H,vec)*1.13,-3.8,3.8)
  for l,dx in zip(obs,off):
   for key in l['keys']:key[1]+=round(float(dx),3)
refine()
base['layers']=layers
(D/'scene.json').write_text(json.dumps(base,indent=1))
print(len(layers),'tracks')
