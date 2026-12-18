"""Sun crossing the snow. Working coordinates in the 1920 x 816 gate."""
from Studio.layers import *
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as curve
from scipy.ndimage import gaussian_filter1d
D=ROOT/'S14/sun'
A=D/'art';S=D/'study'
for folder in (S,A):folder.mkdir(parents=True,exist_ok=True)
START=4895;END=5114;REF=4968
@lru_cache(1)
def film():return footage(START,END,(0,-124,1920,816))
def frame(n):return film()[n-START]
def grey(q):return c.cvtColor(q,c.COLOR_BGR2GRAY)
def ease(x,a,b):
 v=unit((x-a)/(b-a));return v*v*(3.-2.*v)
def timing():
 prev=None;data=[]
 for n in range(START,END):
  q=frame(n)
  y=grey(q)
  d=c.absdiff(q,prev) if prev is not None else q
  region=y[:,1034:1254]
  bright=region>max(182.,.96*region.max())
  h,w=np.where(bright)
  sun=(w.mean()+1034,h.mean(),len(w)) if len(w) else (-1,-1,0)
  if n in (4895,4896,4898,4900,4901,4904,4907,4909,4911,4915,4919,4922,4927,4936,4941,4952,4959,4968,4976,4990,5000,5014,5025,5037,5050,5063,5075,5087,5100,5108,5113):
   save(S/f'field_{n}.jpg',q)
  data.append([n,d.mean(),(d>5).mean(),y.mean(),y.std(),*sun,*q[690:790,170:840].mean((0,1))])
  prev=q
 np.savetxt(S/'timing.csv',np.array(data),fmt='%.6f',delimiter=',',header='n,d,change,avg,sigma,x_sun,y_sun,area,snowB,snowG,snowR')
def montage():
 for tag,ids in (('entrance',range(4895,4919,2)),('main',range(4911,5114,9))):
  rows=[]
  for n in ids:
   q=frame(n)
   tile=fit(q,.223)
   c.putText(tile,str(n),(12,24),0,.68,(85,205,255),1,c.LINE_AA)
   rows.append(tile)
  rows.extend([np.zeros_like(tile)]*(-len(rows)%3))
  save(S/(tag+'.jpg'),np.vstack([np.hstack(rows[i:i+3]) for i in range(0,len(rows),3)]))
def center():
 out=[]
 for n in range(4910,5114,6):
  a=frame(n)
  q=a[:,815:1115]
  g=grey(q)
  # Find the darkest cluster over the warm middle tones.
  k=(g<37)&(np.abs(np.arange(300)-147)<82)[None,:]
  k[:8]=False;k[-3:]=False
  w=c.GaussianBlur(k.astype('float32'),(0,0),9.)
  v,u=divmod(w.argmax(),300)
  x,y=int(u),int(v)
  m=c.getRectSubPix(q,(288,328),(150.,float(y)))
  c.putText(m,str(n),(10,23),0,.68,(69,194,233),1,c.LINE_AA)
  out.append(m)
 out.extend([np.zeros_like(m)]*(-len(out)%6))
 save(S/'figs.jpg',np.vstack([np.hstack(out[i:i+6]) for i in range(0,len(out),6)]))
if __name__=='__main__':
 timing();montage();center()
