"""Source sampling, held exposures, and shot boundary measurements."""
from Studio.source import *
from Studio.layers import Stack,Scene
import json,sys
D=ROOT/'S07/hood'
R=D/'review'
NEAR,FAR,LAST,CORD=2482,2599,2688,2683
def stack(folder=D,first=NEAR,last=LAST):
 return Stack(folder,first,last,0,(1920,1080))
def active(ids):
 for n,b in grab(ids,False):yield n,b[132:948]
def frame(n):return next(active([n]))[1]
def scan():
 ids=[2482,2487,2493,2506,2518,2532,2544,2556,2568,2578,2586,2593,2595,2597,2598,
      2599,2600,2601,2603,2607,2611,2616,2625,2648,2660,2676,2682,2683,2685,2687,2688]
 stats=[]
 prev=None
 regions=[np.s_[132:948],np.s_[0:132],np.s_[948:],np.s_[144:611,374:1201],np.s_[606:947,347:1274],np.s_[171:934,17:361],
          np.s_[142:943,1282:1853],np.s_[586:933,662:1041],np.s_[384:672,149:467],np.s_[265:787,857:1590]]
 for n,a in grab(range(NEAR,LAST+1),False):
  if n in ids:save(R/'reference'/('look%d.jpg'%n),a)
  g=a[:,:,1].copy()
  d=c.absdiff(g,prev) if prev is not None else np.zeros_like(g)
  v=g[132:948]
  stats.append([n,*[d[p].mean() for p in regions],*[g[p].mean() for p in regions],v.std(),*np.percentile(v,[2,10,90,98]),c.Laplacian(v,c.CV_32F).std()])
  prev=g
  if n%20==0:print(n,flush=True)
 np.savetxt(R/'changes.csv',stats,fmt='%.5f',delimiter=',')
if __name__=='__main__':scan()
