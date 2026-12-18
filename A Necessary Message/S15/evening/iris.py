"""Two exposures of the reflected orbs before the valley appears.
The angle of each oval and the small yellow crescent have independent controls.
All six paintings use straight-alpha. Pixel positions are in the 1080 frame.
"""
from meter import *
ROOT_IRIS=D/'iris'
def plate(src):
 # The big dim patch on the left remains on the unlit side of the aperture.
 # Sample its radiance on a lattice and continue the unlit edge beyond x=980.
 a=src[:,:992].astype('float32')
 c1=fit(a,1/16.)
 t=blur(c1,.62)
 b=c.resize(t,(992,560),interpolation=c.INTER_CUBIC)
 edge=b[:,-64:].mean(1,keepdims=True)
 w=fade(np.arange(992,dtype='float32'),915.,991.)[None,:,None]
 return u8(np.concatenate([b*(1.-w)+edge*w,edge.repeat(928,axis=1)],axis=1))
def ellipse(x,y,u,v,w,h,rot):
 t=np.deg2rad(rot)
 dx=x-u;dy=y-v
 return np.hypot((dx*np.cos(t)+dy*np.sin(t))/w,(dy*np.cos(t)-dx*np.sin(t))/h)
def separate(src,bg):
 # The bright disc sits in front of the lower rust-coloured oval. Estimate
 # the overlap by extending the underlying colour along the long axis.
 v,u=np.indices(src.shape[:2],dtype='float32');u+=912.
 b,g,r=src.astype('float32').transpose(2,0,1)
 dx=fade(u,1367.,1434.)
 l=ellipse(u,v,1199,392,146,178,23)
 o=ellipse(u,v,1547,133,181,128,35)
 q=ellipse(u,v,1589,341,186,157,35)
 k=ellipse(u,v,1882,262,104,139,25)
 p=ellipse(u,v,1935,407,185,229,-18)
 lc=fade(l,1.5,1.12)*fade(u,1427.,1342.)
 yc=np.maximum(fade(o,1.09,.76),fade(g,69.,117.)*fade(o,1.63,1.02))*fade(u,1778.,1691.)
 wc=np.maximum(fade(k,1.04,.73)*fade(g,102.,152.),fade(g,112.,166.)*fade(u,1717.,1790.)*fade(k,1.58,1.07))
 # Complementary smooth partitions of coverage, preserving local warm
 # grain but avoiding dark paper moving along with any one of the lights.
 halo=fade(u,948.,1014.)*np.maximum.reduce([fade(o,1.81,1.),fade(q,1.59,1.22),fade(p,1.53,1.12),fade(l,1.72,1.18)])
 base=bg.astype('float32')
 t=src.astype('float32')
 e=t-base
 lim=np.clip(e,np.float32([-1.,-1.,-1.]),np.float32([17.,21.,48.]))
 rem=blur(lim,22.)*halo[...,None]
 body=base+rem*.77
 body+=((t-body)*fade(l,1.44,1.01)[:,:,None])*.14
 layers=[]
 def add(name,after):
  nonlocal base
  d=after-base
  power=unit(np.maximum(d/(255.5-base),-d/(base+.5)).max(2))
  a=unit(.011+1.044*power)
  a*=fade(np.abs(d).max(2),.45,2.)
  rgba=cut(a,u8(after),u8(base),pad=1)
  layers.append((name,rgba))
  base=after
 add('Nimbus',body)
 add('Ember',body+(t-body)*lc[:,:,None])
 s=np.float32([53,72,147])[None,None,:]
 inner=fade(q,1.28,.82)*(1.-fade(u,1718.,1824.))
 z=body+(s-body)*inner[:,:,None]
 # The reflected band recedes behind the white crescent on the right.
 z=z+(np.float32([61.,97.,202.])-z)*(fade(p,1.37,.84)*fade(u,1696.,1820.))[:,:,None]
 z+=((t-z)*np.maximum.reduce([lc,1.-yc-wc,np.zeros_like(yc)])[:,:,None])
 z=np.clip(z,0.,255.)
 a=fade(u,1690.,1812.)
 add('LowerFlame',base+(z-base)*(1-a)[:,:,None])
 add('Band',z)
 add('Crown',base+(t-base)*fade(u,1798.,1712.)[:,:,None])
 add('Crescent',t)
 return layers
def build():
 st=stack(ROOT_IRIS,5375,5376)
 chart=[];dust=[]
 for n,im in frames([5375,5376]):
  src=im[256:816];bg=plate(src)
  # The overhanging texture lives inside an independently keyed 560-line gate.
  st.still('Vignette_'+str(n),bg,2.,n,n,0.,256.)
  cards=separate(src[:,912:],bg[:,912:])
  for j,(tag,q) in enumerate(cards):
   stamp(st,tag+'_'+str(n),q,3.+.12*j,n,x=912,y=256,pad=3)
   if n==5375:
    v=np.full_like(q[:,:,:3],27)
    over(v,q)
    chart.append(fit(v,.39))
  # Blend the dim rim of the letterbox measured across 96 horizontal cells.
  for y in [254,816]:
   k=c.resize(c.resize(im[y:y+2],(96,2),interpolation=c.INTER_AREA),(1920,2))
   st.still('BlackEdge_'+str(y)+'_'+str(n),k,5.,n,n,0.,y)
 st.dump()
 sc=Scene([ROOT_IRIS/'layers.json'],0,1080)
 for n,p in frames([5375,5376]):
  v=sc.render(n)
  print(n,'MAE',c.absdiff(v,p).mean(),flush=True)
  dust.append(fit(np.hstack([p,v]),.35))
 save(R/'Opening.jpg',np.vstack(dust))
 save(R/'OrbParts.jpg',np.vstack([np.hstack(chart[j:j+2]) for j in range(0,6,2)]))
if __name__=='__main__':build()
