"""High-speed camera. Extract independent traces for the skyline and the close crowd."""
from stage import *
PAN=[n for n,end in takes(C0,C1)]
TICKS=[n for n,end in takes(B1+1,C1)]
def pan_age(n):
 return step(n)-step(C0)
def sample_strip(frame):
 raw=frame[:,:,1]
 pen=c.createCLAHE(clipLimit=4.,tileGridSize=(26,11)).apply(raw)
 return c.addWeighted(pen,.68,raw,.32,0.)
def correspond(left,right,guess):
 # Move by most of the pan before finding local optical flow.
 pts=c.goodFeaturesToTrack(left,1850,.0013,8,blockSize=13)
 if pts is None:return np.empty((0,6))
 pts=pts[:,0]
 seed=pts+np.float32(guess)
 def lk(a,b,p,p0):
  p=p.copy()
  return c.calcOpticalFlowPyrLK(a,b,p,p0.copy(),winSize=(41,37),maxLevel=2,flags=c.OPTFLOW_USE_INITIAL_FLOW,
                               criteria=(c.TERM_CRITERIA_EPS|c.TERM_CRITERIA_COUNT,25,.04))
 q,v,e=lk(left,right,pts,seed)
 p,f,_=lk(right,left,q,pts)
 bad=np.linalg.norm(p-pts,axis=1)
 keep=(v[:,0]==1)&(f[:,0]==1)&(e[:,0]<29)&(bad<5.)
 return np.column_stack([pts,q-pts,bad,e[:,0]])[keep]
def describe(n,hits):
 for k,(lo,hi) in enumerate([(0,670),(670,1320),(1320,1920)]):
  h=hits[(hits[:,0]>=lo)&(hits[:,0]<=hi)]
  if len(h)<5:continue
  a=np.percentile(h[:,2:4],[15,50,85],axis=0)
  ok=(h[:,3]<68)&(h[:,3]>-10)&(h[:,2]>-245.)&(h[:,2]<-49.)
  if np.sum(ok)<4:continue
  print(n,k,len(h),np.round(a[0]),np.round(a[1]),np.round(a[2]),'G',np.round(np.median(h[ok,2:4],axis=0)),flush=True)
def trace():
 pairs={}
 previous=None;old=None
 for n,p in frames(PAN):
  current=sample_strip(p)
  if previous is not None:
   age=pan_age(old)
   speed=-94.-age*2.2
   a=correspond(previous,current,[speed,25.])
   pairs[str(old)]=a
   describe(old,a)
  previous=current;old=n
 np.savez_compressed(R/'FlightCamera.npz',**pairs)
def contact():
 pages=[];cols=2
 for n,p in frames(PAN):
  # 100-pixel guiding intersections support the perspective check.
  q=p.copy()
  for j in range(0,816,50):
   for i in range(0,1920,50):
    c.drawMarker(q,(i,j),(183,172,145),c.MARKER_CROSS,3,1,c.LINE_AA)
    if i%200==0 and j%200==0:c.putText(q,str(i//100)+'/'+str(j//100),(i+4,j+18),0,.51,(172,205,245),1,c.LINE_AA)
  img=fit(q,.42968)
  c.putText(img,str(n),(6,29),0,.77,(94,138,180),2,c.LINE_AA)
  pages.append(img)
 for i in range(0,len(pages),6):
  sheets=pages[i:i+6]
  if len(sheets)%2:sheets.append(np.zeros_like(sheets[0]))
  save(R/('PanGrid%d.jpg'%(i//6)),np.vstack([np.hstack(sheets[k:k+cols]) for k in range(0,len(sheets),cols)]))
if __name__=='__main__':
 trace()
 contact()
