"""Silhouette constraints and perspective foot locking for a pair of articulated boots.
The normal system is rebuilt from the visibility of both limbs after every update."""
from .block import *
from scipy.spatial import cKDTree
from pathlib import Path
DIR=Q/'joint'
DIR.mkdir(exist_ok=True)
X0=548
WID=778
HEIGHT=816
# Keep data in a padded region so edge constraints at the top are not treated as geometry.
def mask(n):
 b,g,r=c.split(sample(n)[:,X0:X0+WID].astype('int16'))
 x=np.arange(b.shape[1])+X0
 if n<2418:
  q=((b-g>9)&(b>41)&(r<72)&(b<125)&(g<93))
  if n<=2407:q=((b-g>7)&(b>33)&(r<58)&(b<103)&(g<70))
  q&=(x>623)&(x<1200)
  if n<2414:q&=(x>645)&(x<1139)
 else:
  q=(b-g>5)&(g<94)&(r<94)&(b<126)
 q=c.morphologyEx(q.astype('uint8'),c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(9,13)))
 count,idx,stat,cen=c.connectedComponentsWithStats(q)
 keep=(stat[:,4]>173).astype('uint8');keep[0]=0
 return keep[idx]
def lift(p,n):
 # Shift forward-stance toe yaw toward the line of travel. Match the natural
 # rotation of each foot throughout the passing pose.
 p=p.copy()
 a,b=p[0],p[1]
 for j in (0,1):
  x,y,scale,roll,yaw,bend,sway,turn=p[j]
  w=(.58 if roll<20 else .92)
  p[j,4]=yaw*w+(x-960.)*.019*(1.-w)
  p[j,6]=sway*.64
  if roll<7:
   p[j,4]=yaw*.32+(x-960.)*.018
   p[j,5]=bend+1.
 if n<2418:
  p[1,0]+=np.interp(n,[2394,2402,2407,2410,2414,2418],[1,2,8,7,8,3])
  p[1,6]=np.interp(n,[2394,2406,2412,2416,2419],[4.,6.,5.,6.,7.])
  p[1,7]=np.interp(n,[2394,2404,2413,2418],[-1.,0.,3.,4.])
  p[1,2]*=1.014
 if 2419<=n<=2426:
  p[1,0]+=np.interp(n,[2419,2422,2425,2426],[6.,28.,0.,0.])
  p[1,1]+=np.interp(n,[2419,2420,2422,2424,2426],[0.,28.,54.,27.,0.])
  p[1,7]=np.interp(n,[2419,2422,2425,2426],[7.,3.,0.,-1.8])
  p[1,4]=np.interp(n,[2419,2423,2426],[-12.,-6.,-1.])
 if 2441<=n<=2452:
  p[0,1]+=np.interp(n,[2441,2444,2446,2448,2452],[0.,18.,12.,-2.,0.])
  p[0,7]=np.interp(n,[2441,2444,2446,2448,2452],[-4.,-6.,-6.,-2.,0.])
  p[0,4]=np.interp(n,[2441,2444,2446,2448,2452],[10.,14.,11.,1.,-4.])
 if 2463<=n<=2478:
  p[1,7]=np.interp(n,[2463,2465,2468,2471,2473,2477],[0.,3.,7.,6.,1.,-1.])
  p[1,0]+=np.interp(n,[2463,2466,2469,2471,2474],[0.,14.,8.,6.,0.])
  p[1,1]+=np.interp(n,[2463,2467,2471,2474,2477],[1.,18.,15.,41.,0.])
  p[1,6]=np.interp(n,[2463,2467,2470,2473,2477],[6.,4.,3.,0.,0.])
  p[1,4]=np.interp(n,[2463,2467,2470,2473,2477],[-2.,-9.,-10.,-4.,1.])
 return p
def edges(m):
 edge=c.subtract(m,c.erode(m,np.ones((3,3),'uint8')))
 Y,X=np.where(edge)
 k=(Y>2)&(Y<HEIGHT-3)&(X>7)&(X<WID-7)
 Y=Y[k];X=X[k]
 # Approximate outward normals by the local occupancy gradient.
 w=c.GaussianBlur(m.astype(np.float32),(9,9),1.7)
 dy,dx=np.array([w[Y-1,X]-w[Y+1,X],w[Y,X-1]-w[Y,X+1]])
 amp=np.maximum(.00001,np.hypot(dx,dy))
 return np.stack([X,Y],1),np.stack([dx/amp,dy/amp],1)
def features(points,normals):
 return np.concatenate((points,normals*9.),1)
@functools.lru_cache(2)
def fig(side):
 a=model(bool(side))
 idx=a.parts[0][1]
 # Skin is a separate visibility class. Cross-lacing belongs to the boot class.
 vals=np.zeros((len(a.P),3),np.float32)
 for nm,i,j in a.parts:
  vals[i:j,0]=0. if nm=='08 Calf' else 255.
  vals[i:j,1]=side*255.
 return a,vals
def solvevis(cur):
 m0,c0=fig(0);m1,c1=fig(1)
 p=pose(m0,cur[0]);q=pose(m1,cur[1])
 v=np.vstack([p,q]);col=np.vstack([c0,c1])
 tri=np.vstack([m0.T,m1.T+len(p)])
 im,z=raster(v,col,tri,X0,0,1,WID,HEIGHT)
 m=np.ascontiguousarray((im[:,:,0]>=128).astype('uint8'))
 return m,z,im[:,:,1],p,q
def lift_controls(model,p):
 # Differentiate the vertex positions with respect to the eight controls.
 step=.001
 base=pose(model,p)
 dirs=[]
 for j in range(len(p)):
  q=p.copy();q[j]+=step
  dirs.append((pose(model,q)[:,:2]-base[:,:2])/step)
 return np.stack(dirs,2)
def jac(m,p,pts,v,depth):
 # Depth disambiguates the nearby stem, farther boot and crossing laces.
 img=np.column_stack([pts[:,0]+X0+.5,pts[:,1]+.5,depth*.58])
 R=v.copy();R[:,2]*=.58
 tree=cKDTree(R)
 d,ix=tree.query(img,k=4,workers=1)
 w=1./np.maximum(.2,d)**1.6
 w/=w.sum(1,keepdims=True)
 dx=lift_controls(m,p)
 return np.einsum('ak,akbc->abc',w,dx[ix],optimize=True)
def constrain(p,side,n):
 # Limit ground penetration. The heel may enter the snow bed 3 to 6 millimetres.
 if touch(n,side):
  p[2]=scale_ice(p[1]-2.)
  p[3]=min(1.8,max(-13.,p[3]))
  p[7]=np.clip(p[7],-1.6,1.6)
 elif n>=2400:
  m=fig(side)[0]
  z=deform(m,p)[:,2].min()
  if z<-PLANE-7:
   p[2]*=min(1.04,(-z)/(PLANE+7.))
 return p
def refine(n,loops=13,prior=None):
 base=lift(guess(n),n) if prior is None else np.array(prior)
 cur=base.copy()
 target=mask(n)
 xy0,n0=edges(target)
 goal=features(xy0,n0);tree=cKDTree(goal)
 for cycle in range(loops):
  mat,Z,side,*vertices=solvevis(cur)
  xy,N=edges(mat);rep=features(xy,N)
  d,ix=tree.query(rep,workers=1)
  # Include the reverse correspondences as the pose converges.
  reverse,jx=cKDTree(rep).query(goal,workers=1)
  XX,YY=xy.T
  P=side[YY,XX]
  for j in range(2):
   origin=base[j];q=cur[j]
   belongs=(P>=128)==bool(j)
   ind=np.where(belongs)[0]
   if len(ind)<40:continue
   Der=jac(fig(j)[0],q,xy[ind],vertices[j],Z[YY[ind],XX[ind]])
   tang=np.einsum('ab,abc->ac',N[ind],Der)
   ds=np.sum((xy0[ix[ind]]-xy[ind])*N[ind],axis=1)
   cap=np.interp(cycle,[0,loops*.45,loops],[36.,20.,11.])
   w=1./(1.+(d[ind]/cap)**2)
   reverse_id=np.where(belongs[jx]&(reverse<cap*2.5))[0]
   pointer=np.full(len(rep),-1,dtype='int32');pointer[ind]=np.arange(len(ind))
   jk=pointer[jx[reverse_id]]
   rhs=np.sum((xy0[reverse_id]-xy[ind[jk]])*N[ind[jk]],axis=1)
   w2=.52/(1.+(reverse[reverse_id]/cap)**2)
   if n<2418:w2*=.58
   J=np.vstack((tang,tang[jk]))
   y=np.r_[ds,rhs];w=np.r_[w,w2]
   lock=touch(n,j)
   # Relative weight by uncertainty of initial pose, in mm, degrees and pixels.
   if lock:
    scales=np.array([9,10,.04,2.7,5.,8.,5.,2.9])
   else:
    scales=np.array([24,34,.088,10.,8.,10.,7.,5.])
   if n<2418:scales*=.59
   if n<2409:scales*=.64
   if prior is not None:scales*=.60
   lam=(np.sqrt(1300.)*3.8/scales)**2
   norma=(J.T*w)@J+np.diag(lam)
   delta=np.linalg.solve(norma,(J.T*w)@y+lam*(origin-q))
   q+=np.clip(delta,-scales*.5,scales*.5)*.83
   constrain(q,j,n)
 out=solvevis(cur)[0]
 diff=(target!=out).sum()
 start=solvevis(base)[0]
 return cur,[int((start!=target).sum()),int(diff),round(float(diff/np.maximum(1.,target.sum())),4)]
def one(n):
 if n in (2417,2442,2466):return
 out=DIR/f'p{n}.npy'
 if out.exists():return
 t,d=refine(n)
 np.save(DIR/f'p{n}.npy',t)
 print(n,d,flush=True)
def trials(frames):
 for n in frames:one(n)
 diagnostic(frames,lambda n:np.load(DIR/f'p{n}.npy'),'icp')
if __name__=='__main__':
 if len(sys.argv)>1:
  a,b=map(int,sys.argv[1:3])
  for n in range(a,b):one(n)
 else:trials([2408,2414,2422,2427,2434,2440,2444,2449,2452,2460,2467,2474])
