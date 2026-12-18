"""Estimate the two overlap transfer curves, without using a combined plate."""
from bronze import *
def proxy(j,n,rig,src,pic):
 floor=prolong(rig,pic,n,src,1)
 skin=prolong(rig,pic,n,src,0)
 m=rig.bronze(n,1.)
 w=rig.curb(n,1.)
 follow=u8(floor+(skin.astype('float32')-floor)*m[:,:,None])
 if j:
  q=prolong(rig,pic,n,src,2)
  follow=u8(follow+(q.astype('float32')-follow)*w[:,:,None])
 return follow
def fit_mix(src,dst,measured,pr=False):
 d=dst.astype('float32')-src
 z=measured.astype('float32')-src
 def each(s,t):
  shape=s.shape
  weights=np.ones(shape[:2],'float32')
  for _ in range(4):
   alpha=(s*t*weights[:,:,None]).sum()/(np.sum(weights[:,:,None]*s*s)+1.)
   error=np.max(np.abs(t-alpha*s),axis=2)
   weights=1./(1.+(error/9.)**2)
  return alpha
 q=each(d,z)
 w=np.max(np.abs(d),axis=2)>42
 a=np.sum(d*z,axis=2)/(np.sum(d*d,axis=2)+.01)
 err=z-q*d
 by=np.array([np.median(a[b][w[b]]) if np.any(w[b]) else np.nan for b in np.array_split(np.arange(816),8)])
 bx=np.array([np.median(a[:,b][w[:,b]]) if np.any(w[:,b]) else np.nan for b in np.array_split(np.arange(1920),8)])
 channels=[each(d[:,:,t:t+1],z[:,:,t:t+1]) for t in range(3)]
 signed=[np.median(a[(d[:,:,2]>42)]),np.median(a[(d[:,:,2]<-42)])]
 print('gain',round(q,4),'MAE',round(np.mean(np.abs(err)),3),'channels',np.round(channels,3),'signed',np.round(signed,3),flush=True)
 if pr:print('y',np.round(by,3),'x',np.round(bx,3),flush=True)
 return q,err
def check():
 (left,right)=[Rig(j) for j in (0,1)]
 near=active(A1);far=active(B0)
 res=[]
 for n,img in frames(range(A1+1,B0)):
  print(n,flush=True)
  src=proxy(0,n,left,A1,near)
  dst=proxy(1,n,right,B0,far)
  q,delta=fit_mix(src,dst,img,True)
  res.append(fit(u8(6.*np.abs(delta)),.27))
 save(R/'DissolveMeter.jpg',np.vstack([np.hstack(res[j:j+2]) for j in range(0,10,2)]))
if __name__=='__main__':check()
