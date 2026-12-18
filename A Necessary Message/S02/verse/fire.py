"""A single latent ignition map and an animated ember transfer curve.
Cue masks follow char-front timing measured in the local scan. Nothing in the map stores the title or later artwork."""
from .atlas import *
H,W=816,1920
def noisy(sz,f,rng):
 return c.resize(rng.standard_normal((max(2,H//sz),max(2,W//sz)),dtype=np.float32),(W,H),interpolation=c.INTER_CUBIC)*f
def solve():
 v=footage(740,1125,(0,-124,W,H))
 # Detect the moment when the dark brown front is replaced by light fibre. Exclude the red strand underneath.
 decay=2
 b=np.stack([c.resize(q,(W//decay,H//decay),interpolation=c.INTER_AREA) for q in v[:111]])
 ink=(b[:,:,:,0]*.65+b[:,:,:,1]*.35).astype(np.float32)
 heat=b[:,:,:,2].astype(np.int16)-b[:,:,:,0].astype(np.int16)
 hue=unit((heat-5)*.077)*unit((91-heat)*.034)
 weight=(.15+.85*hue)*unit((160-ink)/120)
 delta=np.roll(ink,-1,axis=0)-ink
 jump=(delta/100+np.roll(hue,1,axis=0)*.34+.33)
 score=weight*(.16+unit(jump)*.84)
 score[104:]=0
 # Put slightly more trust in correct char timing even when the reveal is dark.
 score2=score.copy()
 for j,u in enumerate(score):score2[j]=c.GaussianBlur(u,(0,0),1.8)
 score=(score*.29+score2*.71)
 best=np.argmax(score,axis=0)
 hits=score.max(axis=0)
 # Ratio-based subframe interpolation for partially charred pixels.
 yy,xx=np.indices(hits.shape)
 near=ink[best,yy,xx]
 later=ink[best+1,yy,xx]
 out=740+best+.68+.27*unit((153-later)/113)-.33*unit((near-30)/75)
 out=out.astype(np.float32)
 # A few sub-frame hot spots have no hue. Inpaint these from reliable adjacent crossing times.
 med=c.medianBlur(out,5)
 keep=(hits>.19)&(np.abs(out-med)<2.5)&(best>=8)
 # Build coarse-to-fine pull-push blend of confidence.
 def fill(p,k):
  if min(p.shape)<5:
   return np.full_like(p,(p*k).sum()/max(1e-3,k.sum()))
  w=c.pyrDown(k)
  b=c.pyrDown(p*k)/np.maximum(.0001,w)
  broad=c.pyrUp(fill(b,unit(w*1.9)),dstsize=p.shape[::-1])
  return p*k+(1-k)*broad
 t=fill(out,keep.astype(np.float32))
 for i in range(2):
  local=c.medianBlur(t,5)
  w=unit(np.abs(t-local)-.53)
  t=t*(1-w)+local*w
 # Remove timing judder on duplicate film exposures.
 t=c.resize(t,(W,H),interpolation=c.INTER_CUBIC)
 rng=np.random.default_rng(818)
 grain=noisy(9,.077,rng)+noisy(4,.037,rng)+noisy(1,.033,rng)
 t=c.GaussianBlur(t,(0,0),1.25)+grain
 # local minimum near the first embers in the lower right
 np.save(D/'ignition.npy',t.astype(np.float32))
 save(D/'ignition.png',np.clip(np.rint((t-740)*580),0,65535).astype('uint16'))
 save(R/'burn-field.jpg',c.applyColorMap(u8((t-748)*2.8),c.COLORMAP_INFERNO))
 print('crossings',keep.mean(),np.percentile(t,[0,10,50,90,100]),flush=True)
def heat_layer(n,at,detail=None):
 # Distances are in pixels and referenced to the same front for both materials.
 if n in (757,782,806,831):n-=1
 hole=(at<=n).astype(np.uint8)
 d1=c.distanceTransform(1-hole,c.DIST_L2,3)
 d2=c.distanceTransform(hole,c.DIST_L2,3)
 d=d1-d2
 rng=np.random.default_rng(750+int(n))
 if detail is None:detail=np.zeros_like(at)
 flame=unit(1.-abs(d-.5)/6.)
 rough=rng.standard_normal(d.shape,dtype='float32')
 reveal=unit(.5-.25*d)
 # Grazing heat on the face and an ashy falloff on the side of the void.
 inc=np.maximum(0,d)
 inc=np.maximum(inc-2.,0.)
 soot=.989*np.exp(-inc/(26.+6.*np.clip(detail,-1.5,1.)))
 shadow=.071*np.exp(-inc/66.)
 op=unit(soot+shadow*(1.-soot)+.012*rough*soot)
 op*=np.exp(np.minimum(d,0.)/6.5)
 b=4+.08*inc
 g=16+18*(1.-np.exp(-inc/25.))
 r=31+36*(1.-np.exp(-inc/21.))
 fuel=detail+noisy(17,.38,rng)
 fire=unit((fuel-.72)*1.74)*flame
 op=unit(op+fire)
 rgb=np.dstack((b+10*fire,g+143*fire,r+233*fire))+rough[:,:,None]*3
 # Bleached paper slowly browns around the very first perforation.
 if n<757:
  y,x=np.ogrid[:H,:W]
  a=np.exp(-((x-1814.)/74.)**2-((y-714.)/64.)**2)*float(np.interp(n,[742,746,749,751,754,757],[0,.18,.39,.48,.23,0]))
  op=unit(op+(1.-op)*a)
  sel=(a>.003)&(d>30.)
  rgb[sel]=(27,37,49)
 return reveal,u8(np.dstack((rgb,255*op)))
def draft():
 at=np.load(D/'ignition.npy')
 title=sample(742).copy()
 rng=np.random.default_rng(203)
 fuel=noisy(24,.7,rng)+noisy(6,.33,rng)
 rows=[]
 for n in [753,765,777,790,801,810,816,821,824,827,830,833,835,839,841]:
  r,q=heat_layer(n,at,fuel)
  im=title*(1-r[:,:,None])+244*r[:,:,None]
  a=q[:,:,3:]/255.
  im=u8(im*(1-a)+q[:,:,:3]*a)
  row=fit(np.hstack((sample(n),im)),.206)
  c.putText(row,str(n),(5,18),0,.45,(0,0,211),1)
  rows.append(row)
 for i in range(0,15,5):save(R/f'front{i}.jpg',np.vstack(rows[i:i+5]))
if __name__=='__main__':
 if not 'draft' in sys.argv:solve()
 draft()
