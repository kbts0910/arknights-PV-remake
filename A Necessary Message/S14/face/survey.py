"""Aperture, head and background registration. The origin is the full frame."""
import sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'S14/gold'))
from Studio.layers import *
from painter import coords,smooth,poly,blur,spread,shrink,encode,carry,shade_fade
from thermal import interpolate,normalized,slope,zoom,tensor,grid
F=BASE/'study'
A=BASE/'art'
M=BASE/'material'
C=BASE/'camera'
for p in (F,A,M,C):p.mkdir(exist_ok=True)
P=np.float32
LO,HI=5297,5374
LENS=np.s_[256:824,:]
def one(n):return next(grab([n],False))[1]
def gray(im):return c.cvtColor(im,c.COLOR_BGR2GRAY)
def survey():
 before=None
 blocks=[(0,0,423,556),(445,108,742,428),(758,50,1028,266),(1031,71,1176,243),(1175,49,1436,543),(1433,0,1920,554)]
 rows=[]
 for n,img in grab(range(LO-1,HI+3),False):
  y=gray(img)
  lp=y.mean(1)
  high=np.flatnonzero(lp>25)
  if not high.size:high=np.array([0])
  p=y[262:818]
  if n==5302:ref=p.copy()
  if before is None:before=p.copy()
  u=0.;v=0.
  row=[n,high.min(),high.max(),lp.mean(),lp[140:152].mean(),lp[261],lp[262],lp[817],lp[818],c.absdiff(before,p).mean()]
  if 5302<=n<=5374:
   mask=np.ones((556,1920),np.uint8)
   mask[210:341,:]=0
   a=c.goodFeaturesToTrack(ref,2240,.001,9.,mask=mask)
   b,ok,err=c.calcOpticalFlowPyrLK(ref,p,a,None,winSize=(27,27),maxLevel=3)
   x,y=a[:,0,:].T
   diff=b[:,0,:]-a[:,0,:]
   for l,t,r,d in blocks:
    q=diff[(x>=l)&(x<=r)&(y>=t)&(y<=d)&(ok[:,0]>0)&(err[:,0]<22)]
    row.extend(np.median(q,0) if q.size else [0.,0.])
  else:row.extend([0.]*12)
  rows.append(row)
  if n%5==0 or n<5305 or n>=5371 or row[9]<.35:
   print(n, np.round(row[1:10],1),np.round(row[10:],1),flush=True)
  before=p
 np.savetxt(C/'camera.csv',rows,fmt='%.6f',delimiter=',',header='frame,high1,high2,luma,bar,edge261,edge262,edge817,edge818,movement,west_dx,west_dy,bang_dx,bang_dy,face_dx,face_dy,iris_dx,iris_dy,lock_dx,lock_dy,east_dx,east_dy')
if __name__=='__main__':survey()
