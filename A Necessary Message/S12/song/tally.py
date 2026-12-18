"""Measure the changing ink reach and the final vertical dark sword."""
from city import *
def examine():
 for n,v in grab(samples(range(4417,4521))):
  b,g,r=cv.split(v)
  red=cv.subtract(r,g);warm=cv.subtract(g,b)
  # Restrict to the hot core to avoid counting the sunset.
  k=np.uint8((r>199)&(b<116)&(g<157)&(g>74)&(red>85)&(warm>17))
  k[:148]=0
  nums=[];tags=[(109,489),(489,933)]
  if 4442<=n<4470:tags=[(109,478),(478,933)]
  for a,c in tags:
   x,y,w,h=cv.boundingRect(k[a:c])
   nums.extend([x,a+y,w,h])
  token=k.sum()
  near=cv.erode(k,None,iterations=3)
  shade=np.median(v[near>0],axis=0) if near.any() else np.zeros(3)
  q=gray(v[106:214,933:984])
  count=np.sum(q<55)
  if n%4==0 or n<=4425 or (4438<=n<=4447) or (4465<=n<=4475) or n>=4498:print(n,token,nums,shade.astype(int).tolist(),count)
 samples1=list(range(4417,4429))+list(range(4438,4454))+[4468,4469,4470,4471,4472,4473,4474,4475]+list(range(4497,4521))
 sheets(samples1,'motion',w=441,c=2,r=4)
if __name__=='__main__':examine()
