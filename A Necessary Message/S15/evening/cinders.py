"""Across the sun. Associate the tiny dark marks by position and velocity.
We cannot establish a literal bird species from strokes this small. Retain
the unbroken tips and pinprick slivers as separate narrow trajectories."""
from optics import *
from scipy.optimize import linear_sum_assignment
AINK=D/'air'
AINK.mkdir(exist_ok=True)
TOKEN=(1096,454,1788,712)
X0,Y0,X1,Y1=TOKEN
def air_mask():
 y,x=np.indices((Y1-Y0,X1-X0),dtype='float32')
 y+=Y0;x+=X0
 h=np.minimum(skyline('LowPass',x),skyline('EastRidge',x))
 # Slight overlap at crests accommodates birds passing in front of a peak.
 return (y<h+3.)&(x>1115.)&(y>476.)
MASK=air_mask()
def read_marks(n):
 p=take(n,TOKEN).astype('float32')
 # Atmospheric glare nearly cancels in a short black-hat measurement.
 y=p[:,:,2]*.52+p[:,:,1]*.48
 d=c.morphologyEx(y,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(13,9)))-y
 high=d-c.GaussianBlur(d,(13,13),2.52)*.3
 alpha=np.interp(n,[5377,5571,5585,5598,5615],[1.,1.,.81,.53,.34])
 return p,d,np.where(MASK,high,0.),alpha
def find(n):
 p,raw,d,a=read_marks(n)
 labels,idx,stats,_=c.connectedComponentsWithStats((d>5.4*a).astype('uint8'),connectivity=8)
 comp=[]
 for k,(x,y,w,h,area) in enumerate(stats):
  if not k or w>25 or h>15 or area>132:continue
  block=np.s_[y:y+h,x:x+w]
  intensity=d[block]*(idx[block]==k)
  peak=intensity.max()
  if peak<10.8*a or intensity.sum()<17.*a:continue
  gy,gx=np.indices(intensity.shape,dtype='float32')
  u=x+X0+(intensity*gx).sum()/intensity.sum()
  v=y+Y0+(intensity*gy).sum()/intensity.sum()
  if v>min(skyline('LowPass',u),skyline('EastRidge',u))-4. and peak<18.:continue
  if v<532. and peak<16.*a:continue
  comp.append([n,u,v,w,h,area,peak,intensity.sum()])
 return comp
def detect():
 rows=[]
 for n in range(SCENERY,5610):
  m=find(n)
  rows.extend(m)
  if (n-SCENERY)%16==0:print(n,len(m),[tuple(np.rint(row[1:3]).astype(int).tolist()) for row in m],flush=True)
 np.savetxt(R/'flight_points.csv',np.array(rows),delimiter=',',fmt='%.5f')
 print('ink spots',len(rows))
if __name__=='__main__':detect()
