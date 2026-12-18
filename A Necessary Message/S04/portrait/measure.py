"""Estimate the camera from the drawing instead of the particles or the two lines of type."""
from source import *
REF=1412
SPAN=range(1327,1477)
HOLD=(1343,1368,1392,1417,1441,1465)
def fit(p,q,eps):
 m,h=cv.estimateAffinePartial2D(p,q,method=cv.RANSAC,ransacReprojThreshold=eps,maxIters=400,confidence=.992,refineIters=12)
 if m is None:return np.eye(2,3),np.zeros(len(p),bool)
 return m,h.ravel()>0
def transform(points,m):return points@m[:,:2].T+m[:,2]
def inside(points,rect):
 x,y=points.T;l,t,r,b=rect
 return (x>=l)&(x<=r)&(y>=t)&(y<=b)
PROBES={
 'eyes':(805,425,1104,519),'brow':(769,348,1120,430),'mouth':(872,523,1006,676),
 'neck':(791,658,1082,753),'hand':(925,837,1054,927),'jewel':(874,744,1076,829),
 'torsoL':(531,709,820,920),'torsoR':(1112,645,1361,919),
 'fringe':(837,151,1107,331),'hairL':(461,216,740,421),'hairR':(1143,236,1470,416),
 'strandL':(311,659,622,832),'loop':(1108,612,1303,817),
 'slash':(1514,554,1905,761),'hem':(1378,696,1544,921),'bird':(1215,150,1749,294),
 'left':(14,145,298,923),'right':(1637,149,1905,909),
 'branchL':(25,210,194,398),'branchR':(1645,193,1877,388)}
def track():
 base=cv.cvtColor(frame(REF),cv.COLOR_BGR2GRAY)
 pts=[]
 for z in range(3):
  for j in range(7):
   mask=np.zeros_like(base)
   l=round(j*W/7);r=round((j+1)*W/7)
   t=146+262*z
   mask[t:t+262,l:r]=255
   p=cv.goodFeaturesToTrack(base,110,.00085,9,mask=mask,blockSize=7)
   if p is None:continue
   pts.extend(p.reshape(-1,2))
 pts=np.float32(pts)
 central=inside(pts,(441,168,1377,909))
 side_text=(inside(pts,(0,392,760,684))|inside(pts,(1110,392,1920,684)))
 body=central&(~side_text)
 lower=inside(pts,(680,706,1360,921))
 x,y=pts.T
 independent=(~side_text)&(x>317)&(x<1711)
 meas=[];summary=[];tracks=[]
 for n,im in grab(SPAN):
  gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
  approx=1.0+np.interp(n,[1327,1332,1390,1412,1458,1476],[.121,.073,.014,0.,-.046,-.102])
  tx=np.interp(n,[1327,1332,1390,1412,1458,1476],[60,30,4,0.,2,4])
  ty=np.interp(n,[1327,1332,1390,1412,1458,1476],[22,10,4,0.,-16,-31])
  q0=np.float32((pts-[960.,490.])*approx+[960+tx,490+ty])
  q,ok,err=cv.calcOpticalFlowPyrLK(base,gray,pts,q0.copy(),winSize=(27,27),maxLevel=3,criteria=(3,12,.004),flags=cv.OPTFLOW_USE_INITIAL_FLOW)
  ok=ok.ravel()>0;err=err.ravel()
  err[~ok]=0.;q[~ok]=q0[~ok]
  valid=ok&(err< (26 if n<1333 else 16))&inside(q,(2,144,1917,936))
  good=body&valid
  m,mask=fit(pts[good],q[good],4 if n<1333 else 1.5)
  mp,mpk=fit(pts[good],q[good],20)
  full,h=cv.estimateAffine2D(pts[good],q[good],method=cv.RANSAC,ransacReprojThreshold=2.,maxIters=400,confidence=.992,refineIters=12)
  if full is None:full=m
  residual=q-transform(pts,m)
  dist=np.linalg.norm(residual,axis=1)
  cen=transform(np.float32([[960,490]]),m)[0]
  s=np.hypot(m[0,0],m[0,1]);a=np.degrees(np.arctan2(m[0,1],m[0,0]))
  meas.append([n,s,a,*cen,*m.flat,int(mask.sum()),np.median(dist[good]),np.mean(dist[good]<1),*full.flat])
  tracks.append(np.column_stack((q,err,dist,valid)))
  for k,(name,rect) in enumerate(PROBES.items()):
   useful=inside(pts,rect)&valid
   if useful.sum()<2:summary.append([n,k,0,0,0,0,0]);continue
   summary.append([n,k,useful.sum(),*np.median(residual[useful],axis=0),np.median(dist[useful]),np.mean(dist[useful]<1)])
  if (n-1327)%15==0:print(n,len(pts),np.round(meas[-1][1:5],4),mask.sum(),flush=True)
 names='n,s,angle,x,y,a,b,tx,c,d,ty,matched,mad,pct,a00,a01,atx,a10,a11,aty'
 np.savetxt(str(QA/'camera.csv'),meas,fmt='%.8f',delimiter=',',header=names)
 np.savetxt(str(QA/'probes.csv'),summary,fmt='%.5f',delimiter=',',header='n,id,npts,x,y,mad,pct')
 np.savez_compressed(str(QA/'optical.npz'),pts=pts,observations=U(tracks))
if __name__=='__main__':track()
