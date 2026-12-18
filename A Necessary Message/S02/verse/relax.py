"""Bound local folding of the ribbon lattice. Avoid tracking the smoke or nearby letters."""
from .silk import *
def fit_flow():
 raw=np.load(D/'flutter_v2.npz')
 t=raw['t']
 old=raw['flow'].astype('float32')
 poses=[];scores=[]
 def quality(a):
  # Use a twice-oversampled determinant to catch cubic overshoot.
  f=c.resize(a,(322,138),interpolation=c.INTER_CUBIC)
  x,y=c.split(f)
  def g(d,i):return c.Sobel(d,c.CV_32F,i,1-i,scale=1./(8*(1920/322 if i else 816/138)))
  return (1+g(x,1))*(1+g(y,0))-g(x,0)*g(y,1)
 for j,n in enumerate(t):
  earlier=max(0,j-3);later=j+4
  a=old[j].copy()
  # Temporal regularisation is in the world frame, not the moving camera.
  aligned=[]
  for q,p in zip(old[earlier:later],t[earlier:later]):
   dy=(screen(p)-screen(n))*69/816.
   aligned.append(c.warpAffine(q,np.float32([[1,0,0],[0,1,dy]]),(161,69),flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE))
  med=np.median(aligned,axis=0)
  a=med*.35+a*.49+np.mean(aligned,axis=0)*.16
  # Avoid the fake return loop over the ink under the eye.
  yy=np.arange(69)[:,None]*(816./69)+screen(n)
  xx=np.arange(161)[None,:]*(1920./161)
  if 1005<=n<1085:
   w=unit((yy-2170.)/100.)*unit((2480.-yy)/100.)*unit((xx-1020)/100.)*unit((1440.-xx)/124.)
   z=c.GaussianBlur(a,(0,0),2.20)
   a+=((z-a)*w[:,:,None]).astype('float32')
  if 999<=n<1033:
   # The lettering masks the new strand at the lower edge. Continue the
   # registered diagonal using the unobscured fold after the title has passed.
   key=1035; anchor=old[int(np.argmin(abs(t-key)))]
   shift=(step(key)-step(n))*1.97
   warp=c.warpAffine(anchor,np.float32([[1,0,shift*161/1920],[0,1,(screen(key)-screen(n))*69/816]]),(161,69),flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
   warp[:,:,0]-=shift
   w=unit((yy-2090.)/102.)*unit((2440.-yy)/90.)*unit((xx-1010.)/130.)*unit((1500.-xx)/101.)*unit((1033.-n)/4)
   a+=((warp-a)*w[:,:,None]).astype('float32')
  for k in range(16):
   det=quality(a)
   if det.min()>.18:break
   impact=unit((.51-det)*2.85)
   cover=c.GaussianBlur(c.dilate(impact,np.ones((5,5),'uint8')),(0,0),1.31)
   w=c.resize(cover,(161,69),interpolation=c.INTER_AREA)[:,:,None]
   a+=(c.GaussianBlur(a,(0,0),1.19)-a)*w*.7
  scores.append([n,quality(old[j]).min(),quality(a).min(),np.mean(abs(a-old[j]))])
  poses.append(a)
 np.savez_compressed(D/'cloth.npz',t=t,flow=np.array(poses,dtype=np.float16))
 np.savetxt(R/'relax.csv',scores,delimiter=',',fmt=['%d','%.5f','%.5f','%.5f'])
 print('Lowest Jacobian before/after',np.min(scores,0), 'max perturbation',np.max(scores,0))
if __name__=='__main__':fit_flow()
