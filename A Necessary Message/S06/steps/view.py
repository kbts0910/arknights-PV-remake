"""A perspective camera, a rigid last and a flexible ankle. All angles in degrees."""
from .last import *
from numba import njit
F=2520.
CX=960.;CY=398.
level=np.arctan(.315)
C,S=np.cos(level),np.sin(level)
def rot(deg):
 p=np.deg2rad(deg);return np.sin(p),np.cos(p)
def rotY(p,angle):
 s,t=rot(angle);x,y,z=p.T
 return np.column_stack((x*t+z*s,y,z*t-x*s))
def rotZ(p,angle):
 s,t=rot(angle);x,y,z=p.T
 return np.column_stack((x*t+y*s,y*t-x*s,z))
def rotX(p,angle):
 s,t=rot(angle);x,y,z=p.T
 return np.column_stack((x,y*t+z*s,z*t-y*s))
def basepose(u,v,s):
 # Given an image coordinate and the reciprocal depth in px/mm, find camera-space origin.
 x=(u-CX)/s; d=F/s; h=(v-CY)/s
 return np.array([x,C*d-S*h,-(C*h+S*d)])
def project(p):
 x,y,z=p.T
 d=C*y-S*z
 return np.column_stack((CX+F*x/d,CY-F*(S*y+C*z)/d,d))
def deform(m,p):
 # x,y apparent tip of heel, angular opening of the ankle, local rotation about +Y.
 x,y,mag,roll,yaw,bend,sway,turn=p[:8]
 boot=m.P
 if len(p)>8:
  boot=m.P*np.array([p[8],1.,p[9]])
 pivot=np.array([0.,14.,110.])
 # Flex the rocker at the ball; this locks the front of the sole during toe-off.
 if roll>6:
  flex=min((roll-6.)*.56,23.)
  v=unit((boot[:,1]-108.)/16.)*unit((102.-boot[:,2])/47.)
  line=np.array([0.,120.,12.])
  boot=boot+v[:,None]*(rotX(boot-line,-flex)+line-boot)
 heel=rotY(rotX(boot,roll),turn)
 ankle=rotY(rotX(pivot[None],roll),turn)
 leg=rotY(rotX(boot-pivot,bend),sway)+ankle
 whole=heel+(leg-heel)*m.W[:,None]
 # Compression of the soft top at maximum ankle flex.
 compress=unit((roll-3.)/22.)*unit((54.-roll)/13.)
 crease=unit((boot[:,2]-161.)/120.)*compress
 whole[:,2]-=crease*12.5
 return rotZ(whole,yaw)+basepose(x,y,mag)
def pose(m,p):
 return project(deform(m,p))
@njit(cache=True,nogil=True)
def raster(V,C,T,x0,y0,scale,w,h):
 rgba=np.zeros((h,w,4),np.uint8)
 zbuffer=np.full((h,w),1.e6,np.float32)
 for idx in range(len(T)):
  i,j,k=T[idx]
  ax=(V[i,0]-x0)*scale;ay=(V[i,1]-y0)*scale
  bx=(V[j,0]-x0)*scale;by=(V[j,1]-y0)*scale
  cx=(V[k,0]-x0)*scale;cy=(V[k,1]-y0)*scale
  q=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
  if abs(q)<1.e-9:continue
  left=max(0,int(math.floor(min(ax,bx,cx))));right=min(w-1,int(math.ceil(max(ax,bx,cx))))
  top=max(0,int(math.floor(min(ay,by,cy))));bottom=min(h-1,int(math.ceil(max(ay,by,cy))))
  if top>bottom or left>right:continue
  for y in range(top,bottom+1):
   for x in range(left,right+1):
    a=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/q
    if a<-.00001:continue
    b=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/q
    d=1.-a-b
    if b<-.00001 or d<-.00001:continue
    depth=V[i,2]*a+V[j,2]*b+V[k,2]*d
    if depth<zbuffer[y,x]:
     zbuffer[y,x]=depth
     for l in range(3):
      rgba[y,x,l]=min(255,max(0,int(C[i,l]*a+C[j,l]*b+C[k,l]*d+.5)))
     rgba[y,x,3]=255
 return rgba,zbuffer
def cast(m,p,multi=1,crop=None):
 pts=pose(m,p)
 if crop is None:
  lo=np.maximum([0,0],np.floor(pts[:,:2].min(0)).astype(int)-20)
  hi=np.minimum([1920,816],np.ceil(pts[:,:2].max(0)).astype(int)+20)
  crop=(*lo,*(hi-lo))
 x,y,w,h=crop
 im,depth=raster(pts,m.C,m.T,int(x),int(y),multi,int(w)*multi,int(h)*multi)
 return im,depth,crop
def premul(im,k=1,sigma=0):
 a=im.astype(np.float32)
 a[:,:,:3]*=a[:,:,3:]/255.
 if sigma>.19:a=c.GaussianBlur(a,(0,0),sigma*k)
 if k>1:a=c.resize(a,(a.shape[1]//k,a.shape[0]//k),interpolation=c.INTER_AREA)
 a[:,:,:3]*=255./np.maximum(.5,a[:,:,3:])
 return u8(a)
def render_pair(n,left,right,zoom=1,dense=True,aperture=(560,0,748,816)):
 a=cast(model(False,dense),left,zoom,aperture)
 b=cast(model(True,dense),right,zoom,aperture)
 mix=np.where((a[1]<b[1])[:,:,None],a[0],b[0])
 out=premul(mix,zoom,.53)
 bg=np.empty_like(out[:,:,:3],order='C')
 for j in range(3):bg[:,:,j]=np.linspace(227-j*2,141-j*17,bg.shape[0])[:,None]
 from Studio.layers import over
 over(bg,out)
 x,y,w,h=aperture
 ref=sample(n)[y:y+h,x:x+w].copy()
 return np.hstack((ref,bg))
# Initial blocking pairs. Depth and pitch will be solved from the drawing.
examples={
 2427:[[912,577,1.39,0,3,-2,-7,0],[1136,466,1.30,3,-8,5,7,-3]],
 2434:[[901,701,1.59,0,4,-4,-7,1],[1036,359,1.13,-9,-9,9,10,0]],
 2444:[[779,548,1.56,54,7,17,-6,3],[928,441,1.23,0,-6,0,5,0]],
 2452:[[748,390,1.19,1,3,10,2,-4],[926,564,1.36,0,-5,5,3,0]]}
def study():
 for n,t in examples.items():
  test=render_pair(n,*t,zoom=2)
  save(Q/f'model_{n}.png',test)
  print(n,flush=True)
if __name__=='__main__':study()
