from pathlib import Path
from scan import *
def base(n):
 return round(np.interp(n,[70,93,118,152,165,190,212,230],[1917,1863,1800,1711,1681,1627,1576,1545]))
a=[]
for n,im in readframes(85,224):
 if n in [93,102,112,118,121,131,137,143,149,152,156,159,162,165,174,181,187,190,197,202,209,215,218]:
  x=base(n)
  patch=c.copyMakeBorder(im,0,0,0,380,c.BORDER_REPLICATE)[:352,x-94:x+354]
  c.imwrite('edge/t%d.png'%n,patch)
  if n in (112,131,143,152,156,165,181,190,209):
   c.putText(patch,str(n),(4,336),0,.62,(10,30,151),1,c.LINE_AA)
   a.append(patch)
c.imwrite('edge/bark.jpg',np.vstack([np.hstack(a[j:j+3]) for j in range(0,len(a),3)]),[c.IMWRITE_JPEG_QUALITY,95])