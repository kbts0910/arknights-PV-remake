"""Measure portrait placement and register the second camera move."""
from Studio.source import *
D=ROOT/'S05/standard'
R=D/'review'
PREV=ROOT/'S04'/'portrait'
REF=1760
BEGIN,END=1716,1897
def shot(n):return next(grab([n],False))[1]
def align():
 a=read(PREV/'review/clean.png')
 b=shot(REF)
 s=c.SIFT_create(nfeatures=1800)
 ka,da=s.detectAndCompute(a,None)
 kb,db=s.detectAndCompute(b,None)
 matched=c.BFMatcher().knnMatch(da,db,k=2)
 edges=[m for m,n in matched if m.distance<.73*n.distance]
 x=np.float32([ka[m.queryIdx].pt for m in edges])
 y=np.float32([kb[m.trainIdx].pt for m in edges])
 M,inlier=c.estimateAffinePartial2D(x,y,ransacReprojThreshold=2.)
 print(M,int(inlier.sum()))
 x,y=x[inlier.ravel()>0],y[inlier.ravel()>0]
 scale=np.sum((x-x.mean(0))*(y-y.mean(0)))/np.sum((x-x.mean(0))**2)
 offset=(y-scale*x).mean(0)
 print(scale,offset)
 P=np.column_stack((np.eye(2)*scale,offset))
 ta=c.warpAffine(a,P,(1920,1080),flags=c.INTER_AREA)
 save(R/'map.jpg',np.vstack([b[132:519,288:1152],ta[132:519,288:1152],u8(c.absdiff(b,ta)[132:519,288:1152]*1.5)]))
 np.savetxt(R/'previous.csv',P,fmt='%.8f',delimiter=',')
def travel():
 a=shot(REF)[:,:,1].copy()
 z=np.zeros(a.shape,'uint8')
 for x1,x2,y1,y2 in [(0,1920,151,412),(463,932,410,890),(1410,1912,581,901),(15,89,410,933),(1155,1623,596,732)]:
  z[y1:y2,x1:x2]=255
 pts=c.goodFeaturesToTrack(a,700,.0003,13,mask=z,blockSize=9)
 results=[]
 for n,b in grab(range(1716,1815),False):
  Y=b[:,:,1].copy()
  y=u8((Y.astype('float32')-10)*(a.std()/Y.std())+10)
  xy,vis,err=c.calcOpticalFlowPyrLK(a,y,pts,None,winSize=(25,25),maxLevel=3)
  ok=(vis.ravel()==1)&(err.ravel()<20)
  if ok.sum()<12:
   results.append([n,np.nan,np.nan,np.nan,0,0,0,0,0,Y.mean(),Y.std()])
   continue
  x=pts[ok,0,:];y=xy[ok,0,:]
  M,q=c.estimateAffinePartial2D(x,y,ransacReprojThreshold=.8)
  if M is None:continue
  valid=q.ravel()>0
  x=x[valid];y=y[valid]
  s=np.sum((x-x.mean(0))*(y-y.mean(0)))/np.sum((x-x.mean(0))**2)
  d=np.median(y-s*x,axis=0)
  e=np.linalg.norm(y-s*x-d,axis=1)
  results.append([n,s,*d,len(e),np.median(e),np.median((y-x)[:,1]),*np.percentile((y-x)[:,1],[5,95]),Y.mean(),Y.std()])
 np.savetxt(R/'travel.csv',results,delimiter=',',fmt='%.6f')
if __name__=='__main__':
 if (PREV/'review/clean.png').is_file():align()
 else:assert (R/'previous.csv').is_file(),'The registered F1412 anchor map is required'
 travel()
