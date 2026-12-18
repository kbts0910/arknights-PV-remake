"""Playback and hand-off of the sky plates.

Use the wash and cloud curves in local space, then expose a separate
sun disc and a vignette of irregular paper stippling.
"""
from .horizon import *
PAPER=[3712,3769,3823,3866,3911]
from bisect import bisect_right
def bracket(n,seq):
 j=max(0,min(len(seq)-2,bisect_right(seq,n)-1))
 a,b=seq[j:j+2];t=(n-a)/(b-a)
 return a,b,t
@lru_cache(12)
def plate(k,key):
 a=read(CLIP/f'{key}_{k}.png')
 if a.dtype==np.uint16:return (a.astype('float32')-32768.)/38.
 return a.astype('float32')
def fade(n,seq,key):
 a,b,t=bracket(n,seq)
 return c.addWeighted(plate(a,key),1.-t,plate(b,key),t,0.)
def shift(k,n):
 v=(offset(n)-offset(k))*.5
 tr=np.float32([[1.,0.,v[0]],[0.,1.,v[1]]])
 q=plate(k,'cloud')
 return c.warpAffine(q,tr,(960,408),flags=c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
def drifting(n):
 k,j,t=bracket(n,PINS)
 a=c.resize(fade(n,PINS,'wash'),(960,408),interpolation=c.INTER_CUBIC)
 b=fade(n,PAPER,'paper')
 d=c.addWeighted(shift(k,n),1.-t,shift(j,n),t,0.)
 # The cloud layer gradually goes out of focus. Thin strokes of light fade
 # slightly later than the two larger rows of clouds.
 r=ease(n,3884,3911)
 if r>.01:d=c.GaussianBlur(d,(0,0),r*3.45+.19)
 return u8(a+b+d)
def glow(n):
 zone,colour,a=sunfield(n)
 if float(a.max())<.004:return
 p=u8(a*255.)
 x,y,w,h=c.boundingRect(p)
 return x+zone[1].start,y+zone[0].start,np.dstack([u8(colour[y:y+h,x:x+w]),p[y:y+h,x:x+w]])
def pencil(q,n):
 a=glow(n)
 if a is not None:
  x,y,b=a;over(q[y:y+b.shape[0],x:x+b.shape[1]],b)
 return q
def painted(n):
 return pencil(c.resize(drifting(n),(1920,816),interpolation=c.INTER_LINEAR),n)
@lru_cache(1)
def dust_field():
 # Coarser islands are stationary. The inked edges change at full frame rate.
 h,w=812,1920
 sy,sx=np.indices((h//2,w//2),'float32')
 dist=ease(np.abs(sx-480.),253.,485.)+ease(np.abs(sy-204.),68.,212.)
 s=.67+.39*dist
 rng=np.random.default_rng(719)
 i=rng.standard_normal((h//4,w//4),'float32')
 j=rng.standard_normal((h//2,w//2),'float32')
 z=rng.standard_normal((h//8,w//8),'float32')
 t=j*.73+c.resize(i,j.shape[::-1],interpolation=c.INTER_CUBIC)*.46
 t+=c.resize(z,j.shape[::-1],interpolation=c.INTER_CUBIC)*.34
 ink=(np.abs(t)*s)
 # Warm paper. Positive and negative flecks alternate on the same piece.
 p=np.zeros((h//2,w//2,4),'uint8')
 p[:,:,:3]=np.where((t>0)[:,:,None],np.uint8([203,245,255]),np.uint8([16,12,12]))
 p[:,:,3]=u8(np.clip(ink*5.55-.71,0.,22.))
 return p
def flecks(index):
 rng=np.random.default_rng(8137+index)
 W,H=372,207
 y,x=np.indices((H,W),'float32')
 edge=unit((1.-x/W)*(1.-y/H))
 fall=ease(edge,.15,.98)
 # Sharp flecks and softly changing spots of accumulated pigment.
 a=rng.standard_normal((H,W),'float32')
 b=rng.standard_normal((79,136),'float32')
 d=c.resize(b,(W,H),interpolation=c.INTER_CUBIC)
 g=rng.standard_normal((29,56),'float32')
 v=a*.42+d*.73+c.resize(g,(W,H),interpolation=c.INTER_CUBIC)*.64
 light=v>0
 p=np.empty((H,W,4),'uint8')
 p[:,:,:3]=np.where(light[:,:,None],np.uint8([91,143,255]),np.uint8([3,4,11]))
 p[:,:,3]=u8(np.clip((np.abs(v)-.41)*11.7*fall,0.,55.))
 return p
def texture(s):
 p=dust_field()
 f=s.still('Paper_Tooth',p,145,3712,3911,x=.5,y=2.5,s=2.,alpha=.54)
 for j in range(13):
  q=flecks(j);h,w=q.shape[:2]
  for i in range(4):
   mask=c.flip(q,[1,0,-1][i-1]) if i else q
   dest=save(SHADE/f'Paper_Mottle_{j:02d}_{i}.png',mask)
   loc=(1920-w if i%2 else 0,816-h if i>1 else 0)
   for n in range(3712+(j*7+i*5)%13,3912,13):
    s.still(f'Burnished_{i}_{n}',dest,146,n,n,x=loc[0],y=loc[1],alpha=.82)
def prepare_sky():
 s=Stack(SHADE,3668,3911)
 s.still('Black stock',np.full((816,1920,3),9,'uint8'),0,3668,3711)
 for n in range(3712,3912):
  a=drifting(n)
  s.still(f'Horizon_{n}',a,1,n,n,s=2.,x=.5,y=.5)
  flash=glow(n)
  if flash is not None:
   x,y,b=flash;s.still(f'Evening_sun_{n}',b,2,n,n,x=x,y=y)
  if n%16==0:print(n,flush=True)
 # The bottom cell of a doubled image can extend into the gate by half a pixel.
 s.still('Lower matte',np.zeros((3,1920,3),'uint8'),9,3712,3911,y=816)
 texture(s);s.dump()
 print('Sky',len(s.layers),flush=True)
def compare():
 scene=Scene([SHADE/'layers.json',AERIAL/'layers.json'])
 for n in [3712,3718,3738,3748,3764,3773,3785,3801,3810,3822,3839,3857,3873,3885,3890,3894,3900,3907,3911]:
  q=scene.render(n);ref=frame(n)
  mask=avoid(n,9+round(25.*ease(n,3884,3911)))
  d=c.absdiff(q,ref);d[mask>0]=0
  print(n,round(d[mask==0].mean(),2),np.percentile(d[mask==0],[70,95,99]).round(2).tolist(),flush=True)
  save(Q/f'clear_{n}.jpg',q)
  save(Q/f'skyerr_{n}.jpg',u8(d.astype('float32')*4.2))
  out=np.vstack([ref,q])
  save(Q/f'skies_{n}.jpg',out)
if __name__=='__main__':
 if 'check' not in sys.argv:prepare_sky()
 compare()
