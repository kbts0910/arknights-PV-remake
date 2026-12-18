from .player import *
from .paint import scan
def measure():
 field=np.load(D/'ignition.npy')
 bins=np.float32([-2000,-96,-60,-35,-23,-16,-11,-7,-4,-2,0,2,4,7,11,16,23,35,55,82,120,180,230,360,2000])
 rows=[]
 for n in [756,765,773,780,791,797,803,807,811,815,820,824,828,832,835,838]:
  q=(field<=n).astype(np.uint8)
  d=c.distanceTransform(1-q,c.DIST_L2,3)-c.distanceTransform(q,c.DIST_L2,3)
  idx=np.digitize(d,bins)
  r=scan()[n-740]
  z=np.bincount(idx.ravel())
  a=np.array([np.bincount(idx.ravel(),p.ravel())/np.maximum(1,z) for p in c.split(r)])
  row=np.zeros((len(bins)+1,4));row[:len(z)]=np.c_[z,a.T]
  rows.append(row)
  print(n,np.round(r.mean((0,1))).astype(int),np.round([np.mean((r[:,:,0]<70)&(flags(r)<81)),q.mean(),np.mean((d>0)&(d<50))],3),flush=True)
 a=np.array(rows)
 for i in range(1,len(bins)):
  print('%d→%d'%(bins[i-1],bins[i]),*[np.rint(np.average(b[:,i,1:],0,weights=b[:,i,0]+1e-3)).astype(int) for b in [a[:6],a[6:11],a[11:]]])
if __name__=='__main__':measure()
