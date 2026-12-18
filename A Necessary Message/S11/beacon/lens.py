"""Fit the measured camera projection at the cloud, monument and wall depths."""
from contours import *
from functools import lru_cache
GROUPS=['effigy','cloud','wall']
def paths(j):return R/('Parallax%d.npz'%j)
def masks(j):
 act=silhouette(j)
 ridge=wall() if j else np.zeros_like(act)
 field=np.uint8(np.maximum(act,ridge)>.25)
 sky=c.dilate(field,np.ones((65,65),'uint8'))==0
 # Exclude moving sparks in front of the aureole while measuring the sky.
 if j==0:sky[:394,780:1575]=False
 else:sky[:351,870:1405]=False
 m=(act>.5)&(ridge<.05)
 fence=(ridge>.5)&(act<.05)
 return [np.uint8(i)*255 for i in (m,sky,fence)][:3 if j else 2]

def readlight(pic,k):
 if k==2:
  return c.LUT(c.cvtColor(pic,c.COLOR_BGR2GRAY),u8(255.*(np.arange(256)/255.)**.55))
 if k==1:
  # High-pass in signed daylight plus a small low frequency anchor.
  x=c.cvtColor(pic,c.COLOR_BGR2GRAY).astype('float32')
  return u8(99.+.31*x+3.5*(x-blur(x,4.5)))
 return c.cvtColor(pic,c.COLOR_BGR2GRAY)

def points(im,m,k):
 seed=c.goodFeaturesToTrack(im,[1800,690,480][k],[.0014,.0005,.001][k],[6,13,10][k],mask=m,blockSize=[5,9,7][k])
 return seed.reshape(-1,2)

def follow(a,b,seed,k):
 d=[29,45,39][k]
 kw=dict(winSize=(d,d),maxLevel=5,criteria=(c.TERM_CRITERIA_EPS|c.TERM_CRITERIA_COUNT,23,.02))
 v,w,z=c.calcOpticalFlowPyrLK(a,b,seed,None,**kw)
 back,t,err=c.calcOpticalFlowPyrLK(b,a,v,None,**kw)
 valid=(t[:,0]>0)&(w[:,0]>0)&(np.linalg.norm(back-seed,axis=1)<[1.,1.65,1.05][k])
 valid&=(v[:,0]>2)&(v[:,0]<1917)&(v[:,1]>2)&(v[:,1]<813)
 if k!=0:
  m,_=c.estimateAffinePartial2D(seed[valid],v[valid],ransacReprojThreshold=4.)
  if m is not None:
   diff=np.linalg.norm(v-c.transform(seed[:,None],m)[:,0],axis=1)
   valid&=diff<16.
 delta=v-seed
 delta[~valid]=np.nan
 return delta

def regress(seed,ts,uv,k):
 # A cubic in exposure time stabilizes individual tracks through the
 # moving hot spots. Failed round trips never contribute to a fit.
 t=ts/40.
 A=np.column_stack([t,t*t,t*t*t])
 y=np.asarray(uv)
 good=np.isfinite(y[:,:,0])
 y=np.nan_to_num(y)
 for iteration in range(3):
  aa=np.einsum('ti,tj,tn->nij',A,A,good)+np.eye(3)*np.array([.00005,.0008,.004])
  rhs=np.einsum('ti,tnd,tn->nid',A,y,good)
  C=np.linalg.solve(aa,rhs)
  yy=np.einsum('ti,nid->tnd',A,C)
  err=np.linalg.norm(yy-y,axis=2)
  good&=err<[2.4,1.9,1.75][iteration]
 valid=(np.sum(good,axis=0)>len(ts)*.47)
 valid&=np.any(good[t<-.33],axis=0)&np.any(good[t>.29],axis=0)
 if k!=0:
  valid&=np.linalg.norm(C[:,2],axis=1)<3.5
 # Coherence against simultaneous neighbours rejects isolated drifting
 # travelling embers. Check both signs of perspective movement.
 S=seed[valid];Q=C[valid]
 if len(S)>18:
  a=np.sum((S[:,None]-S[None,:])**2,axis=2)
  near=np.argpartition(a,9,axis=1)[:,:10]
  diff=np.linalg.norm(Q[:,0]-np.median(Q[near,0],axis=1),axis=1)
  rad=np.sqrt(np.take_along_axis(a,near,axis=1).max(1))
  okay=diff<(1.8+.14*rad)
  S=S[okay];Q=Q[okay]
 print(GROUPS[k],len(seed),'valid',len(S),'residual',np.round(np.percentile(err[:,valid][good[:,valid]],[50,90]),3),flush=True)
 return S,Q

def track(j):
 a,b=clean(j)
 ids=sorted(set([hold(n) for n in range(a,b+1,4)]+[a,b,REF[j]]))
 start=active(REF[j])
 art={}
 for k,m in enumerate(masks(j)):
  light=readlight(start,k)
  seeds=points(light,m,k)
  print(j,k,len(seeds),flush=True)
  art[k]=[light,seeds,[]]
 for n,pic in frames(ids):
  for k,(light,seeds,data) in art.items():
   if n==REF[j]:data.append(np.zeros_like(seeds))
   else:data.append(follow(light,readlight(pic,k),seeds,k))
  print(n,'tracked',flush=True)
 out={}
 t=np.float32([age(n,j) for n in ids])
 for k,(_,seeds,data) in art.items():
  p,q=regress(seeds,t,data,k)
  out['p'+str(k)]=p
  out['q'+str(k)]=q
 np.savez(paths(j),**out)

if __name__=='__main__':
 for j in (0,1):track(j)
