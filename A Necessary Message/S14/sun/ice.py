"""Measure the depth and focus of the snow independently from the mountains."""
from .camera import *
def project_k(n,m,x,y,k):
 u,v=back(n,x,y,k)
 return forward(m,u,v,k)
def solve_k(n,m,x,y,u,v):
 a,b=rays(n,x,y);d,e=rays(m,u,v)
 _,h,z=pose(n)
 _,j,l=pose(m)
 x1=a*h-d*j
 y1=b*h-e*j+z-l
 k=((a-d)*x1+(b-e)*y1)/(x1*x1+y1*y1+.0001)
 X,Y=back(n,x,y,k)
 ux,vy=forward(m,X,Y,k)
 return X,Y,k,np.hypot(u-ux,v-vy),np.hypot(x1,y1)
@lru_cache(4)
def ice(n):
 q=grey(frame(n)).astype('float32')
 b=c.GaussianBlur(q,(5,5),.62)
 hi=b-c.GaussianBlur(b,(0,0),3.2)
 return u8(124.+hi/np.sqrt(.21+c.GaussianBlur(hi*hi,(0,0),3.6))*53.)
def floor_estimate(n):
 v=forward(n,960.,584.,.65)[1]
 return int(min(805.,max(5.,v)))
def surface(n,m):
 a=ice(n);b=ice(m)
 mask=np.zeros(a.shape,'uint8')
 mask[floor_estimate(n):805,24:1896]=1
 # Ignore the moving shadow immediately below the feet.
 mask[:floor_estimate(n)+111,867:1074]=0
 p=c.goodFeaturesToTrack(a,3400,.0041,6.,mask=mask,blockSize=5)
 if p is None:return np.zeros((0,12))
 x,y=p[:,0].T
 _,h,z=pose(n)
 u,v=rays(n,x,y)
 # First estimate treats the entire floor as a plane through the foot.
 init=v/((TOE-408.)+v*h+z)
 tx,ty=project_k(n,m,x,y,init)
 spec=dict(winSize=(19,19),maxLevel=3,flags=c.OPTFLOW_USE_INITIAL_FLOW)
 q=np.stack([tx,ty],axis=1).astype('float32').reshape(p.shape)
 keep=(ty<=804)&(ty>floor_estimate(m)-4)&(tx>10)&(tx<1910)
 p=p[keep];q=q[keep]
 if len(p)==0:return np.zeros((0,12))
 b1,ok,err=c.calcOpticalFlowPyrLK(a,b,p,q.copy(),**spec)
 p1,ko,ee=c.calcOpticalFlowPyrLK(b,a,b1,p.copy(),**spec)
 dist=np.linalg.norm(p-p1,axis=-1)[:,0]
 ix=(ok[:,0]>0)&(ko[:,0]>0)&(dist<.82)&(err[:,0]<26.)
 x,y=p[ix,0].T;u,v=b1[ix,0].T
 X,Y,k,d,kp=solve_k(n,m,x,y,u,v)
 return np.column_stack([np.full(len(X),n),np.full(len(X),m),x,y,u,v,X,Y,k,d,kp,err[ix,0]])
def test():
 a=[]
 for n,m in [(4906,4911),(4910,4914),(4911,4916),(4912,4922),(4919,4930),(4925,4934),(4931,4940),(4941,4953),(4957,4968),(4968,4986),(4986,5000),(5000,5020),(5020,5040),(5040,5065),(5065,5098),(5098,5109)]:
  p=surface(n,m)
  ok=(p[:,9]<1.5)&(p[:,10]>6.)&(p[:,8]>.01)
  sample=p[ok]
  if len(sample):
   q=sample[:,8]-(sample[:,7]-408.)/(TOE-408.)
   print(n,m,len(p),len(q),np.percentile(q,[10,25,50,75,90]).round(3),flush=True)
  else:print(n,'no texture',len(p),flush=True)
  a.append(p)
 np.save(S/'glacier.npy',np.vstack(a))
if __name__=='__main__':test()
