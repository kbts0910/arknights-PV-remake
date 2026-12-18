"""Register three passes over the same landscape, and the single 35 mm intermediate."""
from Studio.solve import *
import functools,json
D=ROOT/'S04/spread';R=D/'inspect';R.mkdir(exist_ok=True,parents=True)
@functools.lru_cache(None)
def scan():return footage(1477,1716,(0,-256,1920,1080))
def sample(n):return scan()[n-1477]
def features(n):
 g=c.cvtColor(sample(n),c.COLOR_BGR2GRAY)
 mask=np.zeros_like(g);mask[137:944]=255
 if n<1585:
  mask[:,0:388]=0;mask[476:600,1230:1690]=0
 else:mask[417:645,1200:1570]=0
 # Multiple subscale feature bands for the jump from a moving close-up to the wide scene.
 s=c.SIFT_create(nfeatures=2550,contrastThreshold=.018)
 pts,d=s.detectAndCompute(g,mask)
 return np.array([p.pt for p in pts],np.float32),d
def match(features,ref):
 a,da=ref;b,db=features
 matches=c.BFMatcher().knnMatch(da,db,k=2)
 pairs=[(i.queryIdx,i.trainIdx) for i,j in matches if i.distance<.726*j.distance]
 p,q=zip(*pairs)
 src=a[list(p)];dst=b[list(q)]
 M,inl=c.estimateAffinePartial2D(src,dst,ransacReprojThreshold=2.5,maxIters=7500,confidence=.999,refineIters=23)
 pts=np.hstack((src,dst))
 err=np.linalg.norm(src@M[:,:2].T+M[:,2]-dst,axis=1)
 return M,pts,err
def allposes():
 A={}
 ref=None
 for n in [1661,1503,1480,1529,1556,1530,1583,1584,1594,1608,1620,1635,1687,1715]:
  ft=features(n)
  if ref is None:ref=ft
  M,p,e=match(ft,ref);A[n]=M.tolist()
  print(n,np.round(M,3).tolist(),np.round([len(e),np.sum(e<3),np.median(e),np.linalg.norm(M[0,:2])],4),flush=True)
  np.savetxt(R/f'features{n}.txt',np.c_[p,e],fmt='%.3f')
 (R/'bases.json').write_text(json.dumps(A))
def gray(n):
 a=c.cvtColor(sample(n),c.COLOR_BGR2GRAY);a[:140]=71;a[940:]=71
 return a
def flow():
 data=json.loads((R/'bases.json').read_text())
 mat={}
 for start,end,center in [(1477,1530,1503),(1530,1584,1556),(1585,1716,1661)]:
  M=np.float64(data[str(center)])
  prev=np.eye(2,3)
  base=gray(center)
  exclude=np.zeros(base.shape,np.uint8)
  exclude[158:924,24:1896]=255
  if center==1503:exclude[:,:395]=0
  if center==1556:exclude[:,:370]=0;exclude[454:618,1210:1680]=0
  if center==1661:exclude[409:613,1164:1620]=0
  points=c.goodFeaturesToTrack(base,1500,.002,11,mask=exclude,blockSize=5)
  for sequence in [range(center,end),range(center-1,start-1,-1)]:
   prev=np.eye(2,3)
   for n in sequence:
    curr=gray(n)
    seed=(points@prev[:,:2].T+prev[:,2]).astype('float32')
    args=dict(winSize=(27,27),maxLevel=2,criteria=(3,30,.015))
    nxt,ok,loss=c.calcOpticalFlowPyrLK(base,curr,points,seed,flags=c.OPTFLOW_USE_INITIAL_FLOW,**args)
    back,ok2,_=c.calcOpticalFlowPyrLK(curr,base,nxt,None,**args)
    valid=(ok*ok2).ravel().astype(bool)&(np.linalg.norm(back-points,axis=2).ravel()<.88)&(loss.ravel()<18)
    a,b=points[valid].reshape(-1,2),nxt[valid].reshape(-1,2)
    step,ins=c.estimateAffinePartial2D(a,b,ransacReprojThreshold=1.37,maxIters=8000,confidence=.999,refineIters=24)
    err=(a@step[:,:2].T+step[:,2])-b
    if n%10==0:print(n,valid.sum(),ins.sum(),np.round(simplify(step,m=(960,540)),3),np.round(np.percentile(np.linalg.norm(err,axis=1),[50,80]),2),flush=True)
    mat[n]=step.tolist()
    prev=step
 (R/'tracking.json').write_text(json.dumps(mat))
if __name__=='__main__':
 if 'track' not in sys.argv:allposes()
 flow()
