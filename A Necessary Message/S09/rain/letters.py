"""Engrave small type at a subpixel phase from the clean passes on both sides."""
from whispers import *
def offset(n,label):
 x,y,_,_=readings()[freeze(n)-START,list(FINE).index(label)]
 if n<3292:
  x=(1. if label!='WhisperRight' else -1.)*np.interp(n,[3286,3289,3291,3292],[69.,57.,48.,45.])
  y=-.12
 return float(x),float(y)
def acetate(n,label,src):
 l,t,r,b=FINE[label];x,y=offset(n,label)
 return warp(src,move(l+x,t+y),(r-l,b-t),True,cv.INTER_CUBIC)
def envelopes(n):
 if n<3287:return 0.
 return float(np.interp(freeze(n),[3287,3288,3289,3290,3291,3292,3293,3294,3295,3297,3298,3299,3300,3301,3302,3304,3399],[.013,.025,.043,.073,.122,.184,.236,.318,.412,.554,.689,.773,.846,.929,.97,1.,1.]))
def ink(v):
 b,g,r=[a.astype(U) for a in cv.split(v)]
 low=np.minimum(g,b)
 value=(.38*b+.42*g+.20*r)
 strength=clip((value-11.)/227.)
 quality=fade(abs(r-g),97.,23.)
 a=strength*quality
 a=np.maximum(a,clip((low-71.)/154.)*.786)
 return clip(a)
def compose():
 p=Plan()
 items={k:[] for k in FINE}
 for n,v in grab([3304,3307,3311,3316,3319,3323,3328,3334,3339,3344,3348,3352,3355,3356,3364,3369,3374,3378,3381,3387,3391,3396]):
  for name in FINE:
   a=ink(acetate(n,name,v))
   items[name].append(a)
 final={}
 for name,samples in items.items():
  a=np.sort(np.asarray(samples),axis=0)
  med=.22*a[10]+.50*a[15]+.28*a[18]
  sharp=clip((med-.045)*1.19)
  sharp=clip(sharp+.411*(sharp-blur(sharp,1.18)))
  final[name]=sharp
 np.savez_compressed(str(QA/'smallletters.npz'),**final)
 line=[]
 for i,(name,a) in enumerate(final.items()):
  l,t,_,_=FINE[name]
  asset=save(name,paint([237,243,247],a))
  track=[]
  for n in range(3287,END+1):
   x,y=offset(n,name)
   track.append(key(n,l+x,t+y,1.,envelopes(n)))
  p.place(name,asset,20.1+i*.1,track,role='small_type')
  line.append(cv.copyMakeBorder(u8(a*255),0,15,0,505-a.shape[1],cv.BORDER_CONSTANT))
 dump('small_type',up(np.vstack(line),(1010,326)))
 p.finish('whispers')
@lru_cache(1)
def plates():
 z=np.load(str(QA/'smallletters.npz'))
 return {k:z[k] for k in z.files}
def white_ink(n,rect):
 l,t,r,b=rect;a=np.zeros((b-t,r-l),U)
 if n<3287:return a
 for name,u in plates().items():
  x0,y0,x1,y1=FINE[name]
  x,y=offset(n,name)
  if x1+x<l or x0+x>r or y1+y<t or y0+y>b:continue
  q=warp(u,move(x0+x-l,y0+y-t),(r-l,b-t))
  np.maximum(a,q,out=a)
 return a*envelopes(n)
if __name__=='__main__':compose()
