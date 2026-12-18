"""The negative impression framing the distant figure is assembled across both sides."""
from art import *
from stencil import support,mirrored
from evidence import base
def acquire():
 art=load('Song_clean.png')
 # Avoid both the overexposed entry and the approaching feet.
 keys=[2328,2330,2332,2335,2337,2340,2343,2345,2349,2354,2358,2360,2365,2370,2376,2380,2386,2392]
 samples=[];weights=[]
 for n,v in grab(keys):
  actual=gray(v).astype(U)
  under=gray(base('Song',n,art)).astype(U)
  for side in range(2):
   b=under if side==0 else mirrored(under)
   a=actual if side==0 else mirrored(actual)
   b=b[132:888,150:850];a=a[132:888,150:850]
   contrast=fade(b,51.,115.)
   alpha=clip((b-a)/np.maximum(13.,b-31.))
   certified=fade(a,87.,32.)
   alpha=.72*alpha+.28*certified
   alpha*=fade(a,189.,84.)
   samples.append(u8(255*alpha))
   weights.append(u8(contrast*255))
  if n%5==0:print(n,flush=True)
 out=[];ws=[]
 for j in range(0,756,100):
  a=np.asarray([q[j:j+100] for q in samples])
  w=np.asarray([q[j:j+100] for q in weights]).astype(U)/255.
  ix=np.argsort(a,axis=0)
  vals=np.take_along_axis(a,ix,axis=0)
  sumw=np.cumsum(np.take_along_axis(w,ix,axis=0),axis=0)
  halfway=.52*sumw[-1]
  phi=np.argmax(sumw>=halfway[None],axis=0)
  med=np.take_along_axis(vals,phi[None],axis=0)[0]
  out.append(med);ws.append(sumw[-1])
 a=np.vstack(out);w=np.vstack(ws)
 put(QA/'counter_pair.png',np.dstack([a,a,u8(255.*fade(w,.3,6.8))]))
 dump('counter_pair',np.hstack([a,u8(255.*fade(w,.3,6.8))]))
if __name__=='__main__':acquire()
