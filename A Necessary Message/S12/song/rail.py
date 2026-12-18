"""Subpixel optical registration. Repeated exposures use the same pose."""
from camera import *
CENTER=np.array([959.5,539.5])
@lru_cache(None)
def roughkeys(q):
 data=fetch('rough',q)
 return {int(j):(sr(s,x,y),int(k),e) for j,s,x,y,k,e in data}
def reference(q,n):
 if n in roughkeys(q):
  m,k,e=roughkeys(q)[n]
  if k>=6 and e<3.:return m
 return hint(q,n)
def visible(gray0,q,n,v):
 mask=active(q,n,v)
 mask[:12]=0;mask[-12:]=0;mask[:,:12]=0;mask[:,-12:]=0
 corners=cv.goodFeaturesToTrack(gray0,1800,.0027,10.,mask=mask,blockSize=6)
 return corners.reshape(-1,2)
def prep(v):
 return gray(v)
def compare(ref,q,n,v):
 base,p=ref
 estimate=reference(q,n)
 m0=prior()[MASTER[q]]
 seed=chain(estimate,inv(m0))
 from_frame=transform(p,seed)
 relevant=inside(from_frame,(24,24,1896,1056))
 mask=active(q,n,v)
 av=np.int32(np.rint(from_frame[relevant]))
 points=p[relevant][mask[av[:,1],av[:,0]]>0]
 sample=warp(prep(v),seed,SIZE,True,cv.INTER_LINEAR)
 if len(points)<14:return seed,0,99.,0.,None
 settings=dict(winSize=(25,25),maxLevel=2,minEigThreshold=.000018,
  criteria=(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,36,.004))
 pts,ok,err=cv.calcOpticalFlowPyrLK(base,sample,points,None,**settings)
 pa=points.reshape(-1,2);pb=pts.reshape(-1,2)
 valid=(ok.ravel()>0)&(err.ravel()<36.)&(np.linalg.norm(pa-pb,axis=1)<18.)
 a=pa[valid];b=transform(pb[valid],seed)
 if len(a)<6:return seed,0,99.,0.,None
 model,count,error=solve(a,b,seed)
 use=model if model is not None and count>4 else seed
 if q=='A' and abs(use[0,0]-1.)<.002:
  fixed=sr(1.,*use[:,2])
  rigid,num,rerr=solve(a,b,fixed,mode='fixed')
  if rerr<error+.12:use=rigid
 diff=b-transform(a,use)
 norms=np.linalg.norm(diff,axis=1)
 vecs=np.column_stack([a,diff,err[valid].ravel()])
 return use,count,error,float(np.percentile(norms,90.)),vecs
def fit_all(q,a,b):
 anchor=MASTER[q];im=frame(anchor)
 l=prep(im);p=visible(l,q,anchor,im)
 rows=[];history={}
 for n,v in grab(samples(range(a,b+1))):
  pose,num,err,hi,data=compare((l,p),q,n,v)
  model=chain(pose,prior()[anchor])
  if n==anchor:model=prior()[anchor].copy()
  rows.append([n,*parts(model)[:3],num,err,hi])
  if data is not None:history[str(n)]=data
  if n%7==0 or num<30 or err>.7 or n in (4375,4376,4377,4378,4416,4417,4418,4520):
   print(q,n,np.round(rows[-1][1:],4),flush=True)
 np.savetxt(str(QA/('rail_%s_%d.csv'%(q,a))),rows,delimiter=',',fmt='%.9f',header='n,scale,x,y,num,error,P90')
 np.savez_compressed(str(QA/('drift_%s_%d.npz'%(q,a))),**history)
if __name__=='__main__':fit_all(sys.argv[1],*map(int,sys.argv[2:]))
