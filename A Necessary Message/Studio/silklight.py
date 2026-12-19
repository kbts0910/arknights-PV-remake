"""Coarse light readings on the red dye. Bake once with python -m Studio.silklight."""
import sys
from functools import lru_cache
from .source import ROOT, c, np, grab, unit, u8

SHOTS={'verse':('S02/verse',812,1097),'cord':('S07/cord',2689,2869)}
# Until the title has burnt away the source shows the dye only through holes,
# so its spread of light is not that of the whole ribbon.
CLEAR=845
SLICES=25
LUMA=np.float32([.114,.587,.299])

def reading(img,alpha=None):
 # A 12 pixel grid of weighted light and warmth, rejecting paper and black ink.
 b,g,r=c.split(img[:,:,:3])
 weight=unit((c.subtract(r,b).astype(np.float32)-30.)/44.)
 weight*=unit((c.subtract(r,g).astype(np.float32)-5.)/20.)
 if alpha is not None:weight*=alpha
 z=c.resize(c.merge([weight*r,weight*g,weight]),(160,68),interpolation=c.INTER_AREA)
 return c.GaussianBlur(z,(0,0),1.18)

def tones(img,alpha=None):
 # Mean colour of the dye in equal slices by rank of light, darkest first. A
 # 3 x 3 median first, so the one-pixel flecks over it do not count, and an
 # eroded mask, so the rim does not.
 im=c.medianBlur(np.ascontiguousarray(img[:,:,:3]),3)
 b,g,r=[x.astype(np.int16) for x in c.split(im)]
 m=((r-b)>40)&((r-g)>25)
 if alpha is not None:m&=alpha>.5
 m=c.erode(m.astype(np.uint8),np.ones((9,9),np.uint8))>0
 if m.sum()<3000:return np.full((SLICES,3),np.nan,np.float32)
 px=im[m].astype(np.float32)
 px=px[np.argsort(px@LUMA,kind='stable')]
 return np.array([q.mean(0) for q in np.array_split(px,SLICES)],np.float32)

def bake(shot):
 folder,start,stop=SHOTS[shot]
 data=[];palette=[]
 for _,im in grab(range(start,stop),False):
  data.append(reading(im[132:948]))
  if shot=='verse':palette.append(tones(im[132:948]))
 extra=dict(tones=np.array(palette,np.float32)) if palette else {}
 np.savez_compressed(ROOT/folder/'illumination.npz',grid=np.array(data,np.float16),**extra)

@lru_cache(2)
def readings(shot):
 folder,_,_=SHOTS[shot]
 with np.load(ROOT/folder/'illumination.npz') as data:
  return data['grid'].astype(np.float32)

@lru_cache(2)
def palettes(shot):
 # The source colour of each slice, averaged over five frames so the tones
 # follow the light and not the noise.
 folder,_,_=SHOTS[shot]
 with np.load(ROOT/folder/'illumination.npz') as data:
  if 'tones' not in data:return None
  q=data['tones']
 frames=len(q);q=q.reshape(frames,-1)
 ok=np.isfinite(q).astype(np.float32);q=np.nan_to_num(q)
 def run(x):return c.boxFilter(x,-1,(1,5),normalize=False,borderType=c.BORDER_CONSTANT)
 return (run(q*ok)/np.maximum(run(ok),1e-3)).reshape(frames,SLICES,3)

def tone(img,n,shot,strength):
 # The pigment is dyed from many frames at once, so its lights and darks are
 # softer and its colour is more even than in any one frame of the source.
 # Each slice of light is moved to the colour the source has in that slice,
 # and pixels between slices follow the two nearest, so the order of light
 # is kept: deeper folds, brighter crests, and the hue of each.
 palette=palettes(shot)
 if palette is None or strength<=0:return
 mask=img[:,:,3].astype(np.float32)/255.
 current=tones(img,mask)
 if not np.isfinite(current).all():return
 shift=np.clip(palette[n-SHOTS[shot][1]]-current,-48.,48.)*strength
 level=np.maximum.accumulate(current@LUMA)+np.arange(SLICES)*1e-3
 b,g,r=[x.astype(np.float32) for x in c.split(img[:,:,:3])]
 light=.114*b+.587*g+.299*r
 cloth=unit((r-b-10.)/40.)*mask
 for i,x in enumerate((b,g,r)):
  img[:,:,i]=u8(x+np.interp(light,level,shift[:,i]).astype(np.float32)*cloth)

def relight(img,n,shot):
 _,start,stop=SHOTS[shot]
 if not start<=n<stop:return
 # Time the wash at each exposure. Keep shadows in the engraving and avoid
 # projecting a displaced ribbon edge into the pigment.
 strength=float(min(1,(n-start)/6,(stop-n)/6))
 if strength<=0:return
 target=readings(shot)[n-start]
 silk=shot=='verse'
 mask=img[:,:,3].astype(np.float32)/255. if silk else None
 current=reading(img,mask)
 def mean(q):return q[:,:,:2]/np.maximum(.001,q[:,:,2:])
 confidence=unit(np.minimum(current[:,:,2:],target[:,:,2:])/.32)
 error=(mean(target)-mean(current))*confidence
 error=c.GaussianBlur(error,(0,0),.55 if silk else .74)
 red,green=c.split(error)
 # Couple green into the specular highlight where red has reached its ceiling.
 limit=64 if silk else 34
 dr=limit*np.tanh((.87*red+.13*green)/limit)
 dg=limit*np.tanh((.93*green+.07*red)/limit)
 b,g,r=c.split(img[:,:,:3])
 dye=unit((c.subtract(r,b).astype(np.float32)-20.)/55.)
 dye*=strength*unit((r.astype(np.float32)-42.)/76.)
 gain=1.16 if silk else 1.09
 light=c.resize(c.merge([dr,dg]),(1920,816),interpolation=c.INTER_CUBIC)
 img[:,:,2]=u8(r+gain*dye*light[:,:,0])
 img[:,:,1]=u8(g+gain*dye*light[:,:,1])
 img[:,:,0]=u8(b+(.16 if silk else .49)*dye*light[:,:,1])
 if silk:tone(img,n,shot,strength*float(np.clip((n-CLEAR+1)/6,0,1)))

if __name__=='__main__':
 for name in sys.argv[1:] or SHOTS:bake(name)
