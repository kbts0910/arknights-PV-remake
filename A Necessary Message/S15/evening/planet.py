"""Solar limb fit. The bottom edge is obscured by a separate ridge.
Solve the exposed circular arc on the upper hemisphere in green light.
"""
from wood import *
from scipy.signal import savgol_filter
PLANET=D/'sun'
PLANET.mkdir(exist_ok=True)
def initial(n):
 p=[5377,5408,5453,5495,5516,5552,5574,5610]
 return 1491.,np.interp(n,p,[623.,628.,635.,641.5,646.,656.,663.,675.]),np.interp(n,p,[64.,64.,61.,58.,55.,52.,49.,45.])
def box(n):
 return take(n,(1340,470,1656,724)).astype('float32')
def measure(n):
 x,y,r=initial(n)
 image=box(n)
 im=c.GaussianBlur(c.morphologyEx(image[:,:,1],c.MORPH_CLOSE,np.ones((7,7),'uint8')),(5,5),1.24)
 a=np.linspace(-.067,np.pi+.103,215,dtype='float32')
 u,v=np.cos(a),-np.sin(a)
 d=np.linspace(24.,114.,181,dtype='float32')
 rx=1491.-1340.+u[:,None]*d[None,:]
 ry=float(y-470.)+v[:,None]*d[None,:]
 rays=remap(im,rx,ry)
 deriv=rays[:,:-12]-rays[:,12:]
 dist=d[6:-6][None,:]
 # Reject the lobe from the large reflection at the lens and falling ash.
 good=fade(abs(dist-r),25.,14.)*np.maximum(deriv,0.)
 vote=good**2.0
 width=vote.sum(1)
 pos=(vote*dist).sum(1)/np.maximum(width,.008)
 mass=unit(width/np.maximum(np.median(width)*.86,1.8))
 def residual(t):
  dx,dy,size=t
  return (np.hypot(pos*u-dx,pos*v-dy)-size)*mass
 fit=least_squares(residual,[0.,0.,r],loss='cauchy',f_scale=1.18,bounds=([-6.,-14.,r-12.],[6.,14.,r+12.]))
 dx,dy,size=fit.x
 p=(np.abs(residual(fit.x))<3.)&(mass>.5)
 return [n,x+dx,y+dy,size,np.median(abs(residual(fit.x)[p])) if p.sum() else 20,np.median(width),p.sum()]
def solve():
 data=np.array([measure(n) for n in range(5381,5608,3)])
 np.savetxt(R/'limb.csv',data,delimiter=',',fmt='%.6f')
 for a in data[::3]:print(np.round(a,3))
 times=data[:,0]
 p=[]
 for i in [1,2,3]:
  v=data[:,i].copy()
  base=np.array([initial(n)[i-1] for n in times])
  valid=(abs(v-base)<10.)&(data[:,4]<2.25)&(data[:,6]>75.)
  err=v-base
  interp=np.interp(times,times[valid],err[valid])
  robust=gaussian_filter1d(interp,2.92)
  err=np.clip(err-robust,-1.2,1.2)+robust
  smooth=savgol_filter(err,13 if i>1 else 19,2)
  one=np.interp(np.arange(SCENERY,5619),times,smooth)
  p.append(np.array([initial(n)[i-1] for n in range(SCENERY,5619)])+one)
 np.savetxt(D/'orbit.csv',np.column_stack([np.arange(SCENERY,5619),*p]),fmt='%.6f',delimiter=',',header='frame,u,v,radius')
@functools.lru_cache(1)
def orbit():return np.loadtxt(D/'orbit.csv',delimiter=',')
def position(n):return orbit()[max(0,min(n,5618)-SCENERY),1:]
if __name__=='__main__':solve()
