"""Coarse light readings on the red dye. Bake once with python -m Studio.silklight."""
from functools import lru_cache
from .source import ROOT, c, np, grab, unit, u8

SHOTS={'verse':('S02/verse',812,1097),'cord':('S07/cord',2689,2869)}

def reading(img,alpha=None):
 # A 12 pixel grid of weighted light and warmth, rejecting paper and black ink.
 b,g,r=c.split(img[:,:,:3])
 weight=unit((c.subtract(r,b).astype(np.float32)-30.)/44.)
 weight*=unit((c.subtract(r,g).astype(np.float32)-5.)/20.)
 if alpha is not None:weight*=alpha
 z=c.resize(c.merge([weight*r,weight*g,weight]),(160,68),interpolation=c.INTER_AREA)
 return c.GaussianBlur(z,(0,0),1.18)

def bake(shot):
 folder,start,stop=SHOTS[shot]
 data=[reading(im[132:948]) for _,im in grab(range(start,stop),False)]
 np.savez_compressed(ROOT/folder/'illumination.npz',grid=np.array(data,np.float16))

@lru_cache(2)
def readings(shot):
 folder,_,_=SHOTS[shot]
 with np.load(ROOT/folder/'illumination.npz') as data:
  return data['grid'].astype(np.float32)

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

if __name__=='__main__':
 for name in SHOTS:bake(name)
