"""Measure the tilt and push-in using visible contours on fixed landmarks.
No texture from the moving ribbon is used for the mountain camera fit."""
from .study import *
@lru_cache(1)
def meters():return np.loadtxt(S/'timing.csv',delimiter=',')
def sun(n):
 a=meters()[n-START,5:7].copy()
 if n<4911:
  a[0]=1154.7+(4911-n)*.18
  a[1]=np.interp(n,[4895,4899,4904,4907,4910],[ -288.,-182.,-90.,-35.,16.])
 return a
# Reusable screen reference F4968.
def denoise(q):
 v=grey(q)
 b=c.GaussianBlur(v,(0,0),1.02)
 z=c.GaussianBlur(b,(0,0),3.72)
 h=b.astype('float32')-z
 w=c.GaussianBlur(h*h,(0,0),4.5)
 v=h/np.sqrt(w+3.14)
 return u8(126.+55.*v)
def shrink(q):
 return c.resize(q,(960,408),interpolation=c.INTER_AREA)
@lru_cache(1)
def basis():
 v=denoise(shrink(frame(REF)))
 mask=np.zeros_like(v)
 # Include medium high frequency mountain ridges and the horizon line.
 mask[11:327,10:950]=1
 mask[180:,413:565]=0
 feats=c.goodFeaturesToTrack(v,3900,.0009,4.5,mask=mask,blockSize=5)
 return v,feats
def sample(n):
 a,p=basis();b=denoise(shrink(frame(n)))
 sx,sy=(sun(n)-sun(REF))*.5
 start=p+np.array([sx,sy],'float32')
 kept=(start[:,0,1]>4)&(start[:,0,1]<403)
 x=p[kept];init=start[kept].copy()
 if len(x)<5:return np.zeros((0,7))
 spec=dict(winSize=(23,23),maxLevel=3,flags=c.OPTFLOW_USE_INITIAL_FLOW)
 q,ok,e=c.calcOpticalFlowPyrLK(a,b,x,init.copy(),**spec)
 rev,ko,ee=c.calcOpticalFlowPyrLK(b,a,q,x.copy(),**spec)
 delta=np.linalg.norm((q-init)[:,0],axis=-1)
 active=(ok[:,0]==1)&(ko[:,0]==1)&(np.linalg.norm((rev-x)[:,0],axis=-1)<.93)&(e[:,0]<36.)&(delta<90.)
 i=x[active,0]*2.+.5;j=q[active,0]*2.+.5
 return np.column_stack([np.full(len(i),n),i,j,e[active],delta[active]])
def measure():
 v=[]
 for n in range(START,END):
  r=sample(n);v.append(r)
  if n%20==0:print(n,len(r),flush=True)
 np.save(S/'optic.npy',np.concatenate(v).astype('float32'))
def zone(i,a,b):
 return [(b<230.),(a<428)&(b>=230.)&(b<550.),(a>1430)&(b>253.)&(b<550.),
   (a>430)&(a<1450)&(b>244.)&(b<553.),(b>=552.), np.ones_like(a,bool)][i]
def experiment():
 raw=np.load(S/'optic.npy');track=[]
 for n in range(START,END):
  d=raw[raw[:,0]==n]
  center=np.float64([960.,410.])
  row=[n,*sun(n)]
  for i in range(6):
   idx=zone(i,d[:,1],d[:,2])
   v=d[idx].astype('float64');x=v[:,1:3];y=v[:,3:5]
   if len(v)>6:
    M,good=c.estimateAffinePartial2D(x.copy(),y.copy(),ransacReprojThreshold=3.,maxIters=700)
    if M is not None:
     align=M[:,:2]
     shift=align@center+M[:,2]-center
     error=np.linalg.norm(y-(x@align.T+M[:,2]),axis=1)
     row+=[len(v),good.sum(),*shift,align[0,0],align[0,1],np.median(error)]
     continue
   row+=[len(v)]+[0.]*6
  track.append(row)
 np.savetxt(S/'fit.csv',np.array(track),fmt='%.5f',delimiter=',')
if __name__=='__main__':
 if 'fit' not in sys.argv:measure()
 experiment()
