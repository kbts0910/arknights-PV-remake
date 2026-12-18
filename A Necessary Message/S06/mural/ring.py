"""Restore the inky centre of the letterpress frame by bilateral temporal projection."""
from evidence import *
from stencil import mirrored
def black():
 anchors=[2316,2324,2326,2329,2332,2335,2337,2341,2345,2351,2354,2358,2360,2365,2370,2373,2376,2381,2385,2390,2392]
 art=load('Song_clean.png')
 num=[];evidence=[]
 for n,v in grab(anchors):
  under=gray(base('Song',n,art)).astype(U)
  actual=gray(v).astype(U)
  for j in range(2):
   u=under if j==0 else mirrored(under)
   a=actual if j==0 else mirrored(actual)
   a=a[132:948,520:960];u=u[132:948,520:960]
   minval=np.interp(n,[2316,2324,2332,2340,2360],[44.,39.,31.,29.,26.])
   ink=clip((u-a)/np.maximum(u-minval,18.))
   direct=fade(a,minval+63.,minval+2.)
   tone=(ink*.7+direct*.3)*fade(a,203.,119.)
   w=fade(u,44.,138.)
   num.append(u8(255*tone))
   evidence.append(u8(255*w))
 z=[];support=[]
 for k in range(0,816,48):
  a=np.asarray([m[k:k+48] for m in num])
  w=np.asarray([m[k:k+48] for m in evidence]).astype(U)/255.
  ix=np.argsort(a,axis=0)
  vals=np.take_along_axis(a,ix,axis=0)
  totals=np.cumsum(np.take_along_axis(w,ix,axis=0),axis=0)
  planes=[]
  for q in [.38,.58,.82]:
   pick=np.argmax(totals>=totals[-1]*q,axis=0)
   planes.append(np.take_along_axis(vals,pick[None],axis=0)[0])
  z.append(np.dstack(planes))
  support.append(totals[-1])
 b=np.vstack(z)
 m=u8(255*fade(np.vstack(support),.11,6.))
 put(QA/'ring.png',b)
 put(QA/'ring_weight.png',m)
 dump('ring',np.hstack([*cv.split(b),m]))
if __name__=='__main__':black()
