"""Separable illustration in one world. Matched detail maps and independently editable subparts."""
from forms import PLAN
from paper import pick
from retouch import *
from sun import spark
def wash(k,ink,covered):
 # On bare paper continue the visible brush wash, not any source lettering.
 # Extend low frequencies in hidden areas with gesso and cool underpainting.
 w,h=extent(k);rng=np.random.default_rng(ref(k)+51)
 outside=cv.erode(np.uint8(covered>=.991),None,iterations=4)>0
 hole=area(np.uint8(outside)*255,(w//7,h//7))>41
 near=nearest(area(ink,hole.shape[::-1]),hole)
 f=blur(near,3.4)
 x,y=coords(k);x=(x-origin(k)[0])/w;y=(y-origin(k)[1])/h
 dist=cv.distanceTransform(np.uint8(hole),cv.DIST_L2,5)
 weight=fade(up(dist,(w,h)),.12,14.5)
 cloud=dotfield(rng,(w,h),(54,79))*4.9+dotfield(rng,(w,h),8)*2.1+dotfield(rng,(w,h),1)*1.9
 amount=fade(y,.25,.97)+dotfield(rng,(w,h),280)*.21
 tint=U([185,209,221])+(U([122,143,147])-U([185,209,221]))*amount[:,:,None]
 extended=.42*up(f,(w,h))+.58*tint+cloud[:,:,None]
 seam=mix(ink,up(near,(w,h)),outside.astype(U))
 return mix(seam,u8(extended),weight*outside)
def measure_shape(k,paths):
 from art import path
 pts=np.concatenate([path(p.lstrip('!')) for p in paths])
 a,b,c,d=bounds(k)
 l,t=np.maximum(np.floor(pts.min(0)-14).astype(int),[a,b])
 r,b=np.minimum(np.ceil(pts.max(0)+14).astype(int),[c,d])
 return int(l),int(t),int(r),int(b)
def putpart(p,k,name,v,z,l,t):
 tag=k+'_'+name
 tex=save(tag,v)
 poses=[affinekey(n,where(n,k,l,t)) for n in interval(k)]
 p.place(tag,tex,z,poses,mesh='mural',world='F2360',group=k)
def build(k):
 p=Plan()
 ink=load(k+'_clean.png')
 pick(k,ink,p)
 if k=='Hilt':spark(p)
 groups=PLAN[k]
 covered=np.zeros(ink.shape[:2],U)
 vis=np.zeros_like(ink)
 rng=np.random.default_rng(ref(k))
 for idx in reversed(range(len(groups))):
  title,*paths=groups[idx]
  box=measure_shape(k,paths)
  l,t,r,b=box
  rc=region(k,l,t,r,b)
  edges=shape(*paths,where=(l,t),size=(r-l,b-t),feather=.67)
  a=covered[rc]
  active=edges*(1.-a)
  if not np.any(active>.05):raise ValueError((k,title,'completely occluded'))
  rgb=hide_fill(ink[rc],edges,a,border=4)
  putpart(p,k,title,paint(rgb,edges),2.+6.75*idx/len(groups),l,t)
  vis[rc]=u8(U(vis[rc])+active[:,:,None]*rng.uniform(50,240,(1,1,3)))
  a[:]=clip(a+active)
  if idx%4==0:print(k,idx,title,int(np.sum(active)),flush=True)
 bg=wash(k,ink,covered)
 putpart(p,k,'Ground',bg,1.16,*origin(k))
 a=area(vis,(860,round(860*vis.shape[0]/vis.shape[1])))
 dump(k+'_planes',np.vstack([a,area(bg,a.shape[1::-1])]))
 p.finish('body_'+k)
if __name__=='__main__':
 for k in sys.argv[1:] or SHOTS:build(k)
