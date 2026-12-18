"""New stepped granulation of the ridge, between the base wash and sword.
Calibrated from the supplied snow ink. Keep live artwork for the traveller,
sword, lettering and branches. The rough wash and clipped dry ridges are
independent of one another and of the gusts travelling across them.
"""
from .guide import *
from Studio.layers import Stack,Scene,state
from S01.glaze.pressure import crop,blur
X,Y=np.meshgrid(np.arange(1920,dtype='float32'),np.arange(560,dtype='float32'))
wet=[o for o in obs if o['name'].startswith('A01_Wet_')]
TICKS=[o['keys'][0][0] for o in wet]
HALO=next(o for o in obs if o['name']=='A05_Halo')
RISE=next(o for o in obs if o['name']=='Fade')
halo=read(D/HALO['file'])[:,:,3].astype('float32')/255.
title=next(o for o in obs if o['name']=='A06_Title')
back=read(D/title['file'])[:,:,3]
block=c.dilate(u8(255.*(back>6)),np.ones((5,5),np.uint8))
def shade(n,a):
 # Undo the fade-to-black at the measurement point and remove letterpress.
 gain=min(1.,max(.08,(n-56.5)/43.))
 b,g,r=c.split(a.astype('float32')/gain)
 if n<221:
  p=g[227:342,852:1068]
  p[:]=c.inpaint(u8(p),block,4,c.INPAINT_TELEA)
 # Convert white bloom to exposed paper before the separate halo pass.
 key=state(HALO['keys'],n)
 cover=halo*key[3]
 g=(g-255.*cover)/(1.-cover)
 return g
def ridges(t):
 # The side of the ridge drops towards the right. Stay away from all
 # the animation envelopes and leave wind tracks to the foreground.
 a=unit((t-56.)/166.)
 sky=unit((X-1214+293*a)/239.)
 ceiling=(.248*X-179.+56*a)+sky*122.
 ink=unit((Y-ceiling+25.)/48.)
 safe=unit((X-(1585.-317*a))/77.)
 guard=unit((305.-Y)/57.)
 ink*=1.-guard*safe
 ink*=unit((1858.-X-.3*Y+80.)/145.)
 return ink
def value(pressure,rough):
 # Cool charcoal pigment, a little cobalt in the deeper rock shadows.
 k=np.array([0.,35.,67.,123.,172.,193.,211.,223.,232.,255.])
 d=np.array([7.,10.,11.,10.,8.,5.,2.2,1.,.7,.3])
 e=np.array([1.,7.,8.,7.2,5.4,3.3,1.4,.45,.16,0.])
 c1,c2=[c.LUT(u8(pressure),np.interp(np.arange(256),k,v).astype('float32')) for v in (d,e)]
 return c.merge((pressure+c1+rough,pressure,pressure-c2-rough*.5))
def blank(st):
 # One strip of new rough-sized stock. Primer opacity controls how
 # much of the V8 underpainting is exposed through the fresh deposits.
 rng=np.random.default_rng(6036)
 tooth=rng.standard_normal((560,2288),dtype='float32')*1.33
 tooth+=c.resize(rng.standard_normal((92,336),dtype='float32'),(2288,560),interpolation=c.INTER_CUBIC)
 q=228.45+tooth
 for i,t in enumerate((71,109,149,187,218)):
  base=unit((t-56.)/166.)
  a=unit((Y-(X*.24-231.+50*base))/96.)*unit((1970.-X)/201.)
  paper=u8(np.dstack((q[:,:1920]+.56,q[:,:1920],q[:,:1920]-.13,255.*a)))
  save(E/f'Size_{i}.png',paper)
def paint(st,t,end,n,pic):
 exp=unit((t-62.)/28.)
 zone=ridges(t)
 g=shade(n,pic)
 # Isolate strokes from low-contrast, out-of-focus ice and the nearer
 # bottom ridge. The deepest edge channels are granular warm ink.
 rng=np.random.default_rng(t*239)
 fibre=rng.standard_normal(g.shape,dtype='float32')
 body=c.GaussianBlur(g,(5,5),.87)
 paper=228.45
 g=np.clip(.18*body+.82*g+.73*fibre,15.,254.8)
 hill=blur(g,13.)
 zoom=unit((t-56.)/166.)
 summit=unit((581.-X-334.*zoom+.55*Y+.73*(paper-hill))/129.)
 close=unit((Y-285.-.098*X-116*zoom+13*(paper-hill)/92.)/95.)
 key=unit((1938.-X)/240.)
 contour=unit((Y-(X*.24-235.+50*zoom))/96.)*key
 blot=zone*contour
 # Pure hues on a transparent substrate. Amounts are distributed as
 # optical depths. The open top edge of the ridge is kept translucent.
 dark=np.maximum(0,paper-g)
 chalk=unit((g-paper)/26.55)
 dry=np.minimum(67.,g*.57)
 density=unit(dark/(paper-dry))
 shade_rgb=value(g,.7*blur(fibre,.68))
 hue=unit((paper+(shade_rgb-paper)/np.maximum(.001,density[:,:,None]))/255.)*255.
 flow=-np.log(np.maximum(1.-density,.00001))
 strength=np.interp(t,[62,71,81,96,196,215,218,221],[.55,.775,.850,.886,.886,.86,.845,.83])
 i=np.searchsorted([94,132,170,206],t)
 st.still(f'A07_Paper_{t}',E/f'Size_{i}.png',1.51,t,end-1,0,0,strength)
 for k,(label,part) in enumerate([('Crag',summit),('Vale',(1.-summit)*(1.-close)),('Lip',(1.-summit)*close)]):
  a=1.-np.exp(-flow*blot*part)
  rgba=u8(np.dstack((hue,a*255.)))
  crop(st,f'A08_{label}_{t}',rgba,1.56+k*.03,t,end)
  st.layers[-1]['keys'][0][4]=strength
  st.layers[-1]['keys'][-1][4]=strength
 # Restore the few pools under the red title that go brighter than the
 # edge of the paper. Fine, dry grit is visible under the independent type.
 a=chalk*blot*strength
 if a.max()>.09:
  im=mat((1920,560));im[:,:,:3]=255;im[:,:,3]=u8(255*a)
  crop(st,f'A09_Scatter_{t}',im,1.78,t,end)
 print(t,n,len(st.layers),flush=True)
def build():
 st=Stack(E,62,220,256,(1920,560))
 blank(st)
 seq=[(t,end,(t+end-1)//2) for t,end in zip(TICKS,TICKS[1:]) if 62<=t<=218]
 for (n,q),(t,end,m) in zip(grab([r[2] for r in seq]),seq):
  assert n==m
  paint(st,t,end,n,q)
 st.dump('layers.json')
if __name__=='__main__':build()
