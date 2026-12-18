from .silk import *
from .grain import dust
from .fire import noisy
from .ember.trace import trace as heat_layer
from Studio.layers import Scene,textures,over,draw
from functools import lru_cache
@lru_cache(None)
def mesh():return dict(np.load(D/'cloth.npz'))
def deform(n):
 if n>740 and tick[n]==tick[n-1]:n-=1
 u,v=c.split(c.resize(displacement(n,mesh()),(1920,816),interpolation=c.INTER_CUBIC))
 return np.arange(1920,dtype=np.float32)+u,np.arange(816,dtype=np.float32)[:,None]+v+screen(n)
def custom(im,o,p,n):
 if o.get('mesh')!='silk':return False
 u,v=deform(n)
 red=c.remap(textures.get(o['file']),u,v,c.INTER_LINEAR)
 over(im,red,p[3])
 return True
@lru_cache(None)
def scene():
 return Scene([D/k for k in ('scenery.json','lyrics.json','effects.json','impressions.json','mist.json') if (D/k).exists()],bg=244)
@lru_cache(None)
def heat():
 rng=np.random.default_rng(203)
 return np.load(D/'ignition.npy'),noisy(24,.7,rng)+noisy(6,.33,rng)
def render(n):
 im=scene().render(n,custom)
 return dust(im,n)
def ignite(title,n):
 if n<746:return title
 if n>=845:return render(n)
 verso=render(n)
 if n<865:
  k=float(np.interp(n,[744,811,824,841,865],[.970,.970,.963,.982,1]))
  verso=c.convertScaleAbs(verso,alpha=k)
 a,edge=heat_layer(n,*heat())
 # Preserve darker engraved strokes across the charred area up to the tear.
 k=unit((186.-title[:,:,1].astype(np.float32))/105.)*unit(edge[:,:,3].astype(np.float32)/142.)*(1.-a)
 q=float(unit((n-745)/34.))
 ink=c.LUT(title,u8(np.arange(256)*1.16-35.))
 if n>=746:title=c.blendLinear(ink,title,k*q,1.-k*q)
 im=c.blendLinear(verso,title,a,1.-a)
 over(im,edge)
 return im
def preview(ids):
 group=[]
 for n in ids:
  ref=sample(n)
  out=render(n)
  delta=c.absdiff(ref,out)
  val=round(float(delta.mean()),2)
  print(n,val,flush=True)
  save(R/f'test{n}.jpg',out)
  tile=fit(np.hstack((ref,out)),.279)
  c.putText(tile,f'{n}  {val}',(3,18),0,.47,(225,57,87),2,c.LINE_AA)
  group.append(tile)
  if len(group)==5 or n==ids[-1]:
   save(R/f'card{n}.jpg',np.vstack(group))
   group=[]
if __name__=='__main__':preview(list(map(int,sys.argv[1:])) or [835,849,871,900,945,968,984,1003,1013,1022,1036,1049,1068,1083,1098])
