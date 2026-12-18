"""A projected knot suspended above white parchment.
The active gate is expressed in 816-pixel working coordinates (top 132)."""
from Studio.source import *
from Studio.layers import Stack,Scene
import math,json,functools
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d as smoothing
D=ROOT/'S07/cord';Q=D/'survey'
Q.mkdir(exist_ok=True,parents=True)
@functools.lru_cache(1)
def frames():return footage(2680,2882,(0,-124,1920,816))
def src(n):return frames()[n-2680]
def ease(u,a,b):
 a=unit((u-a)/(b-a));return a*a*(3.-2.*a)
def inline(q):return np.asarray(q).round(3).tolist()
def white(q):
 b,g,r=c.split(q.astype(np.int16))
 return ((b>188)&(g>188)&(r>190)&(abs(r-b)<32))
def red(q):
 b,g,r=c.split(q.astype(np.int16))
 return ((r-b>25)&(r-g>3))|(b<177)&(r>90)
def step(n):
 return n-sum(n>=t for t in [2686,2710,2735,2759,2784,2808,2833,2857])
def inspect():
 for n in [2681,2684,2685,2687,2688,2689,2691,2694,2719,2740,2754,2763,2786,2826,2840,2862,2868,2871,2873,2875]:
  im=src(n)
  q=im[white(im)]
  print(n,round(len(q)/1.e4,1),np.round(np.percentile(q,[1,50,99],0)).astype(int).flatten(),flush=True)
  save(Q/f'c_{n}.jpg',im)
 a=np.loadtxt(ROOT/'Session08/trace.csv',delimiter=',')
 print([(n,float(a[n,1])) for n in range(2681,2879) if a[n,1]<.25])
def motion():
 rows=[]
 for n in range(2691,2870):
  pair0,pair=src(n-1),src(n)
  b0,b=c.split(pair0)[0],c.split(pair)[0]
  mask=np.ascontiguousarray((b0<=196).astype(np.uint8))
  pts=c.goodFeaturesToTrack(b0,800,.002,11,mask=mask,blockSize=8)
  if pts is None:continue
  end,stat,err=c.calcOpticalFlowPyrLK(b0,b,pts,None,winSize=(31,31),maxLevel=3)
  bak,stat2,err2=c.calcOpticalFlowPyrLK(b,b0,end,None,winSize=(31,31),maxLevel=3)
  ok=(stat.ravel()>0)&(stat2.ravel()>0)&(np.linalg.norm((pts-bak).reshape(-1,2),axis=1)<1.4)
  pre=pts.reshape(-1,2)[ok];nxt=end.reshape(-1,2)[ok]
  A,idx=c.estimateAffinePartial2D(pre,nxt,ransacReprojThreshold=.74)
  q=nxt-pre
  dif=q-np.median(q,0)
  d=np.linalg.norm(dif,axis=1)
  z=round(float(np.percentile(d,80)),4)
  rows.extend([[n,x,y,u-x,v-y,e] for (x,y),(u,v),e in zip(pre,nxt,err[ok,0])])
  print(n,len(pre),round(float(idx.mean()),2),inline(np.median(q,0)),z,round(float(np.median(err[ok,0])),3),flush=True)
 np.save(Q/'flow.npy',np.array(rows,np.float32))
if __name__=='__main__':inspect();motion()
