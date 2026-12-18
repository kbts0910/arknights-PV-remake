"""Measured colour response and edge luminance over the vertical camera move."""
from rail import *
LITS=[3549,3551,3554,3558,3562,3568,3573,3578,3583,3586,3587,3588,3591,3598,3606,3612,3618,3625,3632,3635,3637,3639,3641,3643,3645,3646,3647,3648,3649,3650,3651,3652,3653,3654,3655,3656,3657,3658,3659,3660,3661]
def crease(x,v):return np.maximum(0.,x-v)
def basis(colors):
 b,g,r=colors.astype(U).T/255.
 y=.19*b+.61*g+.2*r
 return np.column_stack([np.ones_like(b),b,g,r,*[crease(y,t) for t in (.07,.18,.33,.55,.78,.9)],(r-b)*y,(g-b)*y])
def fitcurve(p,q):
 if len(p)<500:raise ValueError(len(p))
 a=basis(p).astype(np.float64);b=q.astype(np.float64)
 size=a.shape[1]
 eye=np.eye(size)*.005
 coef=np.zeros((size,3))
 weights=np.ones(len(a))
 for i in range(4):
  lhs=a.T@(a*weights[:,None])+eye
  rhs=a.T@(b*weights[:,None])
  coef=np.linalg.solve(lhs,rhs)
  residual=np.mean(np.abs(b-a@coef),axis=1)
  weights=1./(1.+np.square(residual/(21.-i*5.)))
 return coef,residual
def fitting(master,n,v):
 y,x=np.mgrid[149:936:5,197:1670:5].astype(U)
 m=camera(n)
 u=x*m[0,0]+m[0,2];w=y*m[1,1]+m[1,2]
 p=master[y.astype(int),x.astype(int)]
 q=cv.remap(v,U(u),U(w),cv.INTER_LINEAR)
 valid=(w>142)&(w<933)&(x<1288)&(u>378)&(u<1532)
 b,g,r=cv.split(q.astype(U))
 if n<3588:
  valid&=~((r-b>58.)&(g-b>10.)&(w>501.))
 if n==N0:
  coef=np.zeros((12,3));coef[1:4]=np.eye(3)*255.
  diff=np.zeros(100)
 else:coef,diff=fitcurve(p[valid],q[valid])
 test=basis(U([[i]*3 for i in (18.,68.,115.,185.,234.)]))@coef
 return coef,[np.mean(diff),*np.percentile(diff,[50,80,95]),*test.flatten()]
def measure(a,b):
 ref=frame(N0);data={};rows=[];edge=[]
 for n,v in grab(samples(range(a,b+1))):
  coef,readings=fitting(ref,n,v)
  if n%8==0 or n in (3549,3588,3618,3646,3650,3656):
   print(n,'MAE',np.round(readings[:4],2),'greys',np.round(readings[4:7]),np.round(readings[-3:]),flush=True)
  rows.append([n,*readings])
  data[str(n)]=coef
  g=np.mean(v[[130,131,948,949]],axis=1)
  edge.append([n,*g.flatten()])
 np.savez_compressed(str(QA/('curves%d.npz'%a)),**data)
 np.savetxt(str(QA/('grade%d.csv'%a)),rows,fmt='%.6f',delimiter=',')
 np.savetxt(str(QA/('rim%d.csv'%a)),edge,fmt='%.6f',delimiter=',')
@lru_cache(1)
def curvebank():
 out={}
 for n in (3549,3605):
  d=np.load(str(QA/('curves%d.npz'%n)))
  out.update({int(k):U(d[k]) for k in d.files})
 return out
def curve(n):return curvebank()[min(3661,freeze(n))]
def apply(im,coef):
 h,w=im.shape[:2];q=np.empty((h,w,3),np.uint8)
 for i in range(0,h,160):
  p=im[i:i+160]
  q[i:i+160]=u8(basis(p.reshape(-1,3))@coef).reshape(p.shape)
 return q
@lru_cache(128)
def inverse(n):
 if n==N0:return curve(N0)
 rng=np.random.default_rng(4159)
 px=clip(rng.uniform(size=(9000,1))+rng.normal(size=(9000,3))*.087)*255.
 cy=basis(px)@curve(n)
 coef,_=fitcurve(cy,px)
 return U(coef)
def raw(im,n):return im if n==N0 else apply(im,inverse(n))
def corrected(im,n):return im if n==N0 else apply(im,curve(n))
def reports():
 data=np.vstack([np.loadtxt(str(QA/('grade%d.csv'%k)),delimiter=',') for k in (3549,3605)])
 for n,*x in data:
  if int(n)%5==0 or n in LITS:
   print(int(n),*np.round(x[:4],2),np.round(x[4:7]).astype(int),np.round(x[-3:]).astype(int))
if __name__=='__main__':
 if len(sys.argv)>1:measure(int(sys.argv[1]),int(sys.argv[2]))
 else:reports()
