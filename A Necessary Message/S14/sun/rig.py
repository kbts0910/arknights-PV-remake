"""Final calibrated camera in metres. Report the expected uncertainty
of the nearest contact edge independently of the track of the sky."""
from .camera import *
from scipy.interpolate import UnivariateSpline
@lru_cache(1)
def contact():return np.loadtxt(S/'optical_axis.csv',delimiter=',')
def smooth_ride():
 a=initial().copy()
 n=contact()[:,0].astype('int32')
 obs=contact()
 # X motion of the head is constrained by both sides of the coat. Smooth
 # distances rather than height in screen space as these are perspective views.
 heel=np.interp(np.arange(START,END),n,obs[:,2])
 drive=np.interp(np.arange(START,END),n,obs[:,8])
 count=np.arange(START,END)
 # Reuse the physical pose in the dark lead-in where the head is out of frame.
 mask=(count>=4912)&(count<=5113)
 samples=drive[mask]
 # A consistently smooth dolly path can be fitted through illumination spikes.
 w=np.ones_like(samples)
 for k in range(4):
  fit=UnivariateSpline(count[mask],samples,w=w,s=.0028)
  w=1./np.sqrt(1.+((samples-fit(count[mask]))/.004)**2)
 fwd=fit(count)
 fwd-=fwd[REF-START]
 fwd[:16]=curve([4895,4900,4904,4908,4911,4916],[-.147,-.127,-.122,-.112,fwd[16],fwd[21]])(count[:16])
 fwd[:44]=fwd[:44]*.69+a[:44,1]*.31
 fwd[44:73]+=np.linspace(.31,0.,29)*(a[44:73,1]-fwd[44:73])
 zero=a[:,2].copy()
 for ix,i in enumerate(count):
  if i<4902:continue
  # Fit toes using the same optical convention as F4968. The centre of
  # defocus falls just below the painted shoe line for all marks.
  _,u=rays(i,962.,heel[ix]-1.75)
  zero[ix]=u*(1.-fwd[ix])-(TOE-408.)
 zero=gaussian_filter1d(zero,2.22,mode='nearest')
 zero-=zero[REF-START]
 return np.column_stack((a[:,0],fwd,zero))
def recover():
 q=smooth_ride()
 rows=[];errors=[]
 for j,(t,d,h) in enumerate(q):
  n=START+j
  y=screen(2.,TOE-408.,1.,F,t,d,h)[1]+408.
  apex=screen(2.,9.788,1.,F,t,d,h)[1]+408.
  if n>=4902:
   s=contact()[n-4901];errors.append([n,apex-s[4],y-s[2]+1.75])
  rows.append([n,t,d,h,0,d*RANGE,LENS_Z+h*RANGE/F,math.pi/2.+math.atan(t/F),0.,0.])
  if n%12==0:print(n,round(d,4),round(h,3),round(apex,2),round(y,2),np.round(errors[-1][1:],2) if n>4910 else '-')
 np.savetxt(D/'rig.csv',rows,fmt='%.10f',delimiter=',',header='frame,tilt,drive,lift,X,Y,Z,rx,ry,rz')
 np.savetxt(S/'error.csv',errors,fmt='%.6f',delimiter=',')
@lru_cache(1)
def clocktable():return np.loadtxt(D/'rig.csv',delimiter=',')
def eye(n):return clocktable()[n-START,1:4]
def project(n,x,y,k):
 a,b=screen(x-px,y-py,k,F,*eye(n))
 return a+px,b+py
def recover_xy(n,x,y,k):
 a,b=rays(n,x,y)
 _,d,h=eye(n)
 return a*(1.-k*d)+px,b*(1.-k*d)-k*h+py
def xyz(x,y,rho):
 y3=RANGE/rho
 return (y3*(x-px)/F,y3,LENS_Z-y3*(y-py)/F)
def rectify(n):
 t,d,h=eye(n)
 Q=np.array([[1.,0.,0.],[0.,0.,1.],[0.,1.,0.]])
 R=np.array([[1.,0.,0.],[0.,1.,-d*RANGE],[0.,0.,1.]])
 K=np.array([[F,0.,0.],[0.,F,(LENS_Z+h*RANGE/F)*F],[0.,0.,1.]])
 B=np.array([[1.,0.,960.],[0.,1.,408.],[0.,0.,1.]])
 H=np.array([[math.sqrt(1.+(t/F)**2),0.,0.],[0.,1.,t],[0.,-t/(F*F),1.]])
 # World ground projection. At the neutral view a point (0,D,0)
 # projects to (960,622.5), coinciding with both heels.
 return B@H@np.array([[F,0.,0.],[0.,0.,(LENS_Z+h*RANGE/F)*F],[0.,1.,-d*RANGE]])
def ground(n,x,y):
 u,v=rays(n,x,y);_,d,h=eye(n)
 plane=(LENS_Z+h*RANGE/F)*F/v
 return u*plane/F,plane+d*RANGE
if __name__=='__main__':recover()
