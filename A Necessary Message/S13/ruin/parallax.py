"""Separate dominant camera motion from the suspended, differently focused fragments."""
from probe import *
REF=dict(crown=4550,handle=4577,scarlet=4587,splinter=4607,storm=4644,grip=4676,earth=4685,sun=4701,fallen=4754)
def trackplane(im):
 # Local detail allows a travelling fire shutter across a held body.
 b,g,r=c.split(im)
 gray=c.cvtColor(im,c.COLOR_BGR2GRAY)
 light=c.GaussianBlur(gray,(0,0),4.)
 detail=u8(136.+3.7*(gray.astype('float32')-light))
 paper=(b>133)&(g>161)&(r>211)
 residue=np.uint8((r>136)&(c.subtract(r,g)>67)&(c.absdiff(g,b)<16))
 gate=255.*(1.-c.dilate(np.uint8(paper|residue),np.ones((13,13),'uint8')))
 return detail,np.uint8(gate)
def adjacent(src,dst):
 p=c.goodFeaturesToTrack(src[0],1250,.003,7,mask=src[1],blockSize=5)
 if p is None or len(p)<8:return None
 params=dict(winSize=(23,23),maxLevel=4,criteria=(3,14,.025))
 q,status,err=c.calcOpticalFlowPyrLK(src[0],dst[0],p,None,**params)
 bp,back,_=c.calcOpticalFlowPyrLK(dst[0],src[0],q,None,**params)
 good=np.nonzero(status.ravel()*back.ravel()*(np.linalg.norm(bp-p,axis=2).ravel()<.9))[0]
 p=p.reshape(-1,2)[good]*2.
 q=q.reshape(-1,2)[good]*2.
 if len(p)<8:return None
 M,keep=c.estimateAffinePartial2D(p,q,method=c.RANSAC,ransacReprojThreshold=2.25,maxIters=350,confidence=.998,refineIters=9)
 if M is None:return None
 diff=q-p@M[:,:2].T-M[:,2]
 return M,[int(len(p)),int(keep.sum()),float(np.percentile(np.linalg.norm(diff,axis=1),50)),float(np.percentile(np.linalg.norm(diff,axis=1),90))],p,q
def homogeneous(A):return np.vstack([A,[0.,0.,1.]])
def project(p,M):return np.float32(p).reshape(-1,2)@M[:,:2].T+M[:,2]
def scanmotion():
 old=None;mats={};sz={};flows={};diag=[]
 for n,img in frames([n for n,e in takes()]):
  now=trackplane(fit(img,.5))
  pair=adjacent(old,now) if n not in STARTS else None
  if pair is None:
   A=np.eye(3)[:2];stats=[0]*4
  else:
   A,stats,p,q=pair
   flows[str(n)]=np.column_stack([p,q])
  mats[n]=A
  diag.append([n,*A.ravel(),*stats])
  if (n%9==0 or stats[1]<80 or n in STARTS or (n-1) in STARTS):print(n,np.round(A[0],3),round(A[1,2],3),np.round(stats,2),flush=True)
  old=now
 for name,(lo,hi) in CUTS.items():
  ref=REF[name]
  lens={lo:np.eye(3)}
  for n in range(lo+1,hi+1):
   lens[n]=homogeneous(mats.get(n,np.eye(3)[:2]))@lens[n-1]
  inv=np.linalg.inv(lens[ref])
  for n in lens:sz[n]=(lens[n]@inv)[:2].tolist()
  print(name,'start',np.round(sz[lo][0],3),round(sz[lo][1][2],3),'end',np.round(sz[hi][0],3),round(sz[hi][1][2],3))
 np.savez_compressed(R/'flow.npz',**flows)
 np.savetxt(R/'parallax.csv',diag,delimiter=',',fmt='%.5f',header='frame,cos,sin,x,nsin,d,y,found,accepted,median,upper',comments='')
 (D/'projection.json').write_text(json.dumps(sz),encoding='utf8')
if __name__=='__main__':scanmotion()
