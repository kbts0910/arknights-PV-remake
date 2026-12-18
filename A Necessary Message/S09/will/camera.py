"""Camera calibration on the painted panel. Coordinates refer to F3618."""
from art import *
PIVOT=U([951.,540.])
N0=3618
def view(scale,dx,dy,theta=0.):
 m=sr(scale,0.,0.,theta);m[:,2]=PIVOT+[dx,dy]-m[:,:2]@PIVOT
 return m
def describe(m):
 return np.array([parts(m)[0],*(transform(PIVOT,m)-PIVOT),parts(m)[3]])
def plate(v):
 a=gray(v[132:948,265:1660])
 # Diminish posterisation after the exposure starts to fall.
 av=a.astype(U);lo,hi=np.percentile(area(av,(155,91)),[2.,93.])
 return u8((av-lo)*245./max(float(hi-lo),7.)+4.)
def sift(v):
 a=plate(v)
 mask=np.zeros_like(a);mask[10:-10,61:-61]=255
 s=cv.SIFT_create(nfeatures=2250,nOctaveLayers=3,contrastThreshold=.019,edgeThreshold=13,sigma=1.33)
 k,d=s.detectAndCompute(a,mask)
 return U([q.pt for q in k])+U([265.,132.]),d
def match(z,w):
 a,d=z;b,e=w
 matcher=cv.BFMatcher()
 candidates=matcher.knnMatch(d,e,k=2)
 pts=[(k.queryIdx,k.trainIdx,k.distance) for k,j in candidates if k.distance<.72*j.distance]
 pa=a[[k[0] for k in pts]];pb=b[[k[1] for k in pts]]
 first,valid=fit(pa,pb,3.3)
 if valid.sum()>=7:
  p=pa[valid];q=pb[valid]
  model,accepted=fit(p,q,1.32)
  if accepted.sum()>7:first=model
  err=np.median(np.linalg.norm(transform(p,first)-q,axis=1))
  return first,int(valid.sum()),float(err),p,q
 return first,0,1000.,pa,pb
def survey():
 key=frame(N0);ref=sift(key)
 nums=[3549,3550,3551,3552,3554,3556,3559,3562,3566,3570,3575,3580,3586,3587,3588,3590,3595,3600,3605,3610,3615,3618,3620,3625,3630,3635,3639,3643,3646,3649,3651,3654,3656,3658]
 data=[];samples0={}
 for n,v in grab(nums):
  m,count,error,p,q=match(ref,sift(v))
  shift=describe(m)
  data.append([n,*shift,count,error])
  samples0[str(n)]=np.column_stack([p,q])
  print(n,count,*np.round([*shift,error],4),flush=True)
 np.savetxt(str(QA/'rough.csv'),data,delimiter=',',fmt='%.8f',header='frame,scale,dx,dy,rotation,matches,median')
 np.savez_compressed(str(QA/'matches.npz'),**samples0)
@lru_cache(1)
def roughdata():
 d=np.loadtxt(str(QA/'rough.csv'),delimiter=',')
 return d[(d[:,5]>11)&(d[:,6]<2.)]
def guess(n):
 d=roughdata()
 return view(*[np.interp(tick(n),[tick(x) for x in d[:,0]],column) for column in d[:,1:5].T])
def border():
 for n,v in grab([3549,3554,3588,3592,3618,3637,3646,3652,3656,3659,3660,3661,3664]):
  q=np.mean(v,axis=(1,2))
  print(n,' '.join(str(int(round(t))) for t in q[126:138]),' ',' '.join(str(int(round(t))) for t in q[942:954]))
if __name__=='__main__':
 if len(sys.argv)>1:border()
 else:survey()
