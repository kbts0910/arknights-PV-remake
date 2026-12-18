"""Material-coordinate sampling and keyframe interpolation for individual painted pieces.

A cutout can use several painted poses. The resulting tracks are completely
independent of the film. All matte coordinates and attachment points are
stored in the local coordinate system of the relevant gesture.
"""
from register import *

def tween(n,stops):
 a=np.asarray(stops,float)
 q=np.asarray([np.interp(freeze(n),a[:,0],t) for t in a[:,1:].T])
 return float(q[0]) if len(q)==1 else q
@lru_cache(16)
def rig(which,joint):
 cam=rough(which)
 anchor=3319 if which=='A' else 3356
 if not joint:return cam
 # Local residual in each exposure. Reject the light moving across a fixed hand.
 trace=traces(which);turns={}
 for n,(p,d,c) in trace.items():
  change=np.zeros(2)
  if n in HOLD:turns[n]=sr(1.);continue
  if which=='B':
   if n>=3331:
    lo,hi={
     'back':([-.17,-.81],[.48,.31]),
     'thumb':([-.21,-.43],[.56,.43]),
     'palm':([-.18,-.38],[.49,.41]),
     'right':([-.29,-.33],[.6,.37]),
     'left':([-.22,-.45],[.24,.46]),
     'cuff':([-.75,-.48],[.15,.18])
    }[joint]
    guesses={'back':(.16,-.23),'palm':(.21,.0),'thumb':(.21,.0),
      'right':(.16,.02),'cuff':(-.41,-.14),'left':(-.05,.17)}
    preferred=U(guesses[joint])
    if n>=3382 and joint=='cuff':preferred=U([-.08,-.09])
    previous=n in (3346,3371,3395)
    if previous:
     dy={3346:-1.64,3371:-1.59,3395:-2.12}[n]
     delta=U([-.1 if joint=='cuff' else .0,dy])
    else:delta=np.zeros(2)
    if n<=3333:preferred*=.67
    change=preferred+delta
    hits=d[inside(p,SECTORS['B'][joint])]
    if len(hits):
     test=np.median(hits,0)-delta
     if np.linalg.norm(test-preferred)<1.6:
      w=fade(len(hits),0.,23.)*.92
      change=w*np.clip(test,lo,hi)+(1.-w)*preferred+delta
    if joint in ('palm','thumb') and 3367<=n<=3379:change=preferred+delta
    if joint=='left' and n<3354:change=preferred+delta
    if joint=='cuff' and (3341<=n<=3349 or n<3335):change=preferred+delta
  elif n>=3300:
   hits=d[inside(p,SECTORS['A'][joint])]
   if len(hits)>=3:
    if joint=='rim':change=np.clip(np.median(hits,0),[-2.2,-2.3],[2.2,2.5])
    if joint=='mount':change=np.clip(np.median(hits,0),[-2.2,-2.3],[9.5,10.5])
  turns[n]=move(*change)
 residual=accumulate(turns,anchor)
 return {n:chain(cam[n],residual[n]) for n in cam}
def attached(which,joint=None,offsets=None,anchor=(0.,0.)):
 base=rig(which,joint)
 def mat(n):
  if not offsets:return base[n]
  z=tween(n,offsets)
  x,y=z[:2]
  if len(z)==2:append=move(x,y)
  else:
   append=sr(z[2],0.,0.,z[3])
   append[:,2]=[x,y]+np.asarray(anchor)-append[:,:2]@np.asarray(anchor)
  return chain(base[n],append)
 return mat
def safe_mask(v,n):
 # Remove the grain and white captions from the material atlas, too.
 ink=letterpress(n,(0,UP,W,DOWN))
 b,g,r=[a.astype('int16') for a in cv.split(v[UP:DOWN])]
 if n<=3324:
  hit=((r-g)>24)&(g<135)&(r>1.63*g)&(b<123)
 elif n<3344:
  hit=((r-g)>29)&(b<104)&(g-b>4)&(g<106)&(b>21)
 elif n>=3357:
  hit=((r-g)>68)&(b<90)&(g-b>3)&(g<110)&(b>25)
 else:hit=(b<-1)
 if 3325<=n<=3345:
  radius=1 if n<3335 else 0
  a=np.uint8((ink>.105)|(hit&(ink>.02)))
 else:
  radius=2 if n>=3290 else 1
  a=np.uint8((ink>.053)|(hit&(ink>.005)))
 gate=np.full((H,W),255,np.uint8);gate[132:948]=0
 gate[UP:DOWN]=cv.dilate(255*a,None,iterations=radius)
 return gate
class Easel:
 def __init__(self,instants):
  self.frames={}
  for n,v in grab(sorted(set(instants))):
   self.frames[n]=(v,safe_mask(v,n))
   if (len(self.frames))%10==0:print('observation',len(self.frames),flush=True)
 def sample(self,n,pose,rect):
  l,t,r,b=rect;forward=chain(pose(n),move(l,t));size=(r-l,b-t)
  v,invalid=self.frames[n]
  im=warp(v,forward,size,True,cv.INTER_CUBIC)
  hole=warp(255-invalid,forward,size,True)<254
  return im,hole
def restore(frames,func=None,repair=4,depth=7):
 # The nearest clean alternate exposure is used only within each individual
 # cutout. Spatial repairs are confined to areas hidden in all nearby poses.
 result={}
 for n,(im,invalid) in frames.items():
  b=im.copy();v=invalid.copy()
  neighbors=sorted((k for k in frames if k!=n),key=lambda k:abs(n-k))[:depth]
  for k in neighbors:
   q,missing=frames[k]
   good=v&~missing
   b[good]=q[good];v[good]=False
  if func is not None:b,v=func(n,b,v,invalid)
  if v.any():
   # Large regions outside the film gate must not be inpainted as solid shapes.
   # Use a multiscale smooth backfill under the edge of each separately drawn mask.
   small=(max(3,b.shape[1]//12),max(3,b.shape[0]//12))
   w=area(U(~v),small);rgb=area(U(b)*U(~v)[:,:,None],small)
   x=u8(rgb/np.maximum(.0001,w[:,:,None]))
   x=cv.inpaint(x,np.uint8(w<.04),3,cv.INPAINT_NS)
   base=up(x,(b.shape[1],b.shape[0]))
   deep=cv.erode(np.uint8(v),None,iterations=6)>0
   b[deep]=base[deep]
   fine=np.uint8(v&~deep)
   if fine.any():b=cv.inpaint(b,fine,repair,cv.INPAINT_NS)
  result[n]=b
 return result
def faded_indices(rows,first,last):
 row=[n for n in rows if first<=n<=last]
 assert row and all(a<b for a,b in zip(row,row[1:]))
 return row
def exposure_map(index,times,a,b):
 # Previous cel sits underneath during a dissolve. Integer holds have two keys.
 n=times[index];start=a if index==0 else times[index-1];end=b if index+1==len(times) else times[index+1]
 return {j:(1. if index==0 or j>=n else (tick(j)-tick(start))/max(1,tick(n)-tick(start))) for j in range(start,end+1)}
def track(p,name,colors,mask,z,pose,rect,a,b,opacity=None,role='piece',sharpen=.0,retouch=None,transition=None):
 times=sorted(colors)
 l,t,r,d=rect
 for i,n in enumerate(times):
  label=name+'_'+str(n)
  matte=mask(n) if callable(mask) else mask
  rgb=colors[n].copy()
  if sharpen>0.:rgb=cv.addWeighted(rgb,1.+sharpen,blur(rgb,1.2),-sharpen,0.)
  if retouch is not None:rgb,matte=retouch(n,rgb,matte.copy())
  if matte.max()<=.012:continue
  obj=save(label,paint(rgb,matte))
  keys=[]
  if transition:timeset=transition(i,times,a,b)
  else:timeset=exposure_map(i,times,a,b)
  for k,coef in timeset.items():
   value=1. if opacity is None else (float(opacity(k)) if callable(opacity) else float(tween(k,opacity)))
   keys.append(affinekey(k,chain(pose(k),move(l,t)),float(clip(value*coef))))
  p.place(label,obj,z+i*.0005,keys,role=role,element=name,pose=n)
def boundary(rect,*paths,feather=1.):
 l,t,r,b=rect
 return shape(*paths,where=(l,t),size=(r-l,b-t),feather=feather)
def cut(e,p,name,rect,shape_def,pose,times,z,a,b,opacity=None,role='piece',soften=1.,depth=7,retouch=None,sharpen=.15,transition=None,coverage=None):
 if callable(shape_def) or type(shape_def)==np.ndarray:mask=shape_def
 else:mask=boundary(rect,*shape_def,feather=soften)
 items={n:e.sample(n,pose,rect) for n in times}
 if coverage is not None:items=coverage(items)
 colors=restore(items,depth=depth)
 track(p,name,colors,mask,z,pose,rect,a,b,opacity,role,sharpen,retouch,transition)
 return colors
