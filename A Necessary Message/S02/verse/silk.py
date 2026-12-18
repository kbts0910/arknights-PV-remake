"""Register the red fabric independently from the ink illustrations.
All final images are sampled from a single world-space pigment atlas with a moving control lattice."""
from .atlas import *
from Studio.layers import Stack
import json
def mask():
 m=read(R/'ribbon.png')
 q=m[:,:,3]
 w=read(R/'presence.png')
 # Merge narrow gaps over the word overlays without capturing the brown title edge.
 new=u8(255*unit((w.astype(np.float32)-92)/49))
 new=c.morphologyEx(new,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(17,17)))
 num,labels,sizes,cent=c.connectedComponentsWithStats((new>128).astype(np.uint8))
 ok=(sizes[:,4]>4000)
 ok[0]=False
 alpha=ok[labels].astype(np.uint8)
 alpha[:330,1380:]=0
 alpha[2590:,:335]=0
 # Replace the portion under the old paper transition with a continuation of the twist.
 alpha[:340,:]=0
 c.fillPoly(alpha,[np.int32([(1036,390),(1091,330),(1270,190),(1370,190),(1112,420),(1089,424),(1033,423)])],1)
 # Trim jagged sensor noise and give it a subpixel edge.
 h=c.GaussianBlur(alpha.astype(np.float32),(0,0),3.1)
 alpha=unit((h-.50)*7+.5)
 return u8(255*alpha)
def smoothflow():
 silhouette=mask()
 save(D/'lace_shape.png',silhouette)
 a=footage(740,1125,(0,-124,1920,816))
 field=c.DISOpticalFlow_create(c.DISOPTICAL_FLOW_PRESET_MEDIUM)
 field.setFinestScale(0)
 field.setGradientDescentIterations(22)
 field.setVariationalRefinementIterations(5)
 maps=[];samples=[];scores=[]
 # Recover local shear from the registered signed edge distances.
 def transform(b):
  d=c.distanceTransform(b,c.DIST_L2,3)
  r=c.distanceTransform(1-b,c.DIST_L2,3)
  return u8(128+np.clip((d-r)*11,-125,125))
 core=transform((silhouette>127).astype('uint8'))
 for n in range(823,1101,2):
  y=320+round(scroll(n))
  p=core[y:y+816]
  red=flags(a[n-740])
  src=c.resize(red,(640,272))
  candidate=c.morphologyEx((src>35).astype(np.uint8),c.MORPH_CLOSE,np.ones((7,7),np.uint8))
  est=transform(candidate)
  ref=c.resize(p,(640,272),interpolation=c.INTER_AREA)
  grad=field.calc(est,ref,None)
  u,v=c.split(grad)
  th=1./np.maximum(1,np.hypot(u,v)/16.)
  grad*=th[:,:,None]
  grad=c.GaussianBlur(grad,(0,0),6.6)*3
  if n<840:grad*=np.interp(n,[823,838],[.1,1.])
  g=c.resize(grad,(81,35),interpolation=c.INTER_AREA)
  maps.append(g);samples.append(n)
  if len(maps)%15==0:print('flow',n,flush=True)
 # Dampen impulses from lettering over the central knots.
 a=np.array(maps)
 smooth=np.stack([np.median(a[max(0,i-2):i+3],axis=0) for i in range(len(a))])
 flow=a*.48+smooth*.52
 np.savez_compressed(D/'flutter.npz',t=samples,flow=flow.astype(np.float16))
def screen(n):
 return int(320+round(scroll(n)))
def displacement(n,info):
 t=info['t']
 u=max(0,min(np.interp(n,t,np.arange(len(t))),len(t)-1))
 k=int(u)
 return (info['flow'][k].astype(np.float32)*float(1+k-u)+info['flow'][min(len(t)-1,k+1)].astype(np.float32)*float(u-k)).astype(np.float32)
def tex():
 # Integrate a sharpened dye map from the aligned unoccluded parts.
 a=footage(740,1125,(0,-124,1920,816))
 maps=dict(np.load(D/'flutter.npz'))
 m=read(R/'ribbon.png')
 shape=read(D/'lace_shape.png')
 avg=np.zeros(m.shape[:2]+(3,),np.float32)
 weights=np.zeros(m.shape[:2],np.float32)
 x0=np.arange(1920,dtype='float32')
 y0=np.arange(816,dtype='float32')[:,None]
 for n in range(824,1100,4):
  y=screen(n)
  g=c.resize(displacement(n,maps),(1920,816),interpolation=c.INTER_CUBIC)
  # Invert the low-frequency displacement field for painting into the flat atlas.
  u,v=c.split(g)
  x=x0-u;y2=y0-v
  x=x0-c.remap(u,x,y2,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  y2=y0-c.remap(v,x,y2,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
  im=c.remap(a[n-740],x,y2,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
  red=flags(im)
  coverage=c.erode(unit((red.astype(np.float32)-24.)/46.),np.ones((3,3),np.uint8))
  # Shorter weighting window preserves the granular black pigment.
  distance=(y0-414)/103.
  w=coverage*(.03+np.exp(-distance**2))
  weights[y:y+816]+=w
  avg[y:y+816]+=im*w[:,:,None]
 avg/=np.maximum(.00001,weights[:,:,None])
 band=c.dilate(shape,np.ones((11,11),np.uint8))
 missing=(weights<.02)&(band>0)
 old=m[:,:,:3].copy()
 warm=c.subtract(old[:,:,2],old[:,:,0])>25
 avg[missing&warm]=old[missing&warm]
 void=(weights<.02)&~warm
 sel=(~void)&(band>0)
 # Nearest supported pigment for hidden edges and the new ends.
 _,labels=c.distanceTransformWithLabels((~sel).astype('uint8'),c.DIST_L2,5,labelType=c.DIST_LABEL_PIXEL)
 lookup=np.vstack([np.array([[15,40,170]],np.float32),avg[sel]])
 take=(band>0)&void
 avg[take]=lookup[labels[take]]
 g=c.GaussianBlur(avg,(0,0),5)
 paint=avg+.65*(avg-g)
 rng=np.random.default_rng(773)
 for sz,w in [(46,4),(17,5),(6,5),(2,4),(1,2)]:
  grain=c.resize(rng.standard_normal((2816//sz,1920//sz),dtype=np.float32),(1920,2816),interpolation=c.INTER_CUBIC)
  paint+=grain[:,:,None]*w
 paint[band==0]=0
 save(D/'silk.png',np.dstack((u8(paint),shape)))
 save(R/'silk.jpg',fit(np.where(shape[:,:,None]>127,u8(paint),247),.48))
if __name__=='__main__':
 if not 'tex' in sys.argv:smoothflow()
 tex()
