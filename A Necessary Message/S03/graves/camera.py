"""Estimate the push-in from stable stone, wood and wire detail only."""
from Studio.source import *
D=ROOT/'S03/graves'
R=D/'review'
F0=1124
def source(ids):
 for n,a in grab(ids,False):yield n,a[132:948].copy()
def prep(a):
 l=a[:,:,1].astype('float32')
 return u8(l*2.+(l-c.GaussianBlur(l,(9,9),2.1))*4.)
def seed(n):
 t=n-F0
 return np.array([[1+t*.00155,0.,-1.67*t],[0.,1+t*.00155,-1.12*t]])
def fit_camera():
 c.setRNGSeed(704)
 a=prep(next(source([F0]))[1])
 m=np.zeros(a.shape,np.uint8)
 m[350:777,627:1916]=255
 m[15:350,1011:1059]=255
 m[:,1002:1125]=0
 m[15:125,1035:1068]=255
 px=c.goodFeaturesToTrack(a,670,.0009,13,mask=m,blockSize=5)
 rows=[]
 for n,b in source(range(1115,1222)):
  g=prep(b)
  init=seed(n)
  q=c.transform(px,init)
  q,st,err=c.calcOpticalFlowPyrLK(a,g,px,q,winSize=(37,37),maxLevel=2,
    criteria=(c.TERM_CRITERIA_EPS|c.TERM_CRITERIA_COUNT,19,.012),flags=c.OPTFLOW_USE_INITIAL_FLOW)
  ok=(st[:,0]>0)&(err[:,0]<24)
  pts=px[ok]
  if len(pts)<5:
   rows.append([n,*init.reshape(6),0,0,len(pts)]);continue
  affine,valid=c.estimateAffinePartial2D(pts,q[ok],method=c.RANSAC,ransacReprojThreshold=1.75,maxIters=2048,confidence=.998)
  if affine is None:
   rows.append([n,*init.reshape(6),0,0,len(pts)]);continue
  r=c.transform(pts,affine)-q[ok]
  idx=valid[:,0]>0
  rows.append([n,*affine.reshape(6),np.sqrt((r[idx]**2).mean()),idx.sum(),len(pts)])
 np.savetxt(R/'camera.csv',rows,fmt='%.6f',delimiter=',')
if __name__=='__main__':fit_camera()
