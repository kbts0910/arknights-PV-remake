"""Break the wet leather contour, compress the snow at each contact,
and paint the little cold glints at the edges of the sole."""
from .patina import *
DAMP=D/'damp'
DAMP.mkdir(exist_ok=True)
def frosted(n,j,im,x,y):
 p=feet(n)[j]
 h,w=im.shape[:2]
 v,u=np.indices((h,w),'float32')
 X=x+u;Y=y+v
 d=im[:,:,3].astype('float32')/255.
 c0=im[:,:,:3].astype('float32')
 tip=(X-p[0])/p[2]
 lift=(Y-p[1])/p[2]
 m=model(bool(j),True)
 pos=deform(m,p)
 g=max(0.,pos[:,2].min()+PLANE)
 low=project(pos)[:,1].max()
 # Pin the stipple to the projected shoe, giving it parallax as it moves.
 t=np.sin(tip*1.112+.22*lift)+.67*np.cos(tip*.51-.91*lift)+.53*np.sin(tip*2.31+.83*lift)
 e=np.sin(tip*.35+lift*.28)+.71*np.cos(tip*1.1-lift*.87)+.54*np.cos(tip*.37+lift*1.87)
 border=unit((Y-low+22.)/22.)
 ground=unit((lift+85.)/32.)*unit(1.-g/46.)*unit((25.-p[3])/23.)
 rise=unit((p[3]-8.)/29.)
 toe=unit((lift+11.)/53.)*rise
 wet=unit(ground+border*.68+toe)
 focus_strength=unit(1.3-focus(n,j)/4.6)
 # Cool down the near-white trim on a compressed heel and add small scuffs.
 flat=unit((lift+38.)/30.)*ground
 alpha_gate=unit((.95-d)*2.5)
 g0=unit((c0[:,:,1]-62.)/46.)
 coeff=unit(ground*(.84*alpha_gate+.29*flat+.65*g0))
 c0+=(np.array([71.,49.,36.])-c0)*coeff[:,:,None]
 heel=unit((18.-abs(tip))/6.)*unit((lift+15.)/10.)*unit((14.-lift)/9.)
 heel*=unit((.51-.21*e+.35*t))*unit(.08+.44*rise+.30*flat)
 toe_glow=unit((Y-low+52.)/48.)*unit(.37+.33*t+.17*e)*rise
 shine=unit(.49*heel+.38*toe_glow+.08*wet*alpha_gate)
 c0+=(np.array([150.,151.,134.])-c0)*shine[:,:,None]
 # Fine reflected-blue contour along the sides. The near foot falls out of focus.
 flow=.23+.14*np.sin(tip*.19+lift*.04)+.17*np.cos(tip*.12-lift*.09)
 k=c.erode(d,c.getStructuringElement(c.MORPH_ELLIPSE,(5,5)))
 rim=unit((d-k)*.54*unit(flow*1.6)*unit((Y-12.)/43.)*focus_strength)
 c0+=(np.array([159.,174.,164.])-c0)*rim[:,:,None]
 # Dabs riding the edge of the wet sole. The water texture underneath is stationary.
 q=np.dstack([d[:,:,None]*c0,d])
 xmap=u+(.16+.29*wet)*t*focus_strength
 ymap=v+(.10+.61*wet)*e*focus_strength
 q=c.remap(q,xmap.astype('float32'),ymap.astype('float32'),c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 blur=diffused(q,.49+.19*focus(n,j))
 q=blur*.91+q*.09
 q[:,:,:3]/=np.maximum(q[:,:,3:],.0001)
 q[:,:,3]*=255.
 q[q[:,:,3]<.48]=0
 return u8(q)
def build():
 meta=json.loads((OUTPUT/'layers.json').read_text(encoding='utf8'))
 for o in meta['layers']:
  name=o['name']
  if name.startswith('Under'):continue
  n=int(name.split('_')[1]);j=int(name[0]=='R')
  if n<=2408:continue
  a=read(ROOT/o['file'])
  x,y=map(int,(Q/(name+'.txt')).read_text().split())
  out=frosted(n,j,a,x,y)
  f=save(DAMP/(name+'.png'),out)
  o['file']=f.relative_to(ROOT).as_posix()
  if n%6==0 and j==0:print(n,flush=True)
 (DAMP/'layers.json').write_text(json.dumps(meta),encoding='utf8')
if __name__=='__main__':build()
