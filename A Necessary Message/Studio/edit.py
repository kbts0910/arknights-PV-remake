"""Shared edit list. Global frame numbers. Segment OUT is exclusive.
Production only reads authored paintings, camera keys, and the generated effects."""
from .layers import Scene, draw, textures
from .source import *
from functools import lru_cache
import time
FRAMES=[0,500,1097,1327,1716,2147,2482,2869,3283,3668,3912,4118,4521,4895,5375,5821]
WATCH=ROOT/'Watch'
CUTS=WATCH/'cuts'
CUTS.mkdir(exist_ok=True,parents=True)
@lru_cache(None)
def apertures():
 return {n:(lo,hi+1) for n,lo,hi in np.loadtxt(ROOT/'S02/raven/review/aperture.csv',delimiter=',',dtype=int)}
def aperture(n):
 if n<590:return 256,816
 if n<850:return apertures()[n]
 if n<1327:return 132,948
 return 0,1080
@lru_cache(3)
def project(key):
 full=int(key[1:3])>=4
 files=[f'{key}/layers.json']
 if key in ('S13/ruin/collapse','S13/ruin/overhead'):files=[key+'.json']
 if key=='S05/game':files.append('S05/game/lightpass/layers.json')
 if key=='S11/beacon':files.append('S11/beacon/lamp/layers.json')
 return Scene(files,origin=0 if full else 132,h=1080 if full else 816)
def expose(base,n,seq,include=lambda o:True):
 for o,p in seq.byframe.get(n,()):
  if include(o) and p[3]>.0001:draw(base,textures.get(o['file']),p,0)
 return base
def image(n):
 if 500<=n<605:q=project('S02/cape').render(n)
 elif 605<=n<845:
  from S02.raven.register import render as title
  q=title(project('S02/raven'),n)
  if n>=746:
   from S02.verse.player import ignite
   q=ignite(q,n)
 elif 845<=n<1098:
  from S02.verse.player import render
  q=render(n)
 elif 1098<=n<1222:
  q=project('S03/graves').render(n)
  if n<1119:
   from S02.verse.player import render
   from S03.cross.refined.transfer import render as cross
   q=cross(n,render(n) if n<=1110 else None,q)
 elif 1222<=n<1327:q=project('S03/flag').render(n)
 elif 1327<=n<1477:q=project('S04/portrait').render(n)
 elif 1477<=n<1716:q=project('S04/spread').render(n)
 elif 1716<=n<1898:q=project('S05/standard').render(n)
 elif 1898<=n<2147:q=project('S05/game').render(n)
 elif 2147<=n<2482:
  q=None
  if n<=2415:
   from S06.mural.player import render
   q=render(n)
  if n>=2394:
   from S06.steps.refined.player import paint
   q=paint(n,q)
 elif 2482<=n<2683:q=project('S07/hood').render(n)
 elif 2683<=n<2876:
  from S07.cord.player import render
  if n<2689:q=render(n,project('S07/hood').render(n))
  elif n<2869:q=render(n)
  else:
   letter=project('S08/letter')
   front=lambda o:bool(o.get('front'))
   q=render(n,letter.render(n,lambda base,o,p,k:front(o)))
   expose(q,n,letter,front)
 elif 2876<=n<3062:q=project('S08/letter').render(n)
 elif 3062<=n<3283:q=project('S08/reading').render(n)
 elif 3283<=n<3400:q=project('S09/rain').render(n)
 elif 3400<=n<3549:q=project('S09/caravan').render(n)
 elif 3549<=n<3668:q=project('S09/will').render(n)
 elif 3668<=n<3912:q=project('S10/dawn').render(n)
 elif 3912<=n<4118:q=project('S11/beacon').render(n)
 elif 4118<=n<4328:q=project('S12/fire').render(n)
 elif 4328<=n<4521:q=project('S12/song').render(n)
 elif 4521<=n<4714:q=project('S13/ruin/collapse').render(n)
 elif 4714<=n<4811:q=project('S13/ruin/overhead').render(n)
 elif 4811<=n<4895:q=project('S13/gate').render(n)
 elif 4895<=n<5114:
  from S14.sun.player import render
  q=render(n)
 elif 5114<=n<5297:q=project('S14/gold').render(n)
 elif 5297<=n<5375:q=project('S14/face').render(n)
 elif 5375<=n<5625:q=project('S15/evening').render(n)
 elif 5625<=n<5821:q=project('S15/coda').render(n)
 else:raise ValueError(n)
 if q.shape==(1080,1920,3):return q
 assert q.shape==(816,1920,3),(n,q.shape)
 out=np.zeros((1080,1920,3),np.uint8)
 a,b=aperture(n)
 out[a:b]=q[a-132:b-132]
 return out
def quick(frames,filename='conform',w=520,group=4):
 t=time.monotonic();tiles=[]
 for n,ref in grab(frames,False):
  out=image(n);diff=c.absdiff(ref,out)
  a,b=aperture(n)
  dist=round(float(diff[a:b].mean()),3)
  print(n,dist,round(float(out[a:b].std()),2),flush=True)
  tile=fit(np.hstack((ref,out)),w/1920)
  tile=c.copyMakeBorder(tile,0,22,0,0,c.BORDER_CONSTANT,value=(26,26,26))
  c.putText(tile,f'F{n}     {n/25:.2f} s  |  ref', (5,tile.shape[0]-6),0,.46,(228,224,211),1,c.LINE_AA)
  c.putText(tile,'remake', (w+6,tile.shape[0]-6),0,.46,(174,190,231),1,c.LINE_AA)
  tiles.append(tile)
  if len(tiles)==group or n==max(frames):
   save(ROOT/f'Session08/{filename}_{n}.jpg',np.vstack(tiles));tiles=[]
 print('Seconds:',time.monotonic()-t)
if __name__=='__main__':quick(list(map(int,sys.argv[1:])))
