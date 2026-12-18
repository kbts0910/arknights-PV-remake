"""Individual paths and cycles for the flock flying behind the title.
A constrained pose search follows the most readable wing in each cluster.
Where type masks a body, continue flight through the occlusion."""
from .fit import *
from scipy.ndimage import maximum_filter1d
# Position on F3839, apparent width, px per frame, phase (0..1),
# contrast in luminance units, in-plane bank, and shape bias.
DISTANT=np.array([
 (351,469,27,.75,-.54,.58,34,9,0),
 (362,513,28,.77,-.50,.73,33,7,0),
 (424,509,27,.71,-.54,.0,38,-9,0),
 (415,531,30,.77,-.54,.40,39,11,0),
 (411,537,26,.71,-.51,.75,33,0,0),
 (438,596,24,.76,-.53,.09,32,-3,0),
 (451,580,26,.66,-.56,.45,34,1,0),
 (501,546,28,.67,-.61,.51,44,4,0),
 (529,436,31,.67,-.68,.48,47,5,0),
 (614,544,26,.69,-.64,.45,48,0,0),
 (613,491,28,.67,-.60,.28,51,5,0),
 (637,469,27,.54,-.57,.58,47,6,0),
 (708,474,27,.63,-.67,.40,58,6,0),
 (704,530,23,.61,-.64,.59,59,15,0),
 (765,536,23,.61,-.65,.50,54,5,0),
 (993,390,30,.48,-.56,.09,59,2,0),
 (1079,426,19,.47,-.71,.55,48,7,0),
 (1124,394,21,.46,-.64,.05,56,8,0),
 (1136,478,21,.45,-.69,.55,49,11,0),
 (1328,340,23,.36,-.57,.47,52,6,0),
 (1459,342,28,.31,-.66,.03,41,-3,0),
 (1667,374,21,.28,-.74,.08,36,-8,0),
 (1666,396,21,.28,-.70,.14,36,-1,0),
 (245,560,21,.83,-.57,.65,18,4,1),
 (161,560,22,.94,-.54,.60,17,6,1),
 (374,649,21,.76,-.54,.59,28,6,1),
 (945,605,23,.53,-.72,.05,51,0,0),
 (971,617,20,.45,-.62,.43,49,9,0)
])
# Guide track is measured in effective drawing time.
ORIGIN=draw_no(3839)
def smguide(i,n):
 x,y,w,vx,vy,phase,power,bank,faint=DISTANT[i]
 t=draw_no(n)-ORIGIN
 pre=max(0.,-t-54.)
 u=t+pre*.36
 gate=ease(n,3750 if x>472 else 3780,3821)
 return np.array([x+vx*u, y+vy*t-pre*1.31, w/161.*(1.-.00063*t),
                  max(.5,power*(.095+.91*gate)),bank])
def flutter(phase,bank):
 # Lift, bank, tuck, dive and recover. Keep depth signs continuous.
 v=(phase%1.)
 t=knots(v,[(0.,3821.),(.13,3836.),(.31,3851.),(.45,3862.),(.59,3878.),(.74,3892.),(.93,3908.),(1.,3917.)])
 if t<=3911:f=spline(False)(t)
 else:f=spline(False)(3911)+(spline(False)(3821)-spline(False)(3911))*ease(t,3911,3917)
 # The counterstroke and shoulder stay on the same arc.
 r=math.radians(bank)
 co=math.cos(r);sn=math.sin(r)
 for j in [1,6]:
  x,y=f[j:j+2];f[j:j+2]=co*x-sn*y,sn*x+co*y
  f[j+3]+=bank
 f[0]+=bank
 return f
PHASES=22
@lru_cache(None)
def prints(i):
 _,_,s,_,bank=smguide(i,3839)
 a=[]
 for k in range(PHASES):
  p=footprint(flutter(k/PHASES,bank))
  p=c.resize(p,(round(284*s),round(308*s)),interpolation=c.INTER_AREA)
  z=c.GaussianBlur(p.astype('float32')/255.,(0,0),.92)
  a.append((z,np.sqrt(np.sum(z*z))))
 return a
SM_FIRST=3750
SAMPLING=list(range(SM_FIRST,3912,3))
def evaluate(d,i,n):
 x,y,s,power,_=smguide(i,n)
 roi=c.getRectSubPix(d,(96,96),(float(x),float(y)))
 R=(unit((roi/power-.17)/.63)*1.54-.54).astype('float32')
 out=[]
 for m,denom in prints(i):
  score=c.matchTemplate(R,m,c.TM_CCORR)/(denom*denom+1e-6)**.68
  h,w=score.shape
  r=score[(h-1)//2-13:(h-1)//2+14,(w-1)//2-13:(w-1)//2+14]
  y1,x1=np.indices(r.shape,'float32')
  y1-=13+(h-1)%2*.5;x1-=13+(w-1)%2*.5
  score=r-(x1*x1+y1*y1)*.0062
  _,a,_,(u,v)=c.minMaxLoc(score)
  out.append([a,x1[v,u],y1[v,u]])
 return np.array(out)
def delta(a):return (a+.5)%1.-.5
def plan(i,f):
 times=np.array([draw_no(n)-ORIGIN for n in SAMPLING])
 peak_phase=DISTANT[i,5]
 period=91.+(i*17)%33
 steps=np.arange(PHASES)/PHASES
 C=0.;route=[];valid=[]
 for j,(t,n) in enumerate(zip(times,SAMPLING)):
  p=f[j,:,0].copy()
  peak=p.max()
  # Suppress the optimizer for occluded or defocused wings.
  w=float(ease(peak,.8,3.75)*ease(n,3770,3812)*(1.-ease(n,3875,3897)))
  cycle=peak_phase+t/period
  p=(p-.15)*w-2.55*delta(steps-cycle)**2
  if j==0:C=p
  else:
   diff=delta(steps[None]-steps[:,None]-(t-times[j-1])/period)
   # Penalise instantaneous reversal or an exchange of two silhouettes.
   md=(f[j-1,:,1:][:,None]-f[j,:,1:][None])
   travel=(md*md).sum(-1)
   M=C[:,None]-94.*diff**2-.0045*travel*w*valid[-1]
   route.append(M.argmax(0))
   C=p+M.max(0)
  valid.append(w)
 r=[C.argmax()]
 for prev in reversed(route):r.append(prev[r[-1]])
 idx=r[::-1]
 fit=f[np.arange(len(idx)),idx];v=np.array(valid)
 phase=np.unwrap(np.array(idx)*(2.*np.pi/PHASES))/(2.*np.pi)
 phase=gaussian_filter1d(phase,.74,mode='nearest')
 def smooth(q):
  return gaussian_filter1d(v*q,1.45)/np.maximum(.23,gaussian_filter1d(v,1.45))
 shift=np.c_[smooth(fit[:,1]),smooth(fit[:,2])]
 t=np.array([draw_no(n)-ORIGIN for n in range(SM_FIRST,3912)])
 curve=PchipInterpolator(times,np.c_[phase,shift],axis=0)(t)
 poses=[]
 for n,(val,dx,dy) in enumerate(curve,SM_FIRST):
  x,y,s,power,bank=smguide(i,n)
  poses.append([x+dx,y+dy,s,*flutter(val,bank)])
 return np.array(poses)
def trace():
 vals=[]
 for n in SAMPLING:
  d=data(n)
  p=np.array([evaluate(d,i,n) for i in range(len(DISTANT))])
  vals.append(p)
  if n%12==0:print(n,flush=True)
 vals=np.stack(vals,axis=1)
 np.save(Q/'cycles.npy',vals)
def animate():
 vals=np.load(Q/'cycles.npy')
 curves=np.stack([plan(i,p) for i,p in enumerate(vals)])
 np.save(Q/'flock.npy',curves)
@lru_cache(1)
def flock():return np.load(Q/'flock.npy')
def member(i,n):return flock()[i,n-SM_FIRST]
def check():
 out=[]
 for n in (3791,3819,3839,3856,3870):
  a=frame(n).copy()
  for i in range(len(DISTANT)):
   x,y,s,*p=member(i,n)
   poly=c.findContours(footprint(p),c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)[0]
   paths=[np.rint((q-[142,154])*s+[x,y]).astype('int32') for q in poly]
   c.drawContours(a,paths,-1,(110,60,60),1,c.LINE_AA)
  out.append(a[322:619,281:1719])
 save(Q/'trailing.jpg',np.vstack(out))
if __name__=='__main__':
 if 'again' not in sys.argv:trace()
 animate();check()
