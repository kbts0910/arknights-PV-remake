"""The distance and height of the camera are tied to the planted boots
and to a point on the centre of the crown. Soft focus broadens the soles
late in the shot. Refine the poses by the profile of the central edge."""
from .camera import *
def fit_edge(yy,v,p,sigma=2.,lim=13.):
 from scipy.special import erf
 vals=np.array(v,'float64')
 def loss(z):
  x,w,a,b=z
  predict=(.5+.5*erf((yy-x)/w))*b+a
  return np.r_[predict-vals,(x-p)*.47,(w-sigma)*1.26]
 z=least_squares(loss,[p,sigma,vals[0],vals[-1]],bounds=([p-lim,.5,-5,-245],[p+lim,14,260,245]),loss='soft_l1',f_scale=1.91,max_nfev=40).x
 return z[:2]
def fit_boot(n):
 q=frame(n)
 v=grey(q)[:,958:966].astype('float64').mean(1)
 foot=forward(n,962.,622.5,1.)[1]
 y=np.arange(max(0,int(foot)-21),min(816,int(foot)+19))
 sx,sw=fit_edge(y,v[y],foot,2.35 if n<4959 else 4.12)
 if n<4911:return [n,sx,sw,0,0]
 # Attachment of the crown. Avoid sampling the two pins outside the crown.
 y0=forward(n,962.,419.,1.)[1]
 yy=np.arange(max(0,int(y0)-10),min(816,int(y0)+15))
 vv=q[:,960:968,1].astype('float64').mean(1)
 tx,tw=fit_edge(yy,vv[yy],y0,1.,lim=10.)
 return [n,sx,sw,tx,tw]
def measure():
 a=np.array([fit_boot(n) for n in range(4901,END)])
 np.savetxt(S/'contact.csv',a,fmt='%.7f',delimiter=',')
def pin():
 raw=np.loadtxt(S/'contact.csv',delimiter=',')
 pole=raw[REF-4901,1];apex=raw[REF-4901,3]
 print('Ref',apex,pole)
 path=[]
 for n,sx,sw,tx,tw in raw:
  n=int(n)
  s,d,z=pose(n)
  _,toe=rays(n,962.,sx);_,tip=rays(n,962.,tx)
  dolly=1.-(pole-apex)/(toe-tip) if n>=4911 else d
  lift=toe*(1.-dolly)-(pole-408.)
  path.append([n,s,sx,sw,tx,tw,d,z,dolly,lift])
 path=np.array(path)
 np.savetxt(S/'optical_axis.csv',path,fmt='%.7f',delimiter=',')
 for p in path[::13]:print(int(p[0]),p[2:].round(4))
if __name__=='__main__':measure();pin()
