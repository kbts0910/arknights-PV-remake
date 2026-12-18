"""Estimate exposure and cel timing from small grayscale thumbnails. Exports only numbers."""
from composite import *
def tiny(im):
 return (c.resize(c.cvtColor(im,c.COLOR_BGR2GRAY),(96,28),interpolation=c.INTER_AREA).astype('float32')-227).ravel()
@lru_cache(None)
def clothes(t):
 return tiny(c.cvtColor(cape.render(t),c.COLOR_RGB2BGR))
v=c.VideoCapture(str(D.parent/'A Necessary Message.mp4'))
v.set(1,408)
res={}
for n in range(408,469):
 src=tiny(v.read()[1][256:816])
 k=boot.pose(n)
 previous=res.get(n-1)
 if previous and n not in cape.TIMES and n!=k:
  res[n]=previous
  continue
 f=tiny(c.cvtColor(boot.render(n),c.COLOR_RGB2BGR))
 best=1e20
 base=np.interp(n,[408,418,427,437,449,456,468],[0,.1,.32,.52,.72,.84,1])
 for j,t in enumerate(cape.TIMES):
  if t>n+15 or t<n-13:continue
  if n>=456 and abs(n-t)>3:continue
  if n>410 and t==408:continue
  w=clothes(t)
  # scalar opacity by constrained least squares
  diff=w-f
  a=float(np.clip(np.dot(src-f,diff)/(np.dot(diff,diff)+.1),max(0,base-.12),min(1,base+.1))) if n<456 else 1
  mix=f*(1-a)+w*a
  gain=float(np.clip(np.dot(src,mix)/(np.dot(mix,mix)+1),.78,1.14))
  err=np.mean((src-gain*mix)**2)+abs(n-t)*3
  if previous and previous[0]==t:err+=65
  if previous and n<456 and a<previous[1]:err+=(previous[1]-a)*280
  if err<best:
   best=err
   res[n]=[t,round(a,3),round(gain,3)]
 print(n,res[n])
(D/'dissolve.json').write_text(json.dumps(res))
