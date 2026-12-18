"""Orthographic analytic rasterisation of the continuous strip surfaces.
Sample the material in (unrolled station, transverse fraction) coordinates."""
from .pigments import *
from Studio.layers import draw,over
ORDER={'High_Fly':282,'Lanyard':284,'Low_Fly':287,'Gather':288,
       'Pendant':283,'Bottom_Loop':289,'Wisp':285}
def boundary(name,n):
 ax,u=layout(name)
 z=uv(name,n)
 z[:,:,1]-=float(offset(n))
 use=(np.max(z[:,:,1],1)>-8.)&(np.min(z[:,:,1],1)<823.)
 if not np.any(use):return None
 p=z[use]
 x,y=np.maximum(np.floor(p.min((0,1))).astype(int)-7,0)
 end,tail=np.minimum(np.ceil(p.max((0,1))).astype(int)+8,[1920,816])
 if x+1>end or y+1>tail:return None
 return int(x),int(y),int(end-x),int(tail-y)
def plane(n,name,rough=False):
 rect=boundary(name,n)
 if rect is None:return None
 x,y,w,h=rect
 ax,u=layout(name)
 v=axis_values(name,n)
 base=float(offset(n))
 b,a=np.indices((h,w),'float32')
 a+=x;b+=y+base
 if ax=='x':s,e=a,b
 elif ax=='y':s,e=b,a
 else:s,e=.5*(a+b),.5*(a-b)
 # Lookup the two boundary curves and correct their antialiasing for local slope.
 length=max(1,int(np.ceil(u[-1]-u[0]))+1)
 g=np.linspace(u[0],u[-1],length,endpoint=True)
 q=PchipInterpolator(u,v,axis=0)(g).astype('float32')
 slope=np.sqrt(1.+np.gradient(q,axis=0)**2)
 state=np.hstack([q,slope]).astype('float32')
 k=(s-u[0].item())/(u[-1]-u[0]).item()
 sk=k*(length-1)
 H=c.remap(state[None,:,:],sk,np.zeros_like(sk),c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 top,bot,g0,g1=c.split(H)
 m=1.414 if ax=='u' else 1.
 dist=np.minimum((e-top)/g0,(bot-e)/g1)*m
 a0=unit(.5+dist*.76)
 a0*=unit(sk*m+1.2)*unit((length-sk)*m+.2)
 if a0.max()<.001:return None
 if rough:
  B=np.zeros((h,w,3),np.uint8)
  B[:]=[66,89,224]
 else:
  tex=dyer(name,n)
  iy=unit((e-top)/np.maximum(.7,bot-top))*(tex.shape[0]-1)
  ix=unit(k)*(tex.shape[1]-1)
  B=c.remap(tex,ix,iy,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
  # The return faces are dark, with a bright burnished edge at the turns.
  curl=unit((12.-dist)/12.)**1.6
  bend=unit(1.-(bot-top)/(g0+g1)*(.026 if ax=='u' else .019))
  fire=(3.9*curl+2.7*bend*curl)*np.cos(iy*.018+ix*.042)
  B=u8(B.astype('float32')+fire[:,:,None]*np.array([.76,1.34,1.]))
 A=u8(c.GaussianBlur(a0,(3,3),.49)*255.)
 # Small topological patches cover the turned ends of the seven strips.
 yy,xx=np.where(A>0)
 if not len(xx):return None
 l,r=int(xx.min()),int(xx.max()+1)
 t,d=int(yy.min()),int(yy.max()+1)
 q=np.dstack([B[t:d,l:r],A[t:d,l:r]])
 q[q[:,:,3]==0]=0
 return q,x+l,y+t
def blank(n,rough=False):
 base=paper().copy()
 for name in sorted(ORDER,key=ORDER.get):
  p=plane(n,name,rough)
  if p is None:continue
  q,x,y=p;h,w=q.shape[:2]
  over(base[y:y+h,x:x+w],q)
 return base
def proof(F):
 for n in F:
  im=blank(n)
  save(Q/f'colour_{n}.jpg',np.vstack((src(n),im)))
  print(n,'done',flush=True)
def bake():
 s=Stack(BANK,2683,2875)
 for n in range(2683,2876):
  if step(n)==step(n-1):continue
  for name in STATIONS:
   result=plane(n,name)
   if result is None:continue
   q,x,y=result
   s.still(name+'_'+str(n),q,ORDER[name],n,n+int(step(n)==step(n+1)),x=x,y=y)
  if n%7==0:print(n,'ribbons',len(s.layers),flush=True)
 s.dump()
if __name__=='__main__':
 if len(sys.argv)>1:proof(list(map(int,sys.argv[1:])))
 else:bake()
