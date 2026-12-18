"""Common camera, alignment and plate conventions for the 1920 x 1080 portrait."""
from source import *
from measure import REF,SPAN,HOLD
from functools import lru_cache
import json
ORIGIN=(-96,64)
CW,CH=2112,1024
PLANE=(CW,CH)
X,Y=np.meshgrid(np.arange(CW,dtype=U)+ORIGIN[0],np.arange(CH,dtype=U)+ORIGIN[1])
def u8(a):return np.rint(np.clip(a,0,255)).astype('uint8')
def clip(v):return np.clip(v,0.,1.)
def fade(v,a,b):
 t=clip((v-a)/(b-a))
 return t*t*(3-2*t)
def blur(a,r):
 return a if r<.25 else cv.GaussianBlur(a,(0,0),r)
def up(a,size=SIZE):return cv.resize(a,size,interpolation=cv.INTER_CUBIC)
def area(a,size):return cv.resize(a,size,interpolation=cv.INTER_AREA)
def warp(a,m,wh,inv=False,interp=cv.INTER_LINEAR,border=cv.BORDER_CONSTANT):
 return cv.warpAffine(a,m,wh,flags=(cv.WARP_INVERSE_MAP if inv else 0)|interp,borderMode=border)
def to_plane(x,y):return x-ORIGIN[0],y-ORIGIN[1]
def region(l,t,r,b):
 return np.s_[t-ORIGIN[1]:b-ORIGIN[1],l-ORIGIN[0]:r-ORIGIN[0]]
def canon(v):return v[region(0,80,1920,1040)]
@lru_cache(1)
def registration():
 a=np.loadtxt(str(QA/'camera.csv'),delimiter=',')
 c={}
 for row in a:
  n=int(row[0]);d=n-REF+sum(n<k<=REF for k in HOLD)-sum(REF<k<=n for k in HOLD)
  # The unshaken multiplier advances by the same increment for each unique exposure.
  s=1.-.000953*d
  x,y=row[3:5]
  if n<=1332:
   s,x,y={1327:(1.07868,1009.8,498.6),1328:(1.07771,996.,502.55),
          1329:(1.07675,990.9,501.47),1330:(1.0758,987.64,500.81),
          1331:(1.07482,984.91,499.98),1332:(1.07385,982.79,499.25)}[n]
  else:s=s*.84+row[1]*.16
  c[n]=(float(s),float(x),float(y))
 for n in HOLD:c[n]=c[n-1]
 return c
def matrix(n,offset=(0,0),origin=(0.,0.)):
 s,x,y=registration()[n]
 return U([[s,0,x+s*(offset[0]-960)+origin[0]],[0,s,y+s*(offset[1]-490)+origin[1]]])
def align(v,n,interp=cv.INTER_LANCZOS4):
 return warp(v,matrix(n,ORIGIN),PLANE,True,interp)
def project(v,n,interp=cv.INTER_LINEAR):
 return warp(v,matrix(n,ORIGIN),SIZE,False,interp)
def active(n):
 return 132,948
def trusted(n,overlays=True):
 # Omit the two large titles, fine captions and the glow outside the source aperture.
 keep=np.zeros((H,W),np.uint8)
 keep[134:946,2:1918]=255
 if overlays:
  if 1333<=n<=1409 or n>=1426:keep[405:684,:778]=0
  if 1354<=n<=1409 or n>=1431:keep[405:684,1087:]=0
  keep[465:575,:417]=0
  keep[500:575,1460:]=0
 return keep
def put(path,im):
 path=Path(path)
 path.parent.mkdir(exist_ok=True,parents=True)
 assert cv.imwrite(str(path),im,[cv.IMWRITE_PNG_COMPRESSION,3])
def load(name,mode=cv.IMREAD_UNCHANGED):
 im=cv.imread(str(QA/name),mode)
 assert im is not None,'missing '+name
 return im
def shadow_luma(y):return cv.cvtColor(y,cv.COLOR_BGR2GRAY)
def dotfield(rng,shape,pitch):
 w,h=shape
 if np.isscalar(pitch):pitch=pitch,pitch
 return up(rng.standard_normal((max(int(h/pitch[1]),2),max(int(w/pitch[0]),2)),dtype=U),(w,h))
