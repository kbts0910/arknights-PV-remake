"""Build separate scarf/body, lock, dry brush and distant fleck layers for the coat shot.
Run python -m coat.separate in S01. Only pigment measurements inside the authored
curves and brush masks use local reference material. Timing and silhouettes live in curves.py.
"""
from .curves import edge,locks,gusts
from . import shot
from pathlib import Path
import cv2 as cv,numpy as np
D=Path(__file__).resolve().parent
A=D/'separate'
A.mkdir(exist_ok=True)
cv.setNumThreads(3)
clip=lambda x:np.clip(x,0.,1.)
u8=lambda x:np.rint(np.clip(x,0,255)).astype(np.uint8)
H,W=560,500
Y,X=np.indices((H,W),dtype='float32')
def save(name,m):
 m[m[:,:,3]==0]=0
 assert cv.imwrite(str(A/(name+'.png')),m)
def shoulder(n):
 m=shot.get('cloth_'+str(n)).copy()
 a=m[:,900:1400,3]/255.
 y,x=np.array(edge[n]).T
 bound=np.interp(Y,y,x)
 keep=clip(.5+(bound-X)/2.)
 # Gate faint, disconnected paper specks while retaining solid highlights inside the cloth.
 harm=clip((X-(bound-38))/30)
 a*=keep*(1-harm*clip((.085-a)/.065))
 m[:,900:1400,3]=u8(a*255)
 m[:,1400:]=0
 save('body_%d'%n,m)
def pathmap(n):
 # Cubic interpolation of the centreline and radius, rasterized as variable-width disks.
 p=np.array(locks[n],np.float32)
 k=np.vstack([p[0]*2-p[1],p,p[-1]*2-p[-2]])
 t=np.arange(0,1,.02,dtype=np.float32)[:,None]
 strength=np.zeros_like(X)
 for a,b,c,d in zip(k,k[1:],k[2:],k[3:]):
  curve=b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d)))
  for x,y,w in curve:
   r=round(w)+5
   i,j=round(x),round(y)
   s=np.s_[max(0,j-r):min(H,j+r+1),max(0,i-r):min(W,i+r+1)]
   v=(np.hypot(X[s]-x,Y[s]-y)-w)
   np.maximum(strength[s],clip(.48-v/3.3),out=strength[s])
 return strength
def pigment(n,im):
 # Reconstruct translucent ink from a local estimate of snow brightness.
 dark=im[:,:,1].astype(np.float32)
 sky=cv.GaussianBlur(cv.dilate(dark,np.ones((11,11),np.uint8)),(13,13),2.3)
 base=np.clip(sky-4,217,227)
 if n<465:
  gain=np.interp(n,[456,462,465],[.8,.86,1.])
  dark=227+(dark-227)/gain
  base=227+(base-227)/gain
 density=clip((base-dark-4)/(base-43))
 return density*clip((base-dark-5)/15)
def layer(m,lum=40):
 # Store straight alpha. Variations in paper brightness are never baked into RGB.
 b=np.broadcast_to(lum,(H,W))
 return u8(np.dstack([b+10,b+2,b-2,255*clip(m)]))
def early(n,im):
 # Three exposures are superimposed over a departing boot. Draw seven thin
 # paths, then add only the dark ink below the boot's grey tonal range.
 rng=np.random.default_rng(n)
 m=np.zeros((2*H,2*W),np.uint8)
 k=np.array(locks[n],np.float32)
 d=np.gradient(k[:,:2],axis=0)[:,::-1]*[-1.,1.]
 d/=np.maximum(1.,np.linalg.norm(d,axis=1)[:,None])
 for shift,alpha,width in [(-.81,122,1.6),(-.5,61,2),(-.28,80,1.5),(-.01,137,2.1),(.34,95,2.8),(.58,99,1.5),(.79,91,1.4)]:
  v=k[:,:2]+d*(shift*k[:,2:]+rng.normal(0,.68,(len(k),1)))
  v=np.vstack([v[0]*2-v[1],v,v[-1]*2-v[-2]])
  t=np.arange(0,1.002,.041)[:,None]
  for i,(a,b,c,e) in enumerate(zip(v,v[1:],v[2:],v[3:])):
   u=b+.5*t*((c-a)+t*((2*a-5*b+4*c-e)+t*(-a+3*b-3*c+e)))
   q=clip(i/7)
   u+=rng.normal(0,.25,u.shape)
   cv.polylines(m,[np.rint(u*2).astype('int32')],False,round(alpha*(.68+q)),max(1,round((width+2.7*q**3)*(1 if i<len(k)-2 else .37)*2)),cv.LINE_AA)
 z=cv.resize(m,(W,H),interpolation=cv.INTER_AREA)/255.
 chip=cv.resize(rng.normal(size=(175,167)),(W,H),interpolation=cv.INTER_CUBIC)
 z*=clip(.93+.28*chip+.2*rng.normal(size=chip.shape))
 luminance=im[:,:,1].astype(np.float32)
 detail=clip((151.-luminance)/87.)
 tip=clip((Y-235.)/130.)
 return clip(z*(.285-.20*tip)+detail*(1.13+.14*tip))
def paper_plate():
 # Restore paper grain where a vertical panorama join crossed the swinging end.
 # The splice is made in background space and never follows the lock deformation.
 im=shot.get('snow').copy()
 rng=np.random.default_rng(917)
 strip=im[::-1,1480:1845].copy().astype(np.float32)
 yy,xx=np.indices(strip.shape[:2])
 d=xx+9*np.cos(yy*.024)+11*np.sin(yy*.012)
 w=clip((d-5)/72)*clip((351-d)/129)
 w=w*w*(3.-2*w)
 base=im[:,1280:1645].astype(np.float32)
 salt=rng.normal(0,2.3,yy.shape)
 im[:,1280:1645]=u8(base*(1-w[...,None])+strip*w[...,None]+(salt*w*(1-w))[:,:,None])
 assert cv.imwrite(str(A/'paper.png'),im)
def build():
 paper_plate()
 for n in edge:shoulder(n)
 cap=cv.VideoCapture(str(D.parents[1]/'A Necessary Message.mp4'))
 cap.set(1,446)
 for n in range(446,500):
  assert cap.grab()
  if n not in locks:continue
  rng=np.random.default_rng(22*n)
  im=cap.retrieve()[1][256:816,900:1400].copy()
  band=pathmap(n)
  if n>=456:band=cv.dilate(band,np.ones((7,7),np.uint8))
  density=pigment(n,im) if n>=456 else early(n,im)
  value=np.maximum(14,32+3*rng.normal(size=(H,W)))
  if n<456:value-=17.
  save('lock_%d'%n,layer(density*band,value))
  if n in gusts:
   matte=np.zeros_like(X)
   for p in gusts[n]:cv.fillPoly(matte,[np.array(p,np.int32)],1.)
   matte=cv.GaussianBlur(matte,(19,19),4.4)
   # Only use the bristle response inside the gesture, omitting flat ink patches.
   paper=cv.erode(density,np.ones((7,7),np.uint8))
   bristle=clip((density-paper*.94)*1.13)
   cov=bristle*matte*(1.-band)
   save('gust_%d'%n,layer(cov,value+6))
 cap.release()
 print('Isolated %d drawings, %d brush exposures'%(len(locks),len(gusts)))
if __name__=='__main__':build()
