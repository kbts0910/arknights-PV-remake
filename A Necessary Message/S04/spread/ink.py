"""Get letter contrast on a light table, separated from the registered board."""
from .stage import *
@functools.lru_cache(4)
def painted(k):return read(R/f'artist_{k}.png')
def photo(n,region=None):
 k=panel(n)
 m=motion()[n]@np.linalg.inv(hom(spec(k)[0]))
 if region is None:region=(0,0,1920,1080)
 x,y,w,h=region
 m[:,2]-=[x,y]
 return c.warpAffine(painted(k),m,(w,h),flags=c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
def field(n,rect):
 u,v,w,h=rect
 bg=photo(n,rect)
 ref=sample(n)[v:v+h,u:u+w]
 return bg,ref
def value(k):return c.cvtColor(k,c.COLOR_BGR2GRAY).astype(np.float32)
def charcoal(bg,ref,i=10):
 dark=value(ref);base=value(bg)
 op=unit((base-dark-3.)/np.maximum(base-i-4.,9.))
 op*=unit((base-13.)/16.)
 # The brightest edges of the board are deliberately ignored.
 op*=unit((np.maximum(74.,base*.83)-dark)/23.)
 return op
def chalk(bg,ref):
 a=value(bg);b=value(ref)
 return unit((b-a-11.)/np.maximum(234.-a,19.))*unit((b-81.)/42.)
def strip():
 roi=(935,133,817,814)
 for n in range(1585,1648):
  bg,ref=field(n,roi)
  mask=charcoal(bg,ref)
  mask[:,:14]=0
  rows=mask.sum(1)
  import scipy.signal as sg
  peaks=sg.find_peaks(c.GaussianBlur(rows[:,None],(1,131),24).ravel(),distance=191,prominence=8)[0]
  if n%3==0 or n<=1590 or n>=1638:
   print(n,(peaks+133).tolist(),np.percentile(rows,[75,98]).round().astype(int),flush=True)
  save(R/'black'/f'r{n}.png',u8(mask*255))
 for n in range(1680,1716):
  box=(0,381,1920,320)
  bg,ref=field(n,box)
  mask=charcoal(bg,ref)
  import scipy.ndimage as nd
  spans=mask.sum(0)
  peaks=nd.label(spans>17)[0]
  if n%2==0 or n>=1713:
   ys=np.where(mask.sum(1)>42)[0]
   print('f',n, list((ys[[0,-1]]+381).astype(int)) if len(ys)>1 else '--',[(i.start,i.stop) for (i,) in nd.find_objects(peaks) if i.stop-i.start>=9],flush=True)
  save(R/'black'/f's{n}.png',u8(mask*255))
 for ns in ((1585,1586,1588,1592,1601,1610,1620,1632,1641,1644),(1680,1681,1682,1683,1684,1685,1686,1687,1688,1689,1690,1691,1692,1693,1696,1708)):
  s=ns[0]==1680
  q=[]
  for n in ns:
   mat=read(R/'black'/f'{"s" if s else "r"}{n}.png')
   c.putText(mat,str(n),(12,55),0,1.5,210,3)
   q.append(fit(mat,.288 if s else .38))
  cols=2 if s else 5
  save(R/f'black_{ns[0]}.jpg',np.vstack([np.hstack(q[i:i+cols]) for i in range(0,len(q),cols)]))
if __name__=='__main__':strip()
