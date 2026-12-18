"""Independent flame contour, copper flare, and irregular perimeter opacity."""
from brass import *
from vow import WORDS,CROPS,ONSET,Y0,ROOT_TYPE
# Screen-space support for the ring, measured from the whole exposed interval.
FX=552; FW=868
FY,FX0=np.indices((816,FW),dtype='float32')
FXX=FX0+FX
FR=np.sqrt(((FXX-974)/330.)**2+((FY-370)/360.)**2)
ZONE=unit((FR-.448)*14.)*unit((1.375-FR)*14.)
ZONE*=unit((FXX-555.)/18.)*unit((1410.-FXX)/16.)
BACK=D/'flame'
MASKS=[read(ROOT_TYPE/('Vow'+w+'Chalk.png'))[:,:,3] for w in WORDS]
PINS0=[(955,44),(1240,111),(973,739),(650,340),(1310,370)]
weights=[]
for x,y in PINS0:
 g=1./((FXX-x)**2+(FY-y)**2+3820.)
 weights.append(g)
weights=np.stack(weights,axis=2)
weights/=weights.sum(axis=2,keepdims=True)
def remove_words(n,b):
 # Remove only typography. Restore narrow cuts along the disturbed perimeter.
 out=b.copy()
 top=Y0-132
 for i,((x,x1),mask) in enumerate(zip(CROPS,MASKS)):
  if n<ONSET[i]:continue
  region=out[top-4:top+39,x-4:x1+4]
  remove=c.dilate(c.copyMakeBorder(np.uint8(mask>29),4,4,4,4,c.BORDER_CONSTANT),np.ones((3,3),'uint8'))
  p=c.inpaint(region,remove,3,c.INPAINT_NS)
  region[:]=p
 return out
def value(im,n):
 b,g,r=c.split(im.astype('float32')-8.)
 if n==1862:return b*.72+g*.28-np.maximum(0,r-g)*.48
 if n<1847:return b-.46*np.maximum(0,r-b)
 if n<1858:return b-.39*np.maximum(0,r-b)
 return b-.60*np.maximum(0,g-b)-.115*np.maximum(0,r-b)
def chroma(n):
 raw=POLES[hold(n)-A,6:].reshape(-1,3).astype('float32')
 return weights@raw
def raw_alpha(n,im):
 if n<1823:return np.zeros_like(FY)
 tone=chroma(n)
 bgr=im[:,FX:FX+FW]
 q=value(bgr,n)
 e=np.maximum(value(tone,n),3.3)
 p=q/e
 if n<1832:p=(q-1.1)/np.maximum(e-1.1,2.)
 # A gold reflection on the cloth is perceptually brighter than the cool
 # flame; its blue channel and radial support keep the two distinct.
 h=unit((p-.102)/.86)*ZONE
 if n>=1858:
  edge=unit((p-.38)*1.78)
  confidence=unit((c.GaussianBlur(edge,(13,13),3.3)-.031)*3.4)
  h*=confidence
 return h
def model():
 ids=[1838,1841,1846,1849,1854,1858,1860,1861,1864,1866,1869,1873,1877,1882,1886,1890,1894,1897]
 estimates=[raw_alpha(n,remove_words(n,a)) for n,a in active(ids)]
 prob=np.mean([np.float32(m>.72) for m in estimates],0)
 home=c.GaussianBlur(c.dilate(np.float32(prob>.10),np.ones((15,15),'uint8')),(41,41),9)
 home=unit((home-.003)*1.4)
 save(R/'perimeter.png',u8(home*255))
 return home
def contour(n,img,home):
 m=raw_alpha(n,img)
 m=unit(m*1.052)
 if n>=1862:
  b,g,r=c.split(img[:,FX:FX+FW].astype('float32'))
  if n==1862:
   q=(.65*g+.35*b)
   shaped=unit((q-65.)/66.)*unit((g-104.)/45.)
   bright=unit((b-119.)/54.)
  else:
   q=.72*b+.28*g
   shaped=unit((q-70.)/84.)*unit((g-105.)/47.)
   bright=unit((b-185.)/19.)
  # The broad flat reflection lies underneath the flame. Track the turning
  # point of the embroidered wing to retain its own silhouette.
  mid=np.interp(n,[1862,1867,1874,1883,1890,1897],[356,340,317,282,256,246])
  wing=unit((104.-np.abs(FY-mid-.22*(FXX-680.)))/27.)*unit((816.-FXX)/31.)
  pale=unit((g-b-27.)/20.) if n>1862 else unit((g-b-38.)/26.)
  wet=unit((g-167.)/20.) if n>1862 else unit((g-164.)/35.)
  zone=unit((FXX-603.)/25.)*unit((736.-FXX)/25.)
  shaped*=1.-wing*wet*pale*(1.-bright)*(1.-.76*zone)
  if n>=1863:
   # Restrict the bright stroke to the moving loop over the gold emblem.
   brightspot=unit((g-200.)/20.)*unit((FY-162.)/30.)*unit((426.-FY)/24.)
   zone=unit((FXX-626.)/18.)*unit((730.-FXX)/17.)
   shaped*=1.-wing*brightspot*(1.-zone)*(1.-unit((b-190.)/28.))
  shaped=unit((shaped-.05)*1.13)
  if n>=1863:
   # Narrow columns of red cloth interrupt the light at the west contour.
   # The fringe past the gold design must stay on the ring card.
   corner=unit((FY-378.)/20.)*unit((485.-FY)/32.)*unit((782.-FXX)/60.)
   shaped=np.maximum(shaped,corner*unit((b-95.)/53.)*unit((g-125.)/51.))
  m=shaped*ZONE
 if n<1842:
  m*=unit(home+.25)*unit((m-.12)*3.)
 else:
  m*=unit(home+.13)
  # Capture fine sparks beside the main wash without collecting the golden seal.
  if 1857<=n<=1861:
   b=img[:,FX:FX+FW,0].astype('float32')
   core=np.float32((b>=112.)&(m>.47))
   nearby=c.dilate(core,np.ones((7,7),'uint8'))
   m*=unit(nearby+.04)
  if n>=1862:
   core=np.uint8(m>.68)
   m*=c.dilate(core,np.ones((5,5),'uint8'))
 return unit((m-.05)*1.075)
def show():
 home=model()
 ids=[1828,1838,1849,1855,1859,1860,1861,1862,1863,1870,1875,1883,1890,1896,1897]
 tiles=[]
 for n,im in active(ids):
  base=remove_words(n,im)
  m=contour(n,base,home)
  p=fit(u8(255*m),.335)
  c.putText(p,str(n),(4,22),0,.62,192,1,c.LINE_AA)
  tiles.append(p)
 panel=np.vstack([np.hstack(tiles[j:j+5]) for j in (0,5,10)])
 save(R/'FireContour.jpg',panel)
if __name__=='__main__':show()
