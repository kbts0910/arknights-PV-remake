"""Motion control surfaces. Clouds, bronze and masonry have separate perspective."""
from lens import *
def matrix_apply(f,p):
 return c.perspectiveTransform(np.float32(p).reshape(-1,1,2),np.float64(f))[:,0]
def time(n,j):
 t=age(n,j)/40.
 return np.float32([t,t*t,t*t*t])
def surface(S,Q,centres,sigma,neighbours=62):
 # Weighted local affine fit of the temporal coefficients. These values
 # define the movement of every control vertex of an armour panel.
 if len(centres)>110:
  return np.vstack([surface(S,Q,centres[i:i+110],sigma,neighbours) for i in range(0,len(centres),110)])
 d=S[None]-centres[:,None]
 r=np.sum(d*d,axis=2)
 k=min(len(S)-1,neighbours)
 nn=np.argpartition(r,k,axis=1)[:,:k]
 idx=np.arange(len(centres))[:,None]
 rr=r[idx,nn]
 delta=d[idx,nn]
 dx=delta[:,:,0]/sigma
 dy=delta[:,:,1]/sigma
 w=1./(1+rr/(sigma*sigma))**1.72
 w/=np.maximum(1.e-12,w.sum(axis=1,keepdims=True))
 a=np.stack([np.ones_like(dx),dx,dy],axis=2).astype('float64')
 # The ridge damps extrapolation in textureless and hidden margins.
 aa=np.einsum('mni,mnj,mn->mij',a,a,w)+np.diag([1.e-8,.041,.041])
 b=np.einsum('mni,mnk,mn->mik',a,Q[nn].reshape(len(nn),k,6),w)
 return np.float32(np.linalg.solve(aa,b)[:,0].reshape(-1,3,2))

class Rig:
 def __init__(self,j):
  self.j=j
  src=np.load(paths(j))
  self.domains=[]
  for k in range(len(src.files)//2):
   S=src['p'+str(k)]
   Q=src['q'+str(k)]
   self.domains.append((S,Q))
  self.active=contour(j)
  self.traces={}
 @lru_cache(maxsize=1200)
 def rough(self,k,n):
  S,Q=self.domains[k]
  target=S+np.einsum('i,nic->nc',time(n,self.j),Q)
  if n==REF[self.j]:return np.eye(3)
  # The curtain is a long plane seen from below. A free homography is
  # essential here. Constrain the more weakly textured sky at the edges.
  m,_=c.findHomography(S,target,c.RANSAC,1.75 if k==2 else 2.75)
  if m is None:
   f,_=c.estimateAffine2D(S,target);m=np.vstack([f,[0.,0.,1.]])
  return m
 @lru_cache(maxsize=6)
 def camera(self,k):
  a,b=clean(self.j)
  ids=[a]+list(range(a+3,b-1,3))+[b]
  points=np.float32([[x,y] for x in [0.,450.,960.,1460.,1920.] for y in [0.,305.,545.,816.]])
  pos=np.array([matrix_apply(self.rough(k,n),points)-points for n in ids])
  U=np.float64([time(n,self.j) for n in ids])
  keep=np.ones(len(ids))
  for _ in range(3):
   uu=U.T*keep[None,:]
   cs=np.linalg.solve(uu@U+np.diag([.0001,.0009,.018]),uu@pos.reshape(len(ids),-1))
   err=np.mean(np.abs((U@cs).reshape(pos.shape)-pos),axis=(1,2))
   keep=1./(1.+(err/1.4)**2)
  return points,cs
 @lru_cache(maxsize=1200)
 def H(self,k,n):
  points,cs=self.camera(k)
  target=points+(time(n,self.j)@cs).reshape(-1,2)
  m,_=c.findHomography(points,target,0)
  return m
 def bind(self,pts):
  p=np.ascontiguousarray(pts,dtype='float32').reshape(-1,2)
  key=hash(p.tobytes())
  if key not in self.traces:
   S,Q=self.domains[0]
   self.traces[key]=surface(S,Q,p,38. if not self.j else 25.,74 if not self.j else 48)
  return self.traces[key]
 def project(self,pts,n,k=0):
  p=np.float32(pts).reshape(-1,2)
  if k:return matrix_apply(self.H(k,n),p)
  return p+np.einsum('i,nic->nc',time(n,self.j),self.bind(p))
 def bronze(self,n,soft=0):
  return poly(self.project(self.active,n),soft)
 def curb(self,n,soft=0):
  if not self.j:return np.zeros((816,1920),'float32')
  return poly(self.project(roofline(),n,2),soft)
 def panels(self,n):
  sky=self.H(1,n)
  fence=self.H(2,n) if self.j else np.eye(3)
  return sky,fence

def report():
 for j in (0,1):
  rig=Rig(j)
  a,b=clean(j)
  spans=[]
  for n,pic in frames([a,(a+REF[j])//2,REF[j],(REF[j]+b)//2,b]):
   print('RIG',j,n,flush=True)
   for k,(S,Q) in enumerate(rig.domains):
    q=rig.project(S,n,k)
    tv=S+np.einsum('i,nic->nc',time(n,j),Q)
    diff=np.linalg.norm(q-tv,axis=1)
    print(GROUPS[k],len(S),np.round(np.percentile(diff,[50,85,99]),2),flush=True)
   c.polylines(pic,[np.int32(np.round(rig.project(rig.active,n)))],True,(123,231,45),1,c.LINE_AA)
   if j:c.polylines(pic,[np.int32(np.round(rig.project(roofline(),n,2)))],True,(155,237,25),1,c.LINE_AA)
   save(R/('Rig%d.jpg'%n),pic[:,550:1568] if not j else pic)
   spans.append(fit(pic,.39))
  save(R/('Depth%d.jpg'%j),np.vstack(spans))
if __name__=='__main__':report()
