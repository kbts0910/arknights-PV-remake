"""Register dye against the fitted silhouette, preserving a second, finer brush scale."""
from .knots import *
import time
def info():
 p=D/'flutter_v2.npz'
 if 'wait' in sys.argv:
  for _ in range(140):
   if p.is_file():break
   time.sleep(5)
  time.sleep(2)
 return dict(np.load(p,allow_pickle=False))
def dye():
 reg=info()
 shape=read(D/'lace_shape_v2.png')
 weights=np.zeros(shape.shape,np.float32)
 ink=np.zeros(shape.shape+(3,),np.float32);accent=np.zeros_like(ink)
 best=np.zeros_like(weights)
 step=4
 for n in range(822,1101,step):
  s=screen(n)
  roi=shape[s:s+816]
  x,y,w,h=c.boundingRect(roi)
  x1=max(0,x-24);x2=min(1920,x+w+24)
  X=np.arange(x1,x2,dtype='float32')
  Y=np.arange(816,dtype='float32')[:,None]
  grid=displacement(n,reg)
  # Texture projection by fixed-point inversion of the calibrated deformation.
  u,v=X,Y
  for i in range(5):
   u,v=np.broadcast_arrays(u,v)
   fx=(u+.5)*grid.shape[1]/1920-.5
   fy=(v+.5)*grid.shape[0]/816-.5
   warp=c.remap(grid,fx,fy,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
   u=X-warp[:,:,0];v=Y-warp[:,:,1]
  im=c.remap(scan()[n-740],u,v,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
  chroma=flags(im).astype(np.float32)
  h=unit((chroma-24.)/37)
  h=c.erode(h,np.ones((3,3),'uint8'))
  # Visible underpaint is favoured where it is free from lettering or snow.
  quality=h*(1.-.82*unit((im[:,:,0].astype(np.float32)-34)/85))
  if n>=990 and n<=1020:quality[:210]*=.29
  center=(v-431.)/65.
  w=quality*(.04+np.exp(-center**2))
  i=np.s_[s:s+816,x1:x2]
  weights[i]+=w
  ink[i]+=im*w[:,:,None]
  use=w>best[i]
  accent[i][use]=im[use]
  best[i][use]=w[use]
  if (n-822)%40==0:print('register',n,flush=True)
 ink/=np.maximum(weights[:,:,None],1e-6)
 support=c.dilate(shape,np.ones((17,17),'uint8'))>0
 valid=(weights>.03)&support
 accent=accent-c.GaussianBlur(accent,(0,0),4.)
 shade=ink-c.GaussianBlur(ink,(0,0),10.)
 rgb=ink+.42*shade+.43*accent
 # Outside each hairline edge, extend only the ambient colour of the matching fold.
 mask=1-valid.astype('uint8')
 _,labels=c.distanceTransformWithLabels(mask,c.DIST_L2,5,labelType=c.DIST_LABEL_PIXEL)
 values=np.vstack([np.array([[12,24,117]],np.float32),rgb[valid]])
 rgb[support&~valid]=values[labels[support&~valid]]
 rgb[~support]=0
 # Off-white flecks inside the returning end.
 y,x=np.ogrid[:2816,:1920]
 return_light=unit(1.-((y-2558.)/47.)**2)*unit(1.-((x-693.)/105.)**2)
 rng=np.random.default_rng(161)
 for sz,q in [(1,2.),(5,2.6),(19,4.8),(33,5.8)]:
  rgb+=q*c.resize(rng.standard_normal((2816//sz,1920//sz),dtype=np.float32),(1920,2816),interpolation=c.INTER_CUBIC)[:,:,None]
 rgb[:,:,0]-=6.
 rgb[:,:,1]=1.04*rgb[:,:,1]-4.
 rgb[:,:,2]=(rgb[:,:,2]-171.)*1.065+170.
 rgb=rgb*(1.-.58*return_light[:,:,None])+.58*return_light[:,:,None]*np.float32([182,234,251])
 rgb[~support]=0
 save(D/'silk_v2.png',np.dstack((u8(rgb),shape)))
 save(R/'dyed.jpg',fit(np.where(shape[:,:,None]>127,u8(rgb),236),.49))
 print('Painted',int(valid.sum()),flush=True)
if __name__=='__main__':dye()
