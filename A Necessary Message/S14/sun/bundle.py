"""Estimate relief from parallax. The camera tilts down and moves forward from
the neutral pose at F4968. Units are normalised to the distance of the figure."""
from .calibration import *
from scipy.spatial import cKDTree
def screen(x,y,depth,f,tilt,travel,height):
 # depth is inverse axial distance, =1 at the figure.
 den=1.-travel*depth
 y=y+height*depth
 r=den-y*tilt/(f*f)
 return x*np.sqrt(1.+(tilt/f)**2)/r,(y+tilt*den)/r
@lru_cache(1)
def feet():return np.loadtxt(S/'boots_4895.csv',delimiter=',')
@lru_cache(1)
def focal():return np.loadtxt(S/'focal.csv',delimiter=',')
def approx(n):
 # First estimate with the sky and figure moved independently.
 shift=focal()[n-4904,-4]
 if n<4906:shift=whole(n)[1]
 return shift
def baseline():
 # The appearance of the travelling figure is a useful distance scale.
 # Only use low frequencies, since the tip of the broad sleeve also swings.
 s=gaussian_filter1d(feet()[:,6],3.24,mode='nearest')
 s/=s[REF-START]
 return s
def pack():
 p=points().astype('float64')
 code=identify(p[:,1],p[:,2])
 n=p[:,0].astype(int)
 x=p[:,1]-px;y=p[:,2]-py
 u=p[:,3]-px;v=p[:,4]-py
 k=(n>=4905)&(code<6)&(p[:,5]<31.)&(np.abs(rails()[n-START,-4]-(v-y))<14.)
 raw=np.stack([n,x,y,u,v,code,(p[:,5]/18.)**2],axis=1)[k]
 labels,idx=np.unique(raw[:,1:3],axis=0,return_inverse=True)
 return raw,labels,idx
def avg(z,idx,weights):return np.bincount(idx,weights=weights*z)/np.maximum(1.e-8,np.bincount(idx,weights=weights))
def solve():
 raw,pts,idx=pack()
 n,x,y,u,v,code,err=raw.T
 n=n.astype('int32')-START
 code=code.astype(int)
 k0=np.float64([.06,.072,.095,.132,.142,.183,.46])
 tilt=np.zeros(END-START)
 for i in range(4905,END):tilt[i-START]=approx(i)
 scale=baseline()
 # Give the late frames the most leverage for the distance fit.
 f=2360.
 s=scale/np.sqrt(1.+(tilt/f)**2)
 travel=1.-1./s
 z=(feet()[:,5]-518.-tilt)/s-(1.-1./s)*110.
 z=gaussian_filter1d(np.clip(z,-15.,8.),3.)
 height=z.copy()
 prior=np.array([k0[identify(np.array([xx+px]),np.array([yy+py]))[0]] for xx,yy in pts])
 K=prior.copy()
 W=1./(1.+err)
 # For fixed K, the angular term and relative drive only have one free
 # scale. Local distances are estimated from persistent features over time.
 for iteration in range(9):
  k=K[idx]
  if iteration in (1,3,5,7):
   # Recover the focal length from the curvature of the tilted cloud and skyline.
   z=(n>=17)&(n<55)&(np.abs(x)>140.)
   def cost(foc):
    j=foc[0];a,b=screen(x[z],y[z],k[z],j,tilt[n[z]],travel[n[z]],height[n[z]])
    return np.r_[W[z]*(a-u[z]),W[z]*(b-v[z]),(j-2360.)/17.]
   f=least_squares(cost,[f],loss='cauchy',f_scale=1.,bounds=([1500.],[3200.]),max_nfev=7).x[0]
  den=1.-travel[n]*k
  y2=y+height[n]*k
  r=den-y2*tilt[n]/(f*f)
  a=x*np.sqrt(1.+(tilt[n]/f)**2)/r
  b=(y2+den*tilt[n])/r
  ex=u-a;ey=v-b
  sq=ex*ex+ey*ey
  weight=W/np.sqrt(1.+sq/(1.25 if iteration>2 else 4.))
  # Robust angular motion. Fix the vertical origin of the neutral pose.
  step=avg(ey,n,weight)
  tilt[10:]+=np.clip(step[10:],-1.2,1.2)*.88
  tilt[REF-START]=0.
  # Separate distant plate drift from actual parallax by estimating the
  # toe of the dolly and the lift of the camera, with two weak pose priors.
  dx=a*k/r;dy=(b-tilt[n])*k/r
  tt=np.bincount(n,weights=weight*(dx*dx+dy*dy))
  bt=np.bincount(n,weights=weight*(ex*dx+ey*dy))
  prior_s=1.-np.sqrt(1.+(tilt/f)**2)/scale
  tstep=(bt+1.9e6*(prior_s-travel))/(tt+1.9e6)
  travel+=.55*np.clip(tstep,-.009,.009)
  travel[REF-START]=0.
  # Inverse projection using a two-dimensional weighted normal equation.
  ax=a*(travel[n]+height[n]*tilt[n]/(f*f))/r
  ay=(height[n]+(b-tilt[n])*travel[n]+b*height[n]*tilt[n]/(f*f))/r
  kk=np.bincount(idx,weights=weight*(ax*ax+ay*ay))
  bk=np.bincount(idx,weights=weight*(ax*ex+ay*ey))
  K=np.clip(K+.77*(bk+1400.*(prior-K))/(kk+1400.),.024,.47)
  if iteration%2==0:print(iteration,len(pts),round(f,2),np.percentile(np.sqrt(sq),[25,50,90]).round(4),flush=True)
  stats=[]
  for j in range(len(tilt)):
   i=np.searchsorted(n,[j,j+1])
   d=np.sqrt(sq[i[0]:i[1]])
   stats.append([START+j,tilt[j],travel[j],height[j],f,len(d),np.median(d) if len(d) else 0.,np.percentile(d,90) if len(d) else 0.])
 grid=np.column_stack([pts+[px,py],K,kk,prior])
 np.savetxt(S/'inverse.csv',grid,fmt='%.7f',delimiter=',')
 np.savetxt(S/'bundle.csv',stats,fmt='%.8f',delimiter=',')
 for j,(name,_) in enumerate(PARTS):
  a=K[(prior==k0[j])&(kk>16000.)]
  if len(a):print(name,len(a),np.percentile(a,[10,25,50,75,90]).round(4))
if __name__=='__main__':solve()
