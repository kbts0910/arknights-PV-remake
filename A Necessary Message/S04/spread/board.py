"""Paint three world-space panels and register their cameras in common coordinates."""
from .path import *
from Studio.layers import Stack
from scipy.ndimage import gaussian_filter1d
@functools.lru_cache(None)
def motion():
 f=json.loads((R/'tracking.json').read_text())
 b=json.loads((R/'bases.json').read_text())
 poses={}
 for lo,hi,anchor in [(1477,1530,1503),(1530,1584,1556),(1585,1716,1661)]:
  base=np.vstack((np.float64(b[str(anchor)]),[0,0,1]))
  tr=np.array([f[str(n)] for n in range(lo,hi)])
  centres=tr@np.array([960,540,1])
  sv=gaussian_filter1d(centres,1.5,axis=0)
  for j,n in enumerate(range(lo,hi)):
   if n<1584:
    # Lock the horizon. Preserve the gently accelerating vertical truck.
    x=sv[j,0]
    y=centres[j,1]
    tr[j]=np.array([[1,0,x-960],[0,1,y-540]])
   if 1713<=n:
    x,y=[(961.06,499.9),(961.1,498.26),(961.16,496.50)][n-1713]
    scale=1.-(n-1661)*.00026
    tr[j]=np.array([[scale,0,x-960*scale],[0,scale,y-540*scale]])
   poses[n]=tr[j]@base
 poses[1584]=np.float64(b['1584'])
 return poses
def reduce(im,scale):
 return c.resize(im,(round(im.shape[1]/scale),round(im.shape[0]/scale)),interpolation=c.INTER_AREA)
def hom(m):return np.vstack([m,[0,0,1.]])
def panel(n):
 if n<1530:return 'west'
 if n<1584:return 'east'
 return 'wide'
boxes={'west':(-108,69,862,690,2.07),'east':(1120,70,1958,648,2.414),'wide':(-39,55,1960,1024,1.212)}
def spec(k):
 x,y,x1,y1,s=boxes[k]
 return np.array([[s,0,-s*x],[0,s,-s*y]]),(round((x1-x)*s),round((y1-y)*s))
def celpts(n):
 out=[]
 x,y,r,b=0,132,1920,948
 if n<1585:
  out.extend([(119,486,419,600),(1236,444,1645,621)])
 else:
  out.extend([(1179,415,1614,638)])
  if n<1645:out.append((985,118,1778,966))
  if n>1677:out.extend([(0,350,661,741),(976,348,1622,730)])
 return out
def allocate(name,ns):
 M,(w,h)=spec(name)
 accum=np.zeros((h,w,3),np.float32)
 weight=np.zeros((h,w),np.float32)
 bkg=R/f'under_{name}.png';tone=R/f'tone_{name}.png'
 for epoch in range(3):
  if epoch:avg=u8(accum/np.maximum(.0001,weight[:,:,None]))
  accum[:]=0;weight[:]=0
  for n in ns:
   p=sample(n)
   cm=motion()[n]
   # Normalised coordinates of the canvas beneath the camera.
   q=(M@np.linalg.inv(hom(cm)))
   im=c.warpAffine(p,q,(w,h),flags=c.INTER_CUBIC)
   a=np.zeros(p.shape[:2],np.uint8)
   a[137:944]=255
   # Mask fixed and fast-moving typography, hairline scratches and letter trails.
   for x,y,r,b in celpts(n):a[y:b,x:r]=0
   if n<1584:
    gray=c.cvtColor(p,c.COLOR_BGR2GRAY)
    bright=c.subtract(gray,c.medianBlur(gray,5))>29
    m=bright.copy();m[:,437:]=0
    a[c.dilate(m.astype('uint8'),np.ones((5,5),'uint8'))>0]=0
   # Early rapid zoom frames should contribute to the borders only.
   wgt=c.warpAffine(a,q,(w,h),flags=c.INTER_NEAREST).astype('float32')/255.
   if name=='wide':
    wgt*=1. if 1646<=n<1677 else .19
    if n<=1591 or n>=1710:wgt*=.44
   if epoch:
    err=c.cvtColor(c.absdiff(im,avg),c.COLOR_BGR2GRAY).astype(np.float32)
    wgt*=1./(1.+(err/(18. if epoch==1 else 10.))**2)
   accum+=im*wgt[:,:,None]
   weight+=wgt
  print(name,epoch,round((weight>.15).mean(),4),flush=True)
 avg=u8(accum/np.maximum(.0001,weight[:,:,None]))
 ok=u8(255*unit(weight*7))
 save(R/f'coverage_{name}.png',ok)
 save(R/f'mapped_{name}.png',np.dstack([avg,ok]))
 save(R/f'small_{name}.jpg',fit(avg,.433))
def cook():
 allocate('wide',list(range(1585,1644,4))+list(range(1645,1679,2))+list(range(1681,1715,4))+[1715])
 allocate('west',list(range(1477,1530,2)))
 allocate('east',list(range(1530,1584,2))+[1583])
if __name__=='__main__':cook()
