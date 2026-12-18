"""Cross-shot coordinates and lens solves, independent of the overprinted type."""
from lens import *
SAMPLE=[2148,2176,2202,2204,2205,2233,2254,2266,2287,2314,2316,2319,2327,2360,2391]
def features(v):
 mask=np.zeros((H,W),'uint8')
 mask[140:940,5:-5]=255
 sift=cv.SIFT_create(6200,contrastThreshold=.022,edgeThreshold=12.)
 a,b=sift.detectAndCompute(gray(v),mask)
 pts=U([k.pt for k in a])
 d=np.sqrt(b/(b.sum(axis=1,keepdims=True)+.00001))
 return pts,d
def pairs(ref,new,ratio=.764):
 p,a=ref;q,b=new
 flann=cv.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=56))
 results=flann.knnMatch(a,b,k=2)
 m=[(r.queryIdx,r.trainIdx) for r,w in results if r.distance<w.distance*ratio]
 if not m:return U([]),U([])
 i,j=np.int32(m).T
 return p[i],q[j]
def inspect():
 refs={}
 for n,v in grab(SAMPLE):
  refs[n]=features(v)
  if n in [2176,2233,2287,2316,2360]:dump('ref_full'+str(n),v)
 selection=[(2176,2148),(2176,2202),(2176,2204),(2233,2205),(2233,2254),(2287,2266),(2287,2314),
 (2360,2316),(2360,2319),(2360,2327),(2360,2391),(2176,2287),(2202,2287),(2204,2287),
 (2233,2316),(2287,2316),(2314,2316),(2176,2360),(2204,2360),(2233,2360),(2254,2360),(2287,2360),(2314,2360)]
 sol={}
 for i,j in selection:
  p,q=pairs(refs[i],refs[j])
  if len(p)<3:print(i,j,len(p));continue
  m,k=fit(p,q,2.8)
  err=np.linalg.norm(transform(p,m)-q,axis=1)
  a=transform(U([[960.,540.]]),m)[0]
  sol[str(i)+'_'+str(j)]=np.column_stack((p,q,k,err))
  print(i,j,int(k.sum()),len(p),'res',round(float(np.median(err[k])),2),'s x y deg',np.round(parts(m),4),'center',np.round(a,1),flush=True)
 np.savez(str(QA/'cross.npz'),**sol)
if __name__=='__main__':inspect()
