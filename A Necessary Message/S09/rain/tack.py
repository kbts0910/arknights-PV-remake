"""Collect optical correspondences independent of the superimposed hot type."""
from probe import *
SZ=(960,540)
def prep(n,v):
 low=area(v,SZ)
 b,g,r=cv.split(low)
 z=gray(low)
 im=u8(255.*np.maximum(0.,(z.astype(U)-6.)/249.)**.57)
 valid=np.zeros_like(im)
 valid[72:469,3:-3]=255
 if n<3344 or n>=3357:
  y=np.arange(540,dtype=U)[:,None]
  d=r.astype(U)-g.astype(U)
  mark=(d>16.)&(y>211)&(y<331)
  if n>3388:mark|=(d>25.)&(y>190)&(y<412)
  valid[cv.dilate(np.uint8(mark),None,iterations=4)>0]=0
 valid[228:285,:299]=0;valid[253:285,639:]=0
 valid[z<13]=0
 return im,valid
def correspond(ref,test):
 a,okay=ref;b,keep=test
 p=cv.goodFeaturesToTrack(a,1150,.0032,4.8,mask=okay,blockSize=5)
 if p is None:return np.empty((0,5),U)
 criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,22,.017)
 settings=dict(winSize=(27,27),maxLevel=4,criteria=criteria,minEigThreshold=.00007)
 q,v,e=cv.calcOpticalFlowPyrLK(a,b,p,None,**settings)
 r,w,f=cv.calcOpticalFlowPyrLK(b,a,q,None,**settings)
 p,q,r=[u.reshape(-1,2) for u in (p,q,r)]
 cycle=np.linalg.norm(p-r,axis=1)
 ok=(v.ravel()*w.ravel()>0)&(cycle<1.24)&(e.ravel()<31.)
 ok&=np.linalg.norm(q-p,axis=1)<172.
 u,t=np.rint(q).astype(int).T
 ok&=(u>0)&(t>0)&(u<960)&(t<540)
 ok&=(keep[t.clip(0,539),u.clip(0,959)]>0)
 return np.column_stack((p[ok]*2.+.5,q[ok]*2.+.5,e.ravel()[ok]))
def solve(start,end):
 pairs={}
 prev=None
 for n,v in grab(range(start-1,end+1)):
  z=prep(n,v)
  if prev is not None:
   pairs[str(n)]=correspond(prev,z)
   if n%12==0:
    print(n,len(pairs[str(n)]),flush=True)
  prev=z
 np.savez_compressed(str(QA/('tacks_'+str(start)+'.npz')),**pairs)
@lru_cache(1)
def tacks():
 pairs={}
 for f in sorted(QA.glob('tacks_*.npz')):
  with np.load(f) as z:pairs.update({int(n):z[n] for n in z.files})
 return pairs
def model(pts,eps=3.):
 if len(pts)<2:return np.eye(2,3),0
 p=pts[:,:2];q=pts[:,2:4]
 a,k=fit(p,q,eps)
 return a,int(np.sum(k))
def apply(n,zone=None,eps=3.5):
 t=tacks()[n]
 if zone is not None:t=t[inside(t[:,:2],zone)]
 return model(t,eps)
def report():
 for n,p in sorted(tacks().items()):
  a,k=model(p)
  s,x,y,r=parts(a)
  delta=transform(np.array([920.,525.]),a)-[920.,525.]
  if n<=3335 or n%9==0:print(n,len(p),k,*np.round([s,*delta,r],3))
if __name__=='__main__':
 if len(sys.argv)==1:report()
 else:solve(int(sys.argv[1]),int(sys.argv[2]))
