"""Pigment exposure generator for 01. Only aligned paper and brush studies enter the paint bank;
changes in the broad wash are directed by 96 x 28 tone maps, kept separate from detail.
Run this from S01; repeat paint pass with 'python pigment.py paint' once analysed.
"""
from inspect_ink import *
import sys
from functools import lru_cache
from bisect import bisect_right
c.setNumThreads(3)
A_TIMES=[56,59,62,65,68,71,75,77,81,84,87,90,93,96,99,102,106,109,112,115,118,121,124,127,131,134,137,140,143,146,149,152,156,159,162,165,168,172,174,177,181,184,187,190,193,197,199,202,206,209,212,215,218,221,224,227,231,234]
B_TIMES=[222,224,227,231,234,237,240,243,246,249,252,256,259,262,265,268,271,274,277,281,284,287,290,294,296,299,302,306,309,312,315,319,321,324,325]
KEYS=[77,90,102,118,134,149,165,181,197,215]
# Controls for the independent washes and broken dry stroke detail
BODY=1.
PRESSURE=1.15
GRAIN=1.15
DRIFT=1.
def clip(x):return np.clip(x,0,1)
def to8(x):return np.clip(x,0,255).astype('uint8')
def middle(n):
 i=bisect_right(A_TIMES,n)
 return (A_TIMES[i-1]+A_TIMES[i]-1)//2
def at(layer,t):
 a=np.array(layer['keys'])
 return [float(np.interp(t,a[:,0],a[:,j])) for j in range(1,a.shape[1])]
def byname(k):return next(q for q in src['layers'] if q['name']==k)
ridge=c.imread('ridge/ridge.png',c.IMREAD_COLOR)
def transform(n,s=1):
 x,y,z=camera(middle(n))
 return np.array([[z/s,0,x/s],[0,z/s,y/s]])
def plate(n,s=1):
 return c.warpAffine(ridge,transform(n,s),(round(1920/s),round(560/s)),flags=c.INTER_CUBIC,borderMode=c.BORDER_REFLECT)
def paintable(x,y,n):
 sky=clip((x-1448+2.25*(n-100))/65)*clip((245+.34*(x-1510)+.97*(n-100)-y)/43)
 # reserve distant field for separate swords, bare branches and figure
 return 1-np.maximum(sky,clip((x-1320+2.17*(n-100))/81)*clip((262+.47*(n-100)-y)/38))
def analyse():
 # Clean 10 pieces of paper paint, not full scene drawings.
 Y,X=np.mgrid[:560,:1920].astype('float32')
 maps=[]
 for n,ref in readframes(65,219):
  if n not in A_TIMES:continue
  clean=lift(n,ref)
  roi=clean[222:352,846:1074]
  g=roi[:,:,1]
  m=(roi[:,:,2].astype('float32')-g>10)|(g<91)
  m=c.dilate((m*255).astype('uint8'),np.ones((7,7),np.uint8))
  if n>68:roi[:]=c.inpaint(roi,m,7,c.INPAINT_NS)
  # The sky, figure, swords and title do not belong to the texture sample.
  if n in KEYS:
   mask=paintable(X,Y,n)
   mat=transform(n)
   gray=c.cvtColor(clean,c.COLOR_BGR2GRAY)
   g1=c.GaussianBlur(gray,(0,0),2.6)
   g2=c.resize(c.GaussianBlur(c.resize(gray,(480,140),interpolation=c.INTER_AREA),(0,0),3.7),(1920,560),interpolation=c.INTER_CUBIC)
   edge=clip(np.minimum.reduce([X,Y,1919-X,559-Y])/24)
   grains=np.dstack((to8(128+gray.astype('int16')-g1),to8(128+g1.astype('int16')-g2),to8(255*mask*edge)))
   c.imwrite(str(root/f'brush{n}.png'),grains)
  small=c.resize(clean,(192,56),interpolation=c.INTER_AREA)
  small=c.GaussianBlur(small,(0,0),1.27)
  maps.append(c.resize(small,(96,28),interpolation=c.INTER_AREA))
 np.savez_compressed(root/'guides.npz',tone=np.stack(maps))
def roughnoise(rng,step,w,h):
 return c.resize(rng.standard_normal((max(2,h//step),w//step),dtype='float32'),(w,h),interpolation=c.INTER_CUBIC)
@lru_cache(10)
def grain(t):return c.imread(str(root/f'brush{t}.png'))
def paint(n,index,maps):
 # Each pigment drawing uses separate stochastic fields for the body, the edges, and the dry bristles.
 H,W=560,1920
 rng=np.random.default_rng(84019+index*131)
 Y,X=np.mgrid[:H,:W].astype('float32')
 dx,dy,s=camera(middle(n))
 base=plate(n)
 band=c.resize(c.GaussianBlur(c.resize(base,(192,56),interpolation=c.INTER_AREA),(0,0),1.3),(W,H),interpolation=c.INTER_CUBIC)
 guide=c.resize(maps[int(np.clip(index-A_TIMES.index(65),0,len(maps)-1))],(W,H),interpolation=c.INTER_CUBIC)
 mask=paintable(X,Y,n)
 mid=np.zeros((H,W),np.float32)
 high=np.zeros_like(mid)
 weight=np.zeros_like(mid)
 # Strokes follow approximate surface coordinates but have independent changes in width, angle and brush charge.
 dxmap=DRIFT*(roughnoise(rng,63,W,H)*3.7+roughnoise(rng,16,W,H)*.84)
 dymap=DRIFT*(roughnoise(rng,72,W,H)*4.2+roughnoise(rng,16,W,H)*.85)
 f=(X-dx+dxmap)/s
 g=(Y-dy+dymap)/s
 keys=sorted(KEYS,key=lambda k:abs(k-n))
 # avoid repeated neighbouring drawings
 if index%2:keys[0],keys[1]=keys[1],keys[0]
 mixer=roughnoise(rng,85,W,H)+.42*roughnoise(rng,24,W,H)
 for j,t in enumerate([keys[0],keys[2],keys[1],keys[3]]):
  u,v,z=camera(middle(t))
  brush=c.remap(grain(t),f*z+u,g*z+v,c.INTER_CUBIC)
  a=clip(brush[:,:,2].astype('float32')/250.)
  if j==0:a*=clip(.60+1.28*mixer)
  elif j==1:a*=clip(.42-1.87*mixer)
  elif j==2:a*=clip(.67+1.5*roughnoise(rng,36,W,H))
  a=np.minimum(1-weight,a)
  mid+=(brush[:,:,1].astype('float32')-128)*a
  high+=(brush[:,:,0].astype('float32')-128)*a
  weight+=a
 # Rebuild pale and dark passages with short broken spatula marks.
 detail=mid*PRESSURE+high*GRAIN
 acc=clip((233-guide[:,:,1].astype('float32'))/51)
 scumble=roughnoise(rng,34,W,H)*.8+.2*roughnoise(rng,12,W,H)
 detail+=scumble*(.9+acc*3.8)
 detail+=rng.standard_normal((H,W),dtype='float32')*(1.1+acc*1.42)
 body=guide.astype('float32')*BODY+band*(1-BODY)
 image=to8(body+detail[:,:,None])
 # Retain shallow white contours of the existing underpainting between brush marks.
 a=mask*clip(.884+roughnoise(rng,55,W,H)*.055+.0019*abs(detail))
 a=a*clip(.34+acc*.84+.72*clip(abs(detail)/11))
 a[:,:1040]=np.maximum(a[:,:1040],.77)
 if n<77:a*=.42+(n-56)/36
 # lighten through the flash while leaving the lettering independent
 return image,to8(a*255)
def apply():
 maps=np.load(root/'guides.npz')['tone']
 layers=[]
 def tab(key,begin,end):
  original=byname(key);data=[]
  for n in range(begin,end+1):
   xyso=at(original,middle(n))
   if key=='A05_Halo':xyso[3]=.19*at(original,n)[3]
   data.append([n]+xyso)
  layers.append({**original,'keys':data})
 for k in ('A01_Ridge','A02_Swords','A03_Branches','A05_Halo'):tab(k,56,233)
 out=root/'fields'
 out.mkdir(exist_ok=True)
 for i,n in enumerate(A_TIMES[:-1]):
  k=A_TIMES[i+1]-1
  if n<65 or n>=221:
   use=max(65,min(218,n))
  else:use=n
  path=out/f'wash_{use:03}.png'
  if n==use or not path.exists():
   img,a=paint(use,A_TIMES.index(use),maps)
   c.imwrite(str(path),np.dstack([img,a]),[c.IMWRITE_PNG_COMPRESSION,1])
  layers.append(dict(name=f'A01_Wet_{n:03}',file=path.relative_to(p).as_posix(),z=1.5,keys=[[t,0,256,1,1] for t in [n,k]]))
  if i%10==0:print(i,n,flush=True)
 (root/'layers.json').write_text(json.dumps(layers))
if __name__=='__main__':
 if 'paint' not in sys.argv:analyse()
 if 'analyse' not in sys.argv:apply()
