import sys,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent),str(D.parents[1]/'.tools')]
from scan import *
from scipy.optimize import least_squares
def fade(t):return max(.06,min(1,(t-57)/43))
frames={}
for n,im in readframes(65,222):
 frames[n]=c.convertScaleAbs(im,alpha=1/fade(n))
def gray(f):return c.cvtColor(f,c.COLOR_BGR2GRAY)
def initial(n):
 return np.interp(n,[56,75,100,120,142,170,193,213,222], [[151,85,0,-75,-150,-260,-352,-436,-471],[-42,-21,0,19,43,74,103,128,141],[.922,.946,1,1.035,1.072,1.128,1.18,1.21,1.23]][0])
def rough(n):
 return [initial(n),1.06*(n-100),1+.0018*(n-100)]
def clear(n):
 im=frames[n].copy()
 # Replace sky above the slope, including all moving elements, with clean paper.
 yy,xx=np.mgrid[0:560,0:1920]
 paper=c.copyMakeBorder(frames[100][:110,1360:1590],0,450,0,1690,c.BORDER_REFLECT_101)
 m=np.clip((xx-1440+2.25*(n-100))/62,0,1)*np.clip((225+.42*(xx-1510)+1.43*(n-100)-yy)/44,0,1)
 im=(im*(1-m[:,:,None])+paper*m[:,:,None]).astype(np.uint8)
 m=np.zeros((560,1920),np.uint8)
 if n>70:m[230:339,862:1058]=255
 im=c.inpaint(im,m,6,c.INPAINT_NS)
 return im
Y,X=np.mgrid[-170:690,-210:2250].astype('float32')
def field(param):
 canvas=np.zeros((*X.shape,3),np.float32)+224
 for n in [210,165,77,100]:
  dx,dy,s=param[n]
  x,y=X*s+dx,Y*s+dy
  tex=c.remap(clear(n),x.astype(np.float32),y.astype(np.float32),c.INTER_CUBIC,borderMode=c.BORDER_REFLECT)
  edge=np.minimum.reduce([x,y,1919-x,559-y])
  m=np.clip((edge+3)/30,0,1)[:,:,None]
  canvas=(1-m)*canvas+m*tex
 return np.clip(canvas,0,255).astype('uint8')
def small(f):return c.resize(gray(f),(240,70),interpolation=c.INTER_AREA).astype('float32')
def solve(tex,ns):
 tex=c.resize(gray(tex),(308,108),interpolation=c.INTER_AREA).astype(float)
 from scipy.ndimage import map_coordinates
 yy,xx=np.mgrid[0:70,0:240].astype(float)
 sel=((xx<165)|(yy>46))&~((xx>104)&(xx<134)&(yy>26)&(yy<44))
 yy,xx=yy[sel],xx[sel]
 from scipy.ndimage import gaussian_filter
 tex=gaussian_filter(tex,1)
 result={}
 for n in ns:
  img=gaussian_filter(small(frames[n]),1)[sel]
  dx,dy,s=rough(n)
  glow=np.exp(-((xx-119)**2/1320+(yy-34)**2/495))
  def err(p):
   tx,ty,z,a=p
   g=map_coordinates(tex,[(yy-ty)/z+170/8,(xx-tx)/z+210/8],order=1,mode='nearest')
   return np.r_[g+(255-g)*glow*a-img,14*(tx-dx/8),17*(ty-dy/8),1300*(z-s)]
  r=least_squares(err,[dx/8,dy/8,s,max(0,min(.7,(n-100)/90))],max_nfev=13,loss='soft_l1',f_scale=10,bounds=([-120,-22,.77,-.08],[50,32,1.4,.95]))
  tx,ty,z,a=r.x
  result[n]=[round(tx*8,3),round(ty*8,3),round(z,5),round(a,4)]
 return result
tex=field({i:rough(i) for i in [77,100,165,210]})
fit=solve(tex,sorted(set(list(range(65,222,3))+[77,100,165,210,217,219,220,221])))
print(list(fit.items())[::4],flush=True)
(D/'fit.json').write_text(json.dumps(fit))
tex=field({n:v[:3] for n,v in fit.items()})
c.imwrite(str(D/'ridge.png'),c.cvtColor(tex,c.COLOR_BGR2BGRA))
c.imwrite(str(D/'check.jpg'),c.resize(tex,(1100,385)))

