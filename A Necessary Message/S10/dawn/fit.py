"""Fit the moving skeleton to the high-contrast parts of the wingbeats.
The body origin and up/down wrist boundaries are constrained separately.
At an occlusion the registered wing is carried by the neighbouring keys."""
from .flap import *
from scipy.ndimage import gaussian_filter1d
AERIAL=D/'birds'
AERIAL.mkdir(exist_ok=True)
START={'Lead':3743,'North':3753,'South':3784,'East':3726,'Edge':3834,'Near':3882}
TONES={
 'Lead':[(3743,0),(3754,11),(3772,16),(3807,30),(3825,43),(3883,48),(3905,42),(3911,36)],
 'North':[(3753,0),(3774,12),(3800,14),(3826,18),(3855,28),(3894,32),(3911,30)],
 'South':[(3784,0),(3804,10),(3825,18),(3847,30),(3884,32),(3911,30)],
 'East':[(3726,0),(3741,22),(3753,38),(3797,35),(3824,22),(3841,16),(3871,20),(3890,19),(3911,23)],
 'Edge':[(3834,5),(3857,16),(3877,25),(3901,25),(3911,25)],
 'Near':[(3882,15),(3895,33),(3911,45)]}
def strength(name,n):return knots(n,TONES[name])
def source_fields(n):
 a=frame(n);g=c.cvtColor(a,c.COLOR_BGR2GRAY)
 small=c.resize(g,(640,272),interpolation=c.INTER_AREA)
 hi=c.morphologyEx(small,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(47,47)))
 sky=c.resize(c.GaussianBlur(hi,(0,0),1.35),(1920,816),interpolation=c.INTER_CUBIC)
 d=c.GaussianBlur(sky.astype('float32')-g,(0,0),1.13)
 mask=avoid(n,7+round(12.*ease(n,3885,3908)))
 mask[:24]=1;mask[-11:]=1;mask[:,:21]=1;mask[:,-16:]=1
 return d,1.-mask.astype('float32')
def field(n,name,d,b):
 x,y,scale=guide(name,n)
 # Compare the shape against real inked area, suppressing overlaid type.
 h=max(13.,strength(name,n))
 m=local(d,x,y,scale,386,410)
 valid=local(b,x,y,scale,386,410)
 margin=unit((m/h-.2)/.54)
 penalty=1.-1.82*margin
 penalty*=valid
 return c.resize(penalty.astype("float32"),(193,205),interpolation=c.INTER_AREA)
def objective(ref,a):
 # A template search constrains body travel. Shape parameters are bounded
 # independently of the position so that a moving wing cannot drag a bird.
 p=footprint(a)
 p=c.resize(p,(142,154),interpolation=c.INTER_AREA).astype('float32')/255.
 val=c.matchTemplate(ref,p,c.TM_CCORR)
 y,x=np.indices(val.shape,'float32')
 score=val+((x-25.5)**2+(y-25.5)**2)*.74
 _,_,(i,j),_=c.minMaxLoc(score)
 pose=np.array([(i-25.5)*2.,(j-25.5)*2.])
 target=val[j,i]
 return float(score[j,i]),pose,float(target)
def solve(ref,name,n):
 base=action(n,name);f=base.copy()
 # The two wing tips can pass at different times. Preserve the intended
 # action when unreadable by regularising angular sweep and projected reach.
 lim=np.array([6.,15.,16.,.29,9.,9.,15.,16.,.29,9.,9.])
 prior=np.array([0.,12.,14.,.16,5.,8.,12.,14.,.16,5.,8.])
 def cost(z):
  sc,pose,raw=objective(ref,z)
  return sc+21.*float(np.sum(((z-base)/lim)**2)),pose,raw
 init=cost(f);best=init
 for k in (1.05,.56):
  for i in (1,2,6,7,3,8):
   delta=k*prior[i]
   v=f.copy()
   for d in (-delta,delta):
    cand=f.copy();cand[i]+=d
    tmp=cost(cand)
    if tmp[0]<best[0]:v=cand;best=tmp
   f=v
 return [float(n),best[0],*best[1],*f,best[2],init[2]]
def measure():
 data={k:[] for k in GUIDES}
 for n in range(3726,3912,2):
  d,b=source_fields(n)
  for name in GUIDES:
   if n<START[name]:continue
   ref=field(n,name,d,b)
   data[name].append(solve(ref,name,n))
  if n%10==0:print(n,flush=True)
 np.savez(Q/'wing_fit.npz',**{k:np.array(v) for k,v in data.items()})
def curve(name,t,fit):
 mean=fit[:,1]
 trust=unit((-mean-68.)/891.)
 if name in ('Near','Edge'):trust*=.66
 if name=='Lead':trust*=1.-.46*ease(fit[:,0],3872,3890)
 # Smooth camera changes rather than altering wing phase after the fit.
 def blend(z,sigma):
  w=gaussian_filter1d(trust,sigma,mode='nearest')
  return gaussian_filter1d(z*trust,sigma,mode='nearest')/np.maximum(.19,w)
 shift=np.stack((blend(fit[:,2],1.89),blend(fit[:,3],1.45)),1)
 base=np.array([action(n,name) for n in fit[:,0]])
 adj=fit[:,4:15]-base
 fine=np.column_stack([blend(v,1.51) for v in adj.T])
 phase=np.array([action(n,name) for n in t])
 v=np.c_[shift,fine]
 d=PchipInterpolator(fit[:,0],v,axis=0)(np.clip(t,fit[0,0],fit[-1,0]))
 camera=np.array([guide(name,n) for n in t])
 camera[:,:2]+=d[:,:2]*camera[:,2:]
 return np.c_[camera,phase+d[:,2:]]
@lru_cache(1)
def table():
 a=np.load(Q/'wing_fit.npz')
 return {name:curve(name,np.arange(START[name],3912),a[name]) for name in GUIDES}
def bird(name,n):return table()[name][n-START[name]]
def proof():
 a=np.load(Q/'wing_fit.npz')
 for name in GUIDES:
  p=a[name]
  print(name,np.round(np.percentile(p[:,1:4],[20,50,80],axis=0),2),flush=True)
  seq=np.linspace(max(START[name],3750),3906,25).astype(int)
  arr=[]
  for n in seq:
   data=bird(name,n)
   m=frame(n)
   x,y,s=data[:3]
   im=local(m,x,y,s)
   raw=c.cvtColor(im,c.COLOR_BGR2GRAY)
   b=c.resize(raw,(71,77),interpolation=c.INTER_AREA)
   sky=c.morphologyEx(b,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(39,39)))
   delta=c.resize(sky,(284,308),interpolation=c.INTER_CUBIC).astype('float32')-raw
   img=c.cvtColor(u8(delta*172./max(12.,strength(name,n))),c.COLOR_GRAY2BGR)
   line=c.findContours(footprint(data[3:]),c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)[0]
   c.drawContours(img,line,-1,(86,237,225),2,c.LINE_AA)
   c.putText(img,str(n),(7,24),0,.62,(133,146,255),1,c.LINE_AA)
   arr.append(img)
  save(Q/f'align_{name}.jpg',np.vstack([np.hstack(arr[i:i+5]) for i in range(0,len(arr),5)]))
if __name__=='__main__':
 if 'preview' not in sys.argv:measure()
 proof()
