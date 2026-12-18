"""Infer ground translation in its own coordinates. The horizon tilt and
viewing axis are shared with the mountains. Snow depth is fitted from
short, overlapping feature tracks. The scarf and feet have no vote."""
from .ice import *
def sky(n):
 tilt=pose(n)[0]
 q=np.array([[math.sqrt(1+(tilt/F)**2),0.,0.],[0.,1.,tilt],[0.,-tilt/F**2,1.]])
 return q
def world(n,drive,lift):
 # From (X=horizontal offset in 1/D units, Y=axial distance, 1)
 H=np.array([[1.,0.,0.],[0.,0.,lift],[0.,1.,-drive]])
 C=np.array([[1.,0.,960.],[0.,1.,408.],[0.,0.,1.]])
 return C@sky(n)@H
def matrices(n,m,delta,scale):
 return world(m,delta,scale)@np.linalg.inv(world(n,0.,1.))
def fit(p,cut):
 n,m=map(int,p[0,:2])
 x,y,u,v=p[:,2:6].T
 ax,ay=rays(n,x,y)
 bx,by=rays(m,u,v)
 _,d,z=pose(n);_,dt,zt=pose(m)
 delta0=(dt-d)/(213.+z)*1.e4;scale0=(213.+zt)/(213.+z)
 weights=unit((30.-p[:,-1])/15.)
 def f(param):
  delta,scale=param
  den=1.-ay*delta/1.e4
  return np.r_[(ax/den-bx)*weights,(ay*scale/den-by)*weights]
 k=[delta0,scale0]
 for j in [3.2,1.25,.66]:
  k=least_squares(f,k,loss='cauchy',f_scale=j,x_scale=[1.,.021],max_nfev=16).x
 true=np.hypot(ax/(1.-ay*k[0]/1.e4)-bx,ay*k[1]/(1.-ay*k[0]/1.e4)-by)
 return [n,m,len(x),delta0,scale0,*k,np.median(true),int((true<1.4).sum()),*np.percentile(true,[10,90])]
def trial():
 a=np.load(S/'glacier.npy')
 for n in np.unique(a[:,0]):
  p=a[a[:,0]==n]
  if len(p)<11:continue
  print(int(n),np.round(fit(p,1.)[2:],5))
def series():
 # Estimate transport at a few overlapping time scales. The fitted
 # vertical displacement is independent of horizontal grain magnification.
 out=[];start=4901
 for i in range(start,5113,3):
  for j in (i+4,i+9):
   m=min(j,5113)
   p=surface(i,m)
   if len(p)<22:continue
   out.append(fit(p,1.))
  if (i-start)%18==0:
   np.savetxt(S/'flow.tmp',np.array(out),delimiter=',',fmt='%.9f')
   print(i,len(out),flush=True)
 np.savetxt(S/'flow.csv',np.array(out),delimiter=',',fmt='%.9f')
if __name__=='__main__':
 if 'quick' in sys.argv:trial()
 else:series()
