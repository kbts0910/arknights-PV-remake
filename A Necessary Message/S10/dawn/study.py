"""Photographic study of birds over a setting sun. Coordinates refer to a 1920x816 gate."""
from Studio.source import *
from Studio.layers import Stack,Scene,draw,over,state
from functools import lru_cache
import math,json
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
D=ROOT/'S10/dawn'
Q=D/'study'
Q.mkdir(exist_ok=True,parents=True)
@lru_cache(1)
def film():return footage(3667,3913,(0,-124,1920,816))
def frame(n):return film()[n-3667]
def ease(x,a,b):
 q=unit((x-a)/(b-a));return q*q*(3.-2.*q)
def knots(n,table):return np.interp(n,*np.array(table).T)
def at(n,table):return PchipInterpolator(*np.array(table).T)(n)
def ceil(n):return int(np.ceil(n))
def samples():
 for n,q in grab([3668,3686,3689,3690,3692,3695,3699,3704,3708,3710,3711,3712,3716,3725,3748,3773,3801,3822,3839,3857,3885,3890,3894,3901,3907,3911],False):
  im=q[132:948];save(Q/f'original_{n}.jpg',im)
  if n in (3668,3695,3712,3839,3911):
   print(n,q[np.array([0,110,126,131,132,134,211,501,776,944,947,948,971,1079]),240].tolist(),flush=True)
def cadence():
 rows=[]
 for n in range(3684,3912):
  a=frame(n-1);b=frame(n)
  v=c.absdiff(a,b)
  gray=c.cvtColor(a,c.COLOR_BGR2GRAY)
  yy,xx=np.where((gray>195)&(gray<246))
  center=gray[80:-80,460:-460]
  d=c.absdiff(c.resize(a,(240,102),interpolation=c.INTER_AREA),c.resize(b,(240,102),interpolation=c.INTER_AREA))
  lum=c.cvtColor(b,c.COLOR_BGR2GRAY)
  rows.append([n,v.mean(),d.mean(),np.mean(v>5.),np.mean(v>18.),lum.mean(),lum.std(),np.mean(gray>238)])
 np.savetxt(Q/'cadence.csv',rows,delimiter=',',fmt='%.5f')
 a=np.array(rows)
 print('small changes',a[a[:,2].argsort()[:21],:4].round(3),flush=True)
if __name__=='__main__':samples();cadence()
