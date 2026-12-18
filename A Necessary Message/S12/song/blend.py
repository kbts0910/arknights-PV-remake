"""Measure coloured transparency during the three-frame crossing."""
from colour import *
def separate(scene0,n):
 def force(dst,obj,pose,n):
  from Studio.layers import draw
  if obj.get('light')!=4376:return True
  pose[3]=1.
  return False
 return scene0.render(n,force)
def examine():
 f=scene(['sweep','glints'])
 g=scene(['march'])
 x,y=screen()
 mask=U((exclude_near(4375)==0)&(x>299))
 for n,v in grab(range(4376,4379)):
  a=f.render(n)
  b=separate(g,n)
  d=U(b)-a
  s=U(v)-a
  w=phase('B',n)
  q=U(a)+d*w
  p=np.sum(d*s,axis=2)/np.maximum(np.sum(d*d,axis=2),225.)
  valid=mask*fade(np.mean(abs(d),axis=2),21.,80.)
  for g0 in (np.ones_like(valid),U(gray(a)>gray(b)),U(gray(a)<=gray(b))):
   good=(valid*g0)>.2
   print(n,'estimate',w,'true',np.round(np.percentile(p[good],[5.,25.,50.,75.,95.]),3),'mae',np.mean(abs(q-U(v))[good]),np.mean(U(v)[good]-q[good],axis=0))
  cell=(17,11)
  est=blur(area(valid*clip(p),cell),.5)/(blur(area(valid,cell),.5)+.001)
  color=cv.applyColorMap(u8(clip(est)*255.),cv.COLORMAP_TURBO)
  dump('blend%d'%n,np.vstack([np.hstack([block(t,n,486) for t in [a,b]]),np.hstack([block(t,n,486) for t in [up(color),u8((q-U(v))*1.9+126.)]])]))
if __name__=='__main__':examine()
