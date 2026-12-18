"""Diagnostic render of the paint, without new type or pen."""
from painting import *
PARTS=['paper','stains','painting','specks']
def inspect():
 sc=scene(PARTS)
 for n,v in grab([3549,3556,3568,3585,3587,3588,3594,3618,3637,3644,3648,3651,3656]):
  out=sc.render(n)
  diff=cv.absdiff(v,out)
  valid=occlusion(n,v)==0
  if n>=3588:valid[132:947,1190:]=False
  rv=diff[valid]
  print('stage',n,round(rv.mean(),3),np.percentile(rv,[95,99]),flush=True)
  dump('stage%d'%n,np.hstack([block(v,n,840),block(out,n,840)]))
  if n in (3549,3568,3587,3588,3618,3644):
   dump('shade%d'%n,np.hstack([out[132:948,270:1550],u8(diff[132:948,270:1550]*3.)]))
if __name__=='__main__':inspect()
