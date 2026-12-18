"""Fit ink density and depth of field on a 153 x 102 grid.
The stencils are always the same. The soft mark at an individual corner
doesn't soften the other eleven hundred typographic pixels with it."""
from .forme import *
import time
W2,H2=153,102
BLUR=[0.,.83,1.56,2.54,4.02,6.2,9.4,13.55,19.8]
KEYS=LETTER/'controls'
KEYS.mkdir(exist_ok=True)
def prefix(n):return 'Chalk' if n<3712 else 'Mad'
@lru_cache(2)
def pieces(tag):
 return json.loads((FORMS/tag/'layout.json').read_text(encoding='utf8'))
@lru_cache(2)
def face(tag):
 q=np.zeros((H,W),'uint8')
 for label,(number,x,y,w,h) in pieces(tag).items():
  a=read(FORMS/tag/f'{label}.png')
  dest=q[y:y+h,x:x+w]
  np.maximum(a,dest,out=dest)
 return q.astype('float32')/255.
@lru_cache(2)
def inks(tag):
 # Rebuild the matrix from the editable cuts. Forme.py is only needed
 # for a new source transfer or a change of screen-space registration.
 a=face(tag)
 out=[]
 for w in BLUR:
  if w<.15:
   out.append(unit(a*1.28-c.GaussianBlur(a,(5,5),.9)*.28))
  else:out.append(feather(a,w))
 return out
def grid(a,r):
 u=c.boxFilter(a,-1,(r,r),normalize=True)
 return c.resize(u,(W2,H2),interpolation=c.INTER_LINEAR)
@lru_cache(4)
def patterns(tag):
 return [c.resize(a,(W//2,H//2),interpolation=c.INTER_AREA) for a in inks(tag)]
@lru_cache(10)
def energies(tag,r):
 return np.stack([grid(q*q,r) for q in patterns(tag)])
def spectrum(q,day):
 if day:
  return c.transform(q,np.float32([[.24,.83,.39]]))
 return c.transform(q,np.float32([[.12,.805,.075]]))
def value(a,indices):
 return np.take_along_axis(a,indices[None,...],axis=0)[0]
def enlarge(a):return c.resize(a,(W,H),interpolation=c.INTER_LINEAR)
def choose(tag,n,d):
 # Scalar correlation chooses the focal radius; channel-wise least squares
 # then assign the cochineal body and the colder or warmer highlights.
 soft=ease(n,3892,3909)
 radius=13 if n<3712 else 17 if soft<.3 else 27 if soft<.86 else 37
 small=c.resize(d,(W//2,H//2),interpolation=c.INTER_AREA)
 t=np.maximum(0.,spectrum(small,n>=3712))
 sig=grid(t*t,radius)
 norm=np.maximum(0.,energies(tag,radius))
 num=np.stack([grid(a*t,radius) for a in patterns(tag)])
 score=num/(np.sqrt(norm*np.maximum(sig,3.)[None,:,:])+.00068)
 p=np.arange(len(BLUR),dtype=np.float32)[:,None,None]
 prior=0. if n<3890 else max(0.,float(np.interp(n,[3890,3894,3900,3907,3911],[.0,.7,4.4,6.65,7.8])))
 # Thick stems have ambiguous, almost constant interiors. Avoid choosing
 # a large blur in that case except during the final rack focus.
 rate=.00092 if n<3895 else .00127
 score-=rate*(p-prior)**2
 score-=np.maximum(0.,num/(norm+.003)-255.)*.00041
 ix=np.argmax(score,axis=0)
 before=value(score,np.maximum(0,ix-1))
 after=value(score,np.minimum(len(BLUR)-1,ix+1))
 best=value(score,ix)
 step=np.clip(.5*(after-before)/np.maximum(.00005,2*best-before-after),-.47,.47)
 step[(ix==0)|(ix==len(BLUR)-1)]=0.
 level=(ix+step).astype('float32')
 credible=unit((best-.23)*1.99)*unit(sig/22.)*unit(value(norm,ix)/.006)
 # Convex interpolation across empty space, preserving an isolated out-of-focus patch.
 z=c.GaussianBlur(credible,(0,0),.73)
 p=c.GaussianBlur(credible*level,(0,0),.73)
 guided=(p+.0026*prior)/(z+.0026)
 pos=unit(credible*.63)
 level=level*pos+guided*(1.-pos)
 if n<3712:level*=.945
 # Avoid filling up empty patches as the strokes disappear.
 lv=c.resize(level,t.shape[::-1],interpolation=c.INTER_LINEAR)
 alpha=np.zeros_like(t)
 for i,glyph in enumerate(patterns(tag)):
  w=unit(1.-np.abs(lv-i))
  c.add(alpha,glyph*w,alpha)
 den=grid(alpha*alpha,radius)
 v=grid(small*alpha[:,:,None],radius)
 pressure=v/np.maximum(.00067,den[:,:,None])
 # Control isolated highlights on paper fibres and behind the lettering.
 off=c.GaussianBlur(np.minimum(den*100.,1.),(0,0),1.)
 weight=unit(den/.005)
 sm=c.GaussianBlur(pressure*weight[:,:,None],(0,0),1.)
 t=unit(weight*1.12)
 pressure=pressure*t[:,:,None]+sm/np.maximum(.05,off[:,:,None])*(1.-t[:,:,None])
 result=np.dstack([level,np.clip(pressure,-17.,304.)]).astype('float32')
 assert np.isfinite(result).all()
 return result
def develop(n):
 b,d=photo(n)
 tag=prefix(n)
 state=choose(tag,n,d)
 return state
def measure(seq):
 t=time.perf_counter()
 for j,n in enumerate(seq):
  state=develop(n)
  np.save(KEYS/f'ink_{n}.npy',state.astype('float16'))
  if j%8==0 or j==len(seq)-1:print(n,round(time.perf_counter()-t,2),flush=True)
def keys(n):
 return np.load(KEYS/f'ink_{n}.npy').astype('float32')
if __name__=='__main__':
 ns=[int(v) for v in sys.argv[1:]]
 measure(ns or exposures(3685,3912))
