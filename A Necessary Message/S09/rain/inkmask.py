"""Reproject only the letterpress alpha for the painted-gesture registration."""
from flood import *
sys.path.insert(0,str(PROJECT))
from Studio.layers import Scene
RED=['live','echo1','echo2','dust']
def make_scene(tags,origin=0,height=H,bg=8):
 return Scene([D/(tag+'.json') for tag in tags],origin=origin,h=height,bg=bg)
@lru_cache(4)
def alphas(n):
 path=QA/'cover'/('%d.png'%n)
 if not path.is_file():return np.zeros((HGT,W),U)
 return cv.imread(str(path),0).astype(U)/255.
def letterpress(n,rect,smooth=0.):
 l,t,r,b=rect
 a=warp(alphas(n),move(-l,UP-t),(r-l,b-t))
 np.maximum(a,white_ink(n,rect),out=a)
 return blur(a,smooth)
def prepare():
 scene=make_scene(RED,UP,HGT,0)
 for n in SPAN:
  if n not in scene.byframe:continue
  track=scene.render(n)[:,:,2]
  a=u8(track.astype(U)*(255./TINT[2]))
  put(QA/'cover'/('%d.png'%n),a)
 for start,end in [(3286,3304),(3305,3322),(3323,3347),(3357,3372),(3373,3385),(3386,3399)]:
  strips=[]
  for n in samples(range(start,end+1)):
   a=u8(alphas(n)*255)
   strips.append(block(a[60:340] if n<3389 else a[31:420],n,586))
  width=max(q.shape[0] for q in strips)
  strips=[cv.copyMakeBorder(q,0,width-q.shape[0],0,0,cv.BORDER_CONSTANT) for q in strips]
  if len(strips)%2:strips.append(np.zeros_like(strips[0]))
  dump('ink'+str(start),np.vstack([np.hstack(strips[j:j+2]) for j in range(0,len(strips),2)]))
if __name__=='__main__':prepare()
