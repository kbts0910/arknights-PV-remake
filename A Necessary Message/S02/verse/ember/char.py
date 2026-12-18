"""Curves of the burnt paper calibrated in the coordinate normal to the moving edge."""
from ..fire import *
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
 # Char follows the untouched face out to a few millimetres.
 # The newly exposed paper does not carry the same thick outline.
 soot=.974*np.exp(-inc/(27.8+2.95*np.clip(detail,-1.5,1.)))
 shadow=.106*np.exp(-inc/76.)
 soot+=.031*np.exp(-((inc-9.)/12.)**2)

 op=unit(soot+shadow*(1.-soot)+.012*rough*soot)
 op*=np.exp(np.minimum(d,0.)/5.9)*(1.-.134*unit(1.-abs(d+1.2)/4.7))
 op*=1.-.04*unit((-d-1.)/5.)
 b=1+.08*inc
 g=14+17*(1.-np.exp(-inc/25.))
 r=39+23*(1.-np.exp(-inc/21.))
 fuel=detail+noisy(17,.38,rng)
 fire=unit((fuel-.80)*1.87)*flame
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

def proof():
 from Studio.edit import project,grab
 from .. import player as p
 qout=D/'ember'
 old=p.heat_layer
 for n,r in grab([759,775,796,810,816,822,829,837,842],False):
  raw=project('S02/raven').render(n)
  p.heat_layer=old
  a=p.ignite(raw,n)
  p.heat_layer=heat_layer
  b=p.ignite(raw,n)
  target=r[132:948]
  metrics=[]
  for item in [a,b]:
   g=c.absdiff(item,target)
   metrics.extend([round(float(g.mean()),3),round(float(c.absdiff(c.resize(item,(256,109),interpolation=c.INTER_AREA),c.resize(target,(256,109),interpolation=c.INTER_AREA)).mean()),3)])
  print(n,metrics,flush=True)
  if n in (810,816,822,829):
   def pad(img):return fit(c.copyMakeBorder(img,132,132,0,0,c.BORDER_CONSTANT),.5)
   save(qout/f'trial_{n}.jpg',np.vstack([pad(item) for item in [target,a,b]]))
if __name__=='__main__':proof()
