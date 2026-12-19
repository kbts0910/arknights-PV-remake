"""Continuous wind across the engraving. Keep the lettering and the sword registered."""
from functools import lru_cache
from Studio.source import c,np,unit
from Studio.layers import draw,textures

HOLDS=(634,648,650,653,655,660,684,709,733,757,782,806,831)

@lru_cache(2)
def plates(scene,prefix):
 # The baked cels are tightly cropped. Interpolate in canvas coordinates.
 rows={}
 for o in scene.layers:
  k=o['keys'][0]
  if o['name'].startswith(prefix) and k[0]>=672:
   rows[o['file']]=k[1:]
 return sorted(rows.items())

@lru_cache(8)
def density(path,x,y):
 a=np.zeros((816,1920),'uint8')
 alpha=textures.get(path)[:,:,3]
 h,w=alpha.shape
 a[y:y+h,x:x+w]=alpha
 return a

def wind(t,x,y):
 phase=(t-622)*.081
 side=np.minimum(1.,abs(x-962)/600.)
 fold=.0058*x-.0016*y-phase+.3*np.sin(.003*x+phase*.49)
 gust=.011*x+.004*y-phase*1.45
 strength=unit((t-622)/35.)*(.14+.86*side)
 dx=strength*(3.7*np.cos(fold)+1.2*np.cos(gust))
 dy=strength*(5.9*np.sin(fold)+1.7*np.sin(gust))
 return dx.astype('float32'),dy.astype('float32')

def render(scene,n):
 t=n-sum(n>=k for k in HOLDS)
 def custom(im,o,p,n):
  prefix=o['name'][:3]
  if prefix not in ('R06','R07','R21') or n<625:return False
  if prefix=='R21':
   src=textures.get(o['file'])
   h,w=src.shape[:2]
   y,x=np.ogrid[:h,:w]
   x=x.astype('float32')
   y=y.astype('float32')
   dx,dy=wind(t,x*p[2]+p[0],y*p[2]+p[1]+124)
   # Lettering takes only a small amount of the pull of the cloth.
   draw(im,c.remap(src,x+.31*dx,y+.31*dy,c.INTER_LINEAR),p)
   return True
  if n<672:
   a=density(o['file'],round(p[0]),round(p[1]+124))
  else:
   seq=plates(scene,prefix)
   u=np.interp(t,[666,755,800,842],[0,24,13,18])
   i=min(len(seq)-2,int(u))
   def at(j):
    path,pos=seq[j]
    return density(path,round(pos[0]),round(pos[1]+124))
   a=c.addWeighted(at(i),1-(u-i),at(i+1),u-i,0)
  if prefix=='R06':
   # Sample subpixel offsets on a small grid, with a quiet area at the hilt.
   y,x=np.mgrid[0:816:68j,0:1920:160j].astype('float32')
   dx,dy=wind(t,x,y)
   u=c.resize(dx,(1920,816))+np.arange(1920,dtype='float32')
   v=c.resize(dy,(1920,816))+np.arange(816,dtype='float32')[:,None]
   a=c.remap(a,u,v,c.INTER_LINEAR)
  ink=np.empty_like(im)
  ink[:]=(109,100,96)
  alpha=a.astype('float32')*(p[3]/255.)
  c.blendLinear(ink,im,alpha,1-alpha,im)
  return True
 return scene.render(n,custom)
