"""Measure the approach speed from the two hedgerows and the blue flecks on the ice.
No flow or reference frame is read by the final renderer."""
from .study import *
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
def detail(im,r):
 return unitcontrast(c.cvtColor(im,c.COLOR_BGR2GRAY),r)
def unitcontrast(u,r):
 return u8(128+(u.astype('float32')-c.GaussianBlur(u,(0,0),4.2))*r)
def path():
 rows=[]
 old=sample(2414)
 for n in range(2415,2482):
  im=sample(n)
  if step(n)==step(n-1):continue
  for area in range(3):
   x,y,w,h=[(0,0,476,512),(1444,0,476,512),(0,306,1920,510)][area]
   r=7.8 if area==2 else 2.3
   a=detail(old[y:y+h,x:x+w],r)
   b=detail(im[y:y+h,x:x+w],r)
   gate=np.full((h,w),255,np.uint8)
   if area==2:
    gate[:,538:1379]=0;gate[:78]=0
   k=c.goodFeaturesToTrack(a,240,qualityLevel=.002,minDistance=9,mask=gate,blockSize=6)
   if k is None:continue
   opts=dict(winSize=(49,49) if area==2 else (29,29),maxLevel=3,criteria=(c.TERM_CRITERIA_EPS|c.TERM_CRITERIA_COUNT,28,.015))
   j,ok,e=c.calcOpticalFlowPyrLK(a,b,k,None,**opts)
   v,ok2,ee=c.calcOpticalFlowPyrLK(b,a,j,None,**opts)
   valid=(ok.ravel()>0)&(ok2.ravel()>0)&(np.linalg.norm((v-k)[:,0],axis=1)<1.4)&(e.ravel()<39.)
   p=k[valid,0]+[x,y]
   d=j[valid,0]-k[valid,0]
   keep=(np.abs(d[:,0])<60)&(np.abs(d[:,1])<68)
   rows.extend([[n,area,*a,*b] for a,b in zip(p[keep],d[keep])])
  old=im
  if n%10==0:print(n,len(rows),flush=True)
 np.save(Q/'icepath.npy',rows)
def inspect():
 a=np.load(Q/'icepath.npy')
 for n in range(2416,2482,4):
  print(n,end=' ')
  for i in range(3):
   x=a[(a[:,0]==n)&(a[:,1]==i)]
   if len(x)<2:print('--',end=' ');continue
   q=x[:,4:]
   M,valid=c.estimateAffinePartial2D(x[:,2:4].astype('float32'),(x[:,2:4]+q).astype('float32'),ransacReprojThreshold=1.36)
   ratio=round(float(np.linalg.norm(M[0,:2])),4)
   print(len(x),int(valid.sum()),np.median(q[valid[:,0]>0],0).round(1).tolist(),ratio,end=' ')
  print()
def ground():
 k=np.load(Q/'icepath.npy');k=k[(k[:,1]==2)&(k[:,0]>=2420)]
 # Starting from a perspective floor, estimate velocity and the location of the horizon.
 def diff(par):
  horizon,zoom,speed,side,drift=par
  t=(k[:,0]-2451.)/30.
  a=unit((k[:,3]-horizon)/1500.)*speed*(1.+drift*t)
  delta=np.c_[(k[:,2]-960.)*a+side,(k[:,3]-horizon)*a*zoom]
  return (delta-k[:,4:6]).flatten()
 q=least_squares(diff,[-300.,1.,.031,.1,0.],loss='cauchy',f_scale=2.)
 print('floor',q.x,np.percentile(np.abs(diff(q.x)),[20,50,70,90]))
if __name__=='__main__':
 if 'stats' not in sys.argv:path()
 inspect();ground()
