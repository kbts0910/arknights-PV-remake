"""Retouch the seams in a panorama with overlaid paint. The left/right close-up drawings bridge the concealed lettering."""
from .board import *
def quality(name):
 a=read(R/f'mapped_{name}.png')
 q=a[:,:,3].copy()
 q=c.erode(q,np.ones((3,3),'uint8'))
 return a[:,:,:3].copy(),q
def registration(a,b):
 return spec(a)[0]@np.linalg.inv(hom(spec(b)[0]))
def warp(img,A,shape):
 return c.warpAffine(img,A,shape,flags=c.INTER_CUBIC)
def repair(im,a):
 # Push colours outward with a normalised Gaussian pyramid.
 s=im.shape[1::-1]
 tone=im.astype(np.float32)
 alpha=a.astype(np.float32)/255.
 def pull(low,gate):
  if min(low.shape[:2])<8:return np.tile(low.mean((0,1)),(low.shape[0],low.shape[1],1))
  m=c.pyrDown(gate)
  broad=c.pyrDown(low*gate[:,:,None])/np.maximum(1.e-5,m[:,:,None])
  b=pull(broad,unit(m*1.5))
  w=gate[:,:,None]
  return w*low+(1.-w)*c.pyrUp(b,dstsize=gate.shape[::-1])
 q=pull(tone,alpha)
 return u8(q)
def lightmatch(bg,a,base,cover):
 # Harmonise adjacent prints at robust low spatial frequencies.
 seen=(a>160)&(cover>160)
 delta=bg.astype('float32')-base
 small=c.resize(np.dstack([delta*seen[:,:,None],seen.astype('float32')]),(42,24),interpolation=c.INTER_AREA)
 small=c.GaussianBlur(small,(0,0),1.25)
 d=small[:,:,:3]/np.maximum(.06,small[:,:,3:])
 return u8(base+c.resize(np.clip(d,-22,22),a.shape[::-1],interpolation=c.INTER_CUBIC))
def recover():
 w,h=spec('wide')[1];M=spec('wide')[0]
 bg,alpha=quality('wide')
 # Higher regions in the view are clear when the repeating type passes below them.
 for n in [1587,1588,1589,1593,1595,1597,1601,1602,1606]:
  current=motion()[n]
  target=M@np.linalg.inv(hom(current))
  im=sample(n)
  valid=np.zeros(im.shape[:2],np.uint8)
  valid[136:374,861:1854]=255
  take=warp(valid,target,(w,h))
  t=warp(im,target,(w,h));seen=(alpha<100)&(take>243)
  good=seen&(t[:,:,2]>30)
  bg[good]=t[good];alpha[good]=255
 for name in ['east','west']:
  aux,opacity=quality(name)
  T=registration('wide',name)
  source=warp(aux,T,(w,h))
  mask=warp(opacity,T,(w,h))
  source=lightmatch(bg,alpha,source,mask)
  amount=unit((mask.astype('float32')-156.)/80.)
  border=unit(c.distanceTransform((alpha>120).astype('uint8'),c.DIST_L2,5)/31.)
  amount*=1.-border
  bg=c.blendLinear(source,bg,amount,1-amount)
  alpha=np.maximum(mask,alpha)
 # Clean top letter fragments from the transient split frame using another exposure.
 im=sample(1584)
 b=np.zeros(im.shape[:2],np.uint8)
 b[140:938]=255
 b[467:583,:488]=0;b[453:551,1220:1688]=0
 T=M@np.linalg.inv(hom(motion()[1584]))
 source=warp(im,T,(w,h))
 mask=warp(b,T,(w,h))
 take=(alpha<125)&(mask>242)
 bg[take]=source[take];alpha[take]=255
 bg=repair(bg,alpha)
 save(R/'joint.png',bg)
 # In the overlapping regions, let the high-resolution close-up paint detail back into the wide card, sparingly.
 for k in ('west','east'):
  native,op=quality(k)
  T=registration(k,'wide')
  full=warp(bg,T,spec(k)[1])
  clipped=warp(np.full((h,w),255,np.uint8),T,spec(k)[1])
  fill=(op<129)&(clipped>222)
  native[fill]=full[fill]
  op[fill]=255
  im=repair(native,op)
  im=c.addWeighted(im,1.25,c.GaussianBlur(im,(0,0),1.16),-.25,0)
  save(R/f'artist_{k}.png',im)
 bg=c.addWeighted(bg,1.20,c.GaussianBlur(bg,(0,0),1.13),-.20,0)
 save(R/'artist_wide.png',bg)
def grids():
 for name in boxes:
  M,(w,h)=spec(name)
  pic=read(R/f'artist_{name}.png')
  scale=1/boxes[name][-1]*(.65 if name=='wide' else 1.)
  screen=fit(pic,scale)
  overlay=screen.copy()
  for x in range(-100,2025,100):
   u,v=np.rint(scale*(M@np.r_[x,100,1])).astype(int)
   c.line(overlay,(u,0),(u,screen.shape[0]),(225,184,158),1)
   for i in (41,305,544):c.putText(screen,str(x),(u+2,i),0,.42,(230,123,42),1)
  for y in range(100,1070,100):
   u,v=np.rint(scale*(M@np.r_[100,y,1])).astype(int)
   c.line(overlay,(0,v),(screen.shape[1],v),(215,140,107),1)
   for i in [14,430,810]:c.putText(screen,str(y),(i,v-4),0,.46,(36,94,223),1)
  save(R/f'world_{name}.jpg',c.addWeighted(overlay,.36,screen,.64,0))
if __name__=='__main__':
 if 'grids' not in sys.argv:recover()
 grids()
