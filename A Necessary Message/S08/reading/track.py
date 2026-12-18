"""Camera registration by independent tracks in the lantern, boots and skin."""
from study import *
BOXES={
 'eye':(1000,56,1163,196),'hair':(925,11,1275,212),
 'paper':(886,248,1185,419),'hand':(1092,252,1203,442),
 'leftArm':(862,315,1002,476),'ribbon':(1255,642,1837,800),
 'mantle':(1114,378,1294,761),'lantern':(724,15,816,203),
 'crate':(421,595,785,810),'stakes':(1578,250,1865,687),
 'tent':(1323,97,1639,657),'sky':(1473,27,1848,310),
 'men':(87,336,393,595),'embers':(257,221,503,524)}
def grey(b):return c.cvtColor(b,c.COLOR_BGR2GRAY)
def probe(fixed,cur,pts,n):
 seed=pts.copy();seed[:,0,1]+=age(n)*.68
 kw=dict(winSize=(21,21),maxLevel=2,flags=c.OPTFLOW_USE_INITIAL_FLOW,
         criteria=(c.TERM_CRITERIA_COUNT|c.TERM_CRITERIA_EPS,31,.008))
 flow,ok,d=c.calcOpticalFlowPyrLK(fixed,cur,pts,seed,**kw)
 rev,ok1,d1=c.calcOpticalFlowPyrLK(cur,fixed,flow,pts.copy(),**kw)
 good=(ok[:,0]>0)&(ok1[:,0]>0)&(d[:,0]<18.)&(d1[:,0]<17.)
 good&=(flow[:,0,1]>7)&(flow[:,0,1]<809)
 good&=np.linalg.norm(pts-rev,axis=2)[:,0]<1.
 return pts[good,0],flow[good,0]
def region(a,b,p):
 x,y,u,v=p;sel=(a[:,0]>=x)&(a[:,0]<u)&(a[:,1]>=y)&(a[:,1]<v)
 q=a[sel];target=b[sel]
 if len(q)<8:return [np.nan]*6
 M,inliers=c.estimateAffinePartial2D(q,target,method=c.RANSAC,ransacReprojThreshold=1.12,maxIters=240,confidence=.995)
 if M is None:return [np.nan]*6
 delta=q@M[:,:2].T+M[:,2]-target
 ctr=np.float32([(x+u)*.5,(y+v)*.5])
 d=(M[:,:2]-np.eye(2))@ctr+M[:,2]
 return [*d,np.linalg.norm(M[0,:2]),np.degrees(np.arctan2(M[0,1],M[0,0])),np.median(np.linalg.norm(delta,axis=1)),len(q)]
def follow():
 fixed=grey(active(3144))
 valid=np.full(fixed.shape,255,'uint8')
 valid[:10]=valid[-10:]=0
 valid[:375,:740]=0
 valid[386:593,310:735]=0
 pts=c.goodFeaturesToTrack(fixed,2670,.00131,6.2,mask=valid,blockSize=5)
 logs=[]
 for n,b in frames(range(FIRST,LAST+1)):
  a,p=probe(fixed,grey(b),pts,n)
  row=[n,*region(a,p,(0,0,1920,816))]
  for k,box in BOXES.items():row.extend(region(a,p,box))
  logs.append(row)
  if n%11==0 or n in [FIRST,3143,3144,LAST]:
   print(n,*np.round(row[1:7],5),flush=True)
 names=['n']+[str(s)+'_'+kind for s in ['all',*BOXES] for kind in ['dx','dy','zoom','degree','residual','count']]
 np.savetxt(R/'camera.csv',logs,delimiter=',',fmt='%.7f',header=','.join(names),comments='')
if __name__=='__main__':follow()
