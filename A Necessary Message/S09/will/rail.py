"""Recover vertex drift separately from the vertical pullback."""
from camera import *
def prep(v):
 z=np.full((H,W),246,np.uint8);z[132:948,265:1660]=plate(v)
 return z
def points(v):
 z=prep(v)
 allowed=np.zeros_like(z);allowed[153:908,336:1533]=255
 # Suppress the projected brush signature on the right of the painting.
 allowed[221:819,1295:]=0
 p=cv.goodFeaturesToTrack(z,1600,.005,8.2,mask=allowed,blockSize=6)
 return z,p
def correspond(ref,n,v):
 sample,p=ref
 m=guess(n)
 a=warp(prep(v),m,SIZE,True)
 settings=dict(winSize=(24,24),maxLevel=2,criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,26,.006),minEigThreshold=.00005)
 q,ok,err=cv.calcOpticalFlowPyrLK(sample,a,p,None,**settings)
 a,b,c=[t.reshape(-1,2) for t in (p,q,q)]
 valid=(ok.ravel()>0)&(err.ravel()<33)&(np.linalg.norm(a-b,axis=1)<14.)
 valid&=inside(transform(b,m),(334,154,1559,923))
 vpts=a[valid];wpts=transform(b[valid],m)
 model,yes=fit(vpts,wpts,1.14)
 return m,model,vpts,wpts,yes
def centered(s,delta):
 return view(s,(959.5-PIVOT[0])*(1.-s),delta)
def constrain(p,q):
 pp=p-[959.5,540.]
 x,y=pp.T;u,v=(q-[959.5,540.]).T
 d=np.column_stack([np.r_[x,y],np.r_[np.zeros(len(x)),np.ones(len(y))]])
 z=np.r_[u,v]
 weights=np.ones_like(z)
 for _ in range(4):
  s,dy=np.linalg.lstsq(d*weights[:,None],z*weights,rcond=None)[0]
  residual=np.linalg.norm(transform(p,centered(s,dy))-q,axis=1)
  w=1./(1.+(residual/.36)**2)
  weights=np.r_[w,w]
 return centered(s,dy)
def fit_all(a,b):
 ref=points(frame(N0));rows=[];tracks={}
 for n,v in grab(samples(range(a,b+1))):
  seed,m,p,q,ok=correspond(ref,n,v)
  if len(ok)<8 or ok.sum()<7:raise RuntimeError(n)
  cam=constrain(p[ok],q[ok]);d=q-transform(p,cam)
  if n==N0:cam=sr(1.)
  rows.append([n,*describe(cam),*describe(m),int(ok.sum()),*np.percentile(np.linalg.norm(d,axis=1),[50,85,95])])
  tracks[str(n)]=np.column_stack([p,d])
  if n%9==0 or n in (3549,3550,3618,3652,3656):
   print(n,*np.round(rows[-1][1:7],4),np.round(rows[-1][-3:],3),flush=True)
 np.savetxt(str(QA/('rail%d.csv'%a)),rows,delimiter=',',fmt='%.9f',header='n,scale,x,y,rotation,free_scale,free_x,free_y,free_rotation,valid,P50,P85,P95')
 np.savez_compressed(str(QA/('offsets%d.npz'%a)),**tracks)
def zip_data():
 sources=[np.loadtxt(str(QA/('rail%d.csv'%n)),delimiter=',') for n in (3549,3605)]
 data=np.vstack(sources)
 rows=[]
 for n in range(START,END+1):
  j=freeze(n)
  if j>3654:
   k=min(3661,j)-3654
   s=float(np.interp(3653,data[:,0],data[:,1]))-.000075*(1.+k)
   dy=float(np.interp(3654,data[:,0],data[:,3]))+.654*k
  else:
   s=float(np.interp(j,data[:,0],data[:,1]));dy=float(np.interp(j,data[:,0],data[:,3]))
  rows.append([n,*describe(centered(s,dy))])
 np.savetxt(str(D/'camera.csv'),rows,delimiter=',',fmt='%.9f',header='frame,scale,dx,dy,angle')
@lru_cache(1)
def transforms():
 rows=np.loadtxt(str(D/'camera.csv'),delimiter=',')
 return {int(row[0]):view(*row[1:]) for row in rows}
def camera(n):return transforms()[n]
def inspect():
 rects=[(401,120,711,434),(602,378,862,593),(821,187,1098,401),(856,379,1139,654),(836,670,1055,902),(1161,165,1379,383)]
 for name in ('offsets3549.npz','offsets3605.npz'):
  z=np.load(str(QA/name))
  for key in z.files:
   if int(key)%8 and int(key) not in (3549,3588,3644):continue
   c=z[key];row=[]
   for rect in rects:
    g=c[inside(c[:,:2],rect),2:]
    row.append('%.2f,%.2f'%tuple(np.median(g,0)) if len(g) else '--')
   print(key,*row)
if __name__=='__main__':
 if len(sys.argv)>1:fit_all(int(sys.argv[1]),int(sys.argv[2]))
 else:zip_data();inspect()
