"""Registration worksheet. Ignore the ground stripe when detecting the shank."""
from .ground import *
def residual(n):
 m,Z,limb,L,R=solvevis(feet(n))
 g=mask(n)
 # Match horizontal silhouette spans. Reject impostors in the aperture or in the flying scarf.
 errors=[]
 for j in (0,1):
  target=m*(limb==j*255)
  p=feet(n)[j]
  q=np.where(np.abs(np.diff(np.r_[0,g.sum(0)>0,0])))[0]
  rows=[]
  for y in range(0,800,4):
   if target[y,:].sum()<38:continue
   a=np.flatnonzero(target[y])
   xx=np.flatnonzero(np.diff(np.r_[0,g[y],0])).reshape(-1,2)
   if len(xx)==0:continue
   lo=a[0];hi=a[-1]+1;w=hi-lo
   if w<59:continue
   u=np.abs(xx[:,0]-lo)+np.abs(xx[:,1]-hi)+np.abs(xx[:,1]-xx[:,0]-w)*.78
   left,right=xx[np.argmin(u)]
   if abs(right-left-w)>.25*w:continue
   if abs(left+right-hi-lo)>170:continue
   rows.append(((p[1]-y)/p[2],(left+right-hi-lo)*.5,(right-left)/w))
  rows=np.array(rows)
  stats=[]
  for a,b in [(-136,56),(56,167),(167,272),(272,336)]:
   if not len(rows):stats.extend((np.nan,np.nan));continue
   sample0=rows[(a<=rows[:,0])&(rows[:,0]<b)]
   if len(sample0)<3:stats.extend((np.nan,np.nan));continue
   stats.extend(np.median(sample0[:,1:],0).tolist())
  errors.extend(stats)
 return [n,*errors]
if __name__=='__main__':
 rows=np.array([residual(n) for n in range(2408,2482) if step(n)!=step(n-1)])
 np.savetxt(Q/'balance.csv',rows,delimiter=',',fmt='%.5f')
 print('Ready')
