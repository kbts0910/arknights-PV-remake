"""Radial projection of each paint plane. Image origin is the HD title-safe centre.
Depth k below is motor displacement per 10k exposures divided by lens depth.
"""
from align import *
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
SITES={
 'NorthernCap': [560,565,508,639,581,708,738,763],
 'WestRidge': [460,428,226,336,192,395,111,617,314],
 'EastRidge': [1837,1760,1800,1810,1716,1679,1730],
 'LowPass': [1050,906,848,1079,891,727,905,1151,1193,1260,1170],
 'Alder': [356,370,497,520],
 'AlderMid': [825,780],
 'AlderEast': [1380,1389,1416,1364],
 'BareTree': [990,1022,1005,981,971,963,977],
 'WestGraves': [290,249,336,133,556],
 'CentralGraves': [718,748,850,694],
 'EastGraves': [1188,1241,1264,1324,1490,1516],
 'FarGraves': [1632,1702,1835,1664]}
CX=960.;CY=540.
def radial(n,k):
 return 1./(1.+(n-REF)*k*1.e-4)
def project(n,k,x,y):
 s=radial(n,k)
 return (x-CX)*s+CX,(y-CY)*s+CY
def anchor(n,k,x,y,opacity=1.):
 u,v=project(n,k,x,y)
 return [n,u,v,radial(n,k),opacity,0.]
def recover(n,k,x,y):
 s=1./radial(n,k)
 return (x-CX)*s+CX,(y-CY)*s+CY
def position(n,key,x,y):
 return project(n,camera()[key],x,y)
@functools.lru_cache(1)
def camera():return json.loads((D/'dolly.json').read_text(encoding='utf8'))
def fit_group(samples,keys,minimum=.345):
 n,x,y,sx,sy,quality,stroke=samples.T
 ok=(np.isin(x,keys))&(quality>=minimum)&(n<5590)&(n!=REF)
 u,v=n[ok],quality[ok]
 x,y=x[ok],y[ok];sx=sx[ok];sy=sy[ok]
 if len(u)==0:return 0.
 a=(sx*(x-CX)+sy*(y-CY))/((x-CX)**2+(y-CY)**2)
 scale=1.+a
 k0=np.median((1./scale-1.)*1.e4/(u-REF))
 def objective(p):
  q=radial(u,p[0])-1.
  d=np.hypot(q*(x-CX)-sx,q*(y-CY)-sy)
  return d*unit((v-.2)*2.2)
 k=[k0]
 for f in [1.9,.65,.26]:
  k=least_squares(objective,k,loss='cauchy',f_scale=f).x
 dist=objective(k)
 keep=dist<1.
 print(keys[:2],len(u),round(k[0],5),np.percentile(dist,[50,75,90]).round(3),keep.sum())
 return round(float(k[0]),7)
def solve():
 m=np.loadtxt(R/'measure.csv',delimiter=',')
 params={}
 for key,points in SITES.items():params[key]=fit_group(m,points)
 for p in ['WestGraves','CentralGraves','EastGraves','FarGraves']:
  for x in SITES[p]:
   params['Grave'+str(x)]=fit_group(m[m[:,2]>800],[x],.56)
 (D/'dolly.json').write_text(json.dumps(params,indent=2),encoding='utf8')
def meter():
 samples=[]
 for n in range(SCENERY,LAST+1):
  q=take(n,(60,293,758,748))
  a=q[38:163,15:174].mean((0,1))
  b=q[130:244,319:645].mean((0,1))
  d=q[309:440,16:258].mean((0,1))
  bright=take(n,(1440,595,1550,674)).max((0,1))
  samples.append([n,*a,*b,*d,*bright])
 np.savetxt(R/'values.csv',samples,delimiter=',',fmt='%.5f')
 for i in list(range(0,218,12))+list(range(220,248,3)):
  print(np.round(samples[i]).astype(int))
if __name__=='__main__':solve();meter()
