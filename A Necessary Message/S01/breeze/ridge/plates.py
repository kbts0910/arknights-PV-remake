"""Native-pixel drawing surfaces. The original stack is read only."""
from survey import *
from functools import lru_cache
from Studio.layers import state
REMOVE={l['name']:[max(56,l['keys'][0][0]),min(216,l['keys'][-1][0])] for l in ORIGINAL
 if l['name'].startswith(('Dry_Brush_','A02_Spindrift_'))}
@lru_cache(24)
def load(f):
 a=cv.imread(str(S01/f),-1)
 assert a is not None,f
 return a
def layers(n):
 for l in ORIGINAL:
  ks=l['keys']
  if ks[0][0]>n or ks[-1][0]<n:continue
  k=state(ks,n);k[1]-=256.
  if k[3]<.0001:continue
  yield l,k
def render(n,suppress=True):
 im=np.zeros((560,1920,3),'uint8')
 for l,k in layers(n):
  name=l['name']
  if suppress and name in REMOVE and REMOVE[name][0]<=n<=REMOVE[name][1]:continue
  draw(im,load(l['file']),k,256)
 return im
def cover(n):
 # The sword remains above atmospheric pigment. The travel pose's
 # garment, feet and shadows are excluded from the stroke support.
 protected=np.zeros((560,1920,3),'uint8')
 for l,k in layers(n):
  name=l['name']
  if not name.startswith(('A04_','A02_Hilt_')):continue
  if name.startswith(('A04_Snow','A04_Print')):continue
  src=load(l['file'])
  mat=src.copy();mat[:,:,:3]=255
  draw(protected,mat,k,256)
 return protected[:,:,0]
def motionmask(n):
 # Keep all alpha-positive sword and body pixels, plus an antialias fringe.
 z=np.uint8(cover(n)>0)
 return 1.-U(cv.dilate(z,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5))))
def slice0(r):
 a,b,c,d=r
 return np.s_[b:d,a:c]
def field(r):
 a,b,c,d=r
 return np.meshgrid(np.arange(a,c,dtype=U),np.arange(b,d,dtype=U))
WEST=(0,0,241,484)
def detail():
 ids=[65,68,71,75,77,81,84,87,90,93,96,99,102,106,109,112,115,118,121,124,127,131,134,137,140,143,146,149,152,156,159,162,165,168,172,174,177,181,184,187,190,193,197,199,202,206,209,212,215]
 west=[];east=[]
 for n,src in grab(ids):
  base=render(n)
  v=src[slice0(WEST)];p=base[slice0(WEST)]
  pair0=np.hstack([v,p]);cv.putText(pair0,str(n),(124,460),0,.8,(57,177,254),1,cv.LINE_AA)
  west.append(pair0)
  if len(west)==6 or n==ids[-1]:
   while len(west)<6:west.append(np.zeros_like(pair0))
   jpeg('west'+str(n),np.vstack([np.hstack(west[j:j+3]) for j in [0,3]]));west=[]
  r=(1290,0,1920,352)
  m=cover(n)[slice0(r)]
  protected=p=base[slice0(r)].copy()
  protected[m>0]=u8(.23*protected[m>0]+U([37.,50.,172.]))
  pair=np.hstack([src[slice0(r)],protected])
  cv.putText(pair,str(n),(6,31),0,.7,(28,109,214),1,cv.LINE_AA)
  east.append(pair)
  if len(east)==3 or n==ids[-1]:
   jpeg('east'+str(n),np.vstack(east));east=[]
  print(n,'paper',round(float(gray(base)[40:107,1120:1460].mean()),2),flush=True)
if __name__=='__main__':detail()
