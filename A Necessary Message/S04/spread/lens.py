"""Measure the optical roll-off on the illustrated panel, away from the type."""
from .ink import *
import csv
def soften(im,r):
 if r<.25:return im.copy()
 # A three-box approximation to the broad lens disc, full resolution for sharp detail.
 if r<=3:return c.GaussianBlur(im,(0,0),r)
 s=max(1,int(r/2.05))
 shape=(im.shape[1],im.shape[0]);k=c.resize(im,None,fx=1/s,fy=1/s,interpolation=c.INTER_AREA)
 return c.resize(c.GaussianBlur(k,(0,0),r/s),shape,interpolation=c.INTER_CUBIC)
def distance(n):
 if n==1584:x,y,w,h=7,189,656,561
 elif n<1530:x,y,w,h=521,183,681,550
 elif n<1585:x,y,w,h=600,175,602,643
 else:x,y,w,h=748,183,410,509
 bg,ref=field(n,(x,y,w,h))
 v=value(bg);r=value(ref)
 def high(k):
  return k-c.resize(c.resize(k,(13,15),interpolation=c.INTER_AREA),(w,h),interpolation=c.INTER_CUBIC)
 r=high(r)
 scores=[]
 for f in [0,.45,.65,.85,1.,1.3,1.6,2.,2.6,3.3,4.3,5.5,7.,9.,11.,14.,17.,21.,25.,30.,36.]:
  q=high(soften(v,f))
  delta=np.clip(abs(r-q),0,17.)
  scores.append((round(float(delta.mean()),3),f))
 if n<1681 and n>=1585:
  return 0,0
 return min(scores)
def analyze():
 results=[]
 for n in [1477,1480,1495,1518,1527,1529,1530,1531,1540,1556,1572,1581,1582,1583,1584,1647,1664,1680,1681,1693,1699]+list(range(1700,1716)):
  a,r=distance(n)
  print(n,a,r,flush=True)
  results.append([n,a,r])
 np.savetxt(R/'lens.csv',results,delimiter=',',fmt='%d,%.3f,%.3f')
if __name__=='__main__':analyze()
