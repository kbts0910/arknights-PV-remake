"""Measure the overhead dolly against the broken leaf armor, independently from near chips."""
from matter import *
from parallax import trackplane
LO,HI=CUTS['fallen']
ANCHOR=4754
def motion():
 src=full(ANCHOR)
 a,b=trackplane(src)
 gate=np.zeros(a.shape,'uint8')
 gate[49:-43,54:-64]=255
 for x,y,r in [(893,576,141),(267,528,134),(530,188,81),(1011,694,78),(368,936,67)]:c.circle(gate,(x,y),r,0,-1)
 p=c.goodFeaturesToTrack(a,1500,.001,13,mask=gate,blockSize=5)
 # The projection scan gives a starting position far closer than the
 # width of the moving lettering, even on the exposed edge frames.
 records={}
 detail=[];grid={}
 for n,img in frames([n for n,e in takes(LO,HI)]):
  aa,bb=trackplane(img)
  start=project(p,matrix(n)).reshape(-1,1,2).astype('float32')
  q,valid,e=c.calcOpticalFlowPyrLK(a,aa,p,start,winSize=(27,27),maxLevel=2,criteria=(3,18,.025),flags=c.OPTFLOW_USE_INITIAL_FLOW)
  m=Press(n,img).mask
  blind=grow(m,6)
  j,i=np.clip(np.rint(q[:,0,:].T).astype('int32'),0,[[1919],[1079]])
  ok=(valid[:,0]>0)&(blind[i,j]==0)&(e[:,0]<34.)
  x=p[ok,0];y=q[ok,0]
  good=x[:,1]>80
  zz=np.column_stack([x,y,e[ok,0]])
  grid[str(n)]=zz
  A,inliers=c.estimateAffinePartial2D(x,y,method=c.RANSAC,ransacReprojThreshold=1.35,maxIters=1100,confidence=.999,refineIters=15)
  keep=inliers.ravel()>0
  delta=y-project(x,A)
  d=np.linalg.norm(delta,axis=1)
  grouped=[]
  for l,t,r,b in [(0,0,704,456),(438,481,671,824),(704,0,1120,555),(935,398,1665,950),(285,836,1014,1080),(1218,200,1839,646)]:
   good=(x[:,0]>=l)&(x[:,0]<r)&(x[:,1]>=t)&(x[:,1]<b)
   if np.any(good):grouped.append(np.median(delta[good],axis=0))
   else:grouped.append([0.,0.])
  info=[n,len(x),int(keep.sum()),*np.percentile(d,[50,85,95]),*A.reshape(-1),*np.array(grouped).ravel()]
  detail.append(info)
  records[n]=A.tolist()
  if n+1 in HOLDS:records[n+1]=records[n]
  if n in [LO,4719,4730,4745,4754,4760,4762,4768,4782,4793,4809]:
   print(n,np.round(info[1:6],3),np.round(A,5),np.round(grouped,2),flush=True)
 np.savez_compressed(R/'trajectories.npz',**grid)
 (D/'dolly.json').write_text(json.dumps(records,sort_keys=True),encoding='utf8')
 np.savetxt(R/'dolly.csv',detail,delimiter=',',fmt='%.6f',
 header='n,total,kept,median,p85,p95,cos,sin,tx,nsin,cos2,ty,rockx,rocky,browx,browy,edgex,edgey,leafx,leafy,armx,army,slabx,slaby',comments='')
@lru_cache(None)
def dolly(n):return np.array(json.loads((D/'dolly.json').read_text())[str(n)])
def warpim(im,m,size=(1920,1080),mode=c.INTER_LINEAR):
 return c.warpAffine(im,m,size,flags=mode,borderMode=c.BORDER_REPLICATE)
def inspect():
 src=full(ANCHOR)
 boards=[]
 for n,pic in frames([4714,4730,4747,4760,4768,4780,4798,4809]):
  m=dolly(n)
  warped=warpim(src,m,mode=c.INTER_CUBIC)
  diff=c.absdiff(pic,warped)
  typ=Press(n,pic).mask
  diff[typ>0]=0
  q=fit(u8(diff.astype('float32')*3.8),.3125)
  c.putText(q,str(n),(7,24),0,.57,(67,124,188),1,c.LINE_AA)
  boards.append(q)
 save(R/'Airborne.jpg',np.vstack([np.hstack(boards[i:i+2]) for i in range(0,len(boards),2)]))
if __name__=='__main__':motion();inspect()
