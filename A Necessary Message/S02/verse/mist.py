"""Crumpled paper texture on the dark card, three banks of moving steam, and ink which disintegrates at the cuff."""
from .paint import *
from .fire import noisy
def crease(s):
 # A few distinct wash drawings, cross-dissolved under the ribbon.
 x0=349; y0=1450
 box=(x0,y0,1920,2297)
 x,y=coords(box)
 upper=np.interp(x,[372,490,673,886,1042,1281,1538,1786,1920],[2083,1940,1770,1622,1513,1589,1640,1710,1731]).astype('float32')
 lower=np.interp(x,[350,712,1011,1350,1669,1920],[2336,2290,2225,2083,1968,1850]).astype('float32')
 gate=ease(y,upper-25,upper+81)*ease(y,lower+30,lower-86)
 cycles=[1010,1012,1014,1016,1017]
 for j,n in enumerate(cycles):
  sm=screen(n)
  raw=scan()[n-740]
  grey=c.cvtColor(raw,c.COLOR_BGR2GRAY)
  tissue=(flags(raw)<22).astype(np.uint8)
  blurry=c.GaussianBlur(grey,(0,0),.65).astype('float32')
  tissue[:,:x0]=0
  tissue[:211,1642:]=0
  if n==1017:tissue[320:485,:740]=0
  tissue=c.erode(tissue,np.ones((7,7),'uint8'))
  ink=c.GaussianBlur(blurry*tissue,(0,0),19.)/np.maximum(.002,c.GaussianBlur(tissue.astype(np.float32),(0,0),19.))
  d=(blurry-ink)*tissue
  grain=c.copyMakeBorder(d,182,190,0,0,c.BORDER_REFLECT_101)[182+y0-sm:182+y0-sm+847,x0:]
  contrast=.0092+(.005 if n<1014 else .0)
  op=unit(abs(grain)*contrast)*gate
  light=u8(np.where(grain>0.,228.,2.))
  asset=np.dstack((light,light,light,u8(255*op)))
  keys=[]
  for i in range(1001,1069):
   u=i if tick[i]!=tick[i-1] else i-1
   amp=envelope([(1001,0),(1008,.37),(1013,.97),(1018,1.),(1025,.73),(1034,.18),(1045,.055),(1060,.15),(1068,0)],u)
   phase=(u-1010)*.50 if i<=1016 else 4.+(u-1017)*.353
   dt=abs((phase-j+2.5)%5-2.5)
   k=unit(1.-dt)
   keys.append([i,x0,y0-screen(i),1,k*amp,0])
  s.track('V_crease_'+str(n),asset,5.31,keys)
def cloud(size,seed,tint):
 h,w=size
 r=np.random.default_rng(seed)
 x,y=np.meshgrid(np.linspace(-1,1,w,dtype=np.float32),np.linspace(-1,1,h,dtype=np.float32))
 tex=np.zeros_like(x);haze=tex.copy()
 for g,f in [(90,.7),(53,.6),(27,.34),(19,.24),(9,.18),(4,.09),(2,.047),(1,.09)]:
  low=r.standard_normal((max(2,h//g),max(2,w//g)),dtype=np.float32)
  plane=c.resize(low,(w,h),interpolation=c.INTER_CUBIC)
  tex+=f*plane
  if g>6:haze+=f*plane
 rim=unit((1.-x**2-y**2)*1.83)
 a=unit(tex*.54+.26)*rim*ease(1.-abs(x),0,.16)*ease(1.-abs(y),0,.12)
 paint=u8(tint+12*haze+27*(tex-haze))
 return np.dstack((paint,paint,paint,u8(255*a)))
def clouds(s):
 # x/y are in the same scroll-space as the five ink cards.
 specs=[
 (845,895,604,424,982,819,249,.31,15,-4.35,-2.,4.3),
 (849,911,551,328,1260,953,248,.21,16,2.25,-2.6,4.3),
 (864,953,628,343,1166,1046,240,.23,171,1.6,-3.17,4.3),
 (880,1001,650,539,1596,1000,249,.39,17,1.,-1.1,4.3),
 (943,986,431,327,202,1668,238,.47,18,-1.4,1.15,4.65),
 (995,1045,807,286,703,1477,236,.38,21,-6.8,1.43,4.61),
 (1040,1108,694,357,440,2202,245,.39,22,4.1,-1.03,5.39),
 (1052,1111,433,380,927,2299,242,.62,23,1.76,-2.48,6.48),
 (1076,1113,420,365,1518,2304,243,.75,24,1.84,-2.58,6.55),
 (1078,1113,321,349,1170,2678,227,.72,25,-2.7,-1.82,7.7),
 (1080,1113,328,368,866,2769,245,.93,28,-2.1,-3.22,7.71),
 (1088,1113,252,461,777,2750,231,.84,33,2.6,-2.94,7.75)]
 for start,last,w,h,x,y,b,p,seed,vx,vy,z in specs:
  art=cloud((h,w),seed,b)
  keys=[]
  for n in range(start,last+1):
   t=step(n)-step(start)
   age=unit(t/max(1,step(last)-step(start)))
   size=.76+.38*age
   a=p*ease(age,0,.25)*ease(age,1.0,.70)
   if seed>=24:a=p*ease(age,0,.57)
   keys.append([n,x-size*w/2+t*vx,y-screen(n)-size*h/2+t*vy,size,a,0])
  s.track('V_smoke_%03d'%seed,art,z,keys)
def compose():
 s=Stack(D,845,1113)
 crease(s);clouds(s)
 s.dump('mist.json')
if __name__=='__main__':compose()
