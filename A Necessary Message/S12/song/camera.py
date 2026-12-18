"""Register three framings of a continuous painting, in F4310 coordinates."""
from entry import *
sys.path.insert(0,str(PROJECT))
from Studio.layers import Scene,state
def scene(parts,h=H,origin=0,bg=0):
 return Scene([D/(k+'.json') if isinstance(k,str) else k for k in parts],origin=origin,h=h,bg=bg)
NEAR=range(4328,4379)
MID=range(4376,4417)
WIDE=range(4417,4521)
STAGES={'A':NEAR,'B':MID,'C':WIDE}
MASTER={'A':4338,'B':4388,'C':4478}
def stage(n):return 'A' if n<4378 else ('B' if n<4417 else 'C')
@lru_cache(1)
def prior():
 rows=np.loadtxt(str(FIRE/'camera/outer.csv'),delimiter=',')
 return {int(n):sr(s,x,y) for n,s,x,y,*_ in rows}
def hint(q,n):
 data=[(k,m) for k,m in prior().items() if k in STAGES[q]]
 pos=np.array([k for k,_ in data])
 c=np.column_stack([parts(m)[:3] for k,m in data])
 j=int(np.clip(np.searchsorted(pos,n),1,len(pos)-1))
 a,b=pos[j-1],pos[j]
 return sr(*(c[:,j-1]+(n-a)/(b-a)*(c[:,j]-c[:,j-1])))
def active(q,n,v):
 mask=np.full((H,W),255,np.uint8)
 if q=='A':
  if n>=4338:mask[:844,:332]=0
  mask[:981,850:1188]=0
  mask[:624,1087:1450]=0
  mask[:614,649:916]=0
  if n>=4376:mask[:,:403]=0
 elif q=='B':
  mask[:,:557]=0
  mask[451:595,1030:]=0
  if n<=4378:mask[:938,645:1424]=0
 else:
  b,g,r=cv.split(v.astype(U))
  if n<=4442:pr=(r-b>87.)&(r>168.)&(g<182.)
  else:pr=(r-b>58.)&(r>135.)&(g<198.)
  pr[:229]=False;pr[791:]=False
  mask[cv.dilate(pr.astype(np.uint8),None,iterations=6)>0]=0
  if n>=4508:mask[:,750:1100]=0
  mask[185:870,304:609]=0;mask[160:924,1250:1618]=0
 return mask
def channel(v,boost=False):
 q=gray(v)
 return cv.createCLAHE(clipLimit=1.5,tileGridSize=(12,8)).apply(q) if boost else q
def sift(q,n,v):
 mask=active(q,n,v)
 a=channel(v,True)
 wh=(1200,675)
 im=area(a,wh);m=area(mask,wh)
 find=cv.SIFT_create(nfeatures=2400,contrastThreshold=.012,edgeThreshold=18,sigma=1.45)
 k,d=find.detectAndCompute(im,m)
 points=(U([t.pt for t in k])+.5)*1.6-.5
 return points,d
def match(entry,cur):
 a,d=entry;b,e=cur
 if d is None or e is None:return np.empty((0,2)),np.empty((0,2))
 obj=cv.BFMatcher()
 pairs=obj.knnMatch(d,e,k=2)
 valid=[(m.queryIdx,m.trainIdx) for m,n in pairs if m.distance<n.distance*.751]
 return a[[i for i,_ in valid]],b[[j for _,j in valid]]
def solve(p,q,initial=None,mode='zoom'):
 if initial is None:
  if len(p)<5:return None,0,999.
  model,valid=fit(p,q,5.2)
  if valid.sum()<4:return None,0,999.
  initial=model
 x,y=p.T;x=x.astype(float);y=y.astype(float)
 A=np.zeros((len(p)*2,3))
 A[::2,0]=x;A[::2,1]=1.
 A[1::2,0]=y;A[1::2,2]=1.
 b=q.ravel().astype(float)
 errors=np.linalg.norm(q-transform(p,initial),axis=1)
 for i in range(4):
  weight=(1./(1.+(errors/max(.25,3.-i))**2)).repeat(2)
  if mode=='fixed':
   a=A[:,1:]
   d=b-A[:,0]*initial[0,0]
   step=np.linalg.lstsq(a*weight[:,None],d*weight,rcond=None)[0]
   origin=sr(initial[0,0],*step)
  else:
   vec=np.linalg.lstsq(A*weight[:,None],b*weight,rcond=None)[0]
   origin=sr(*vec)
  errors=np.linalg.norm(q-transform(p,origin),axis=1)
 valid=errors<3.2
 return origin,int(valid.sum()),(float(np.median(errors[valid])) if np.any(valid) else 99.)
def rough(q,a,b):
 anchor=MASTER[q]
 ref=sift(q,anchor,frame(anchor))
 rows=[];detail={}
 for n,v in grab(samples(range(a,b+1))):
  cur=sift(q,n,v)
  p,t=match(ref,cur)
  model,count,err=solve(p,t)
  position=chain(model,prior()[anchor]) if model is not None else hint(q,n)
  if not count or position[0,0]<hint(q,n)[0,0]*.78 or position[0,0]>hint(q,n)[0,0]*1.24:
   position=hint(q,n);count=0;err=999.
  rows.append([n,*parts(position)[:3],count,err])
  if n%6==0 or n in (4328,4375,4376,4377,4378,4416,4417,4418,4520) or count<9:
   print(q,n,*np.round(rows[-1][1:],4),flush=True)
  detail[str(n)]=np.column_stack([p,t])
 np.savetxt(str(QA/('rough_%s_%d.csv'%(q,a))),rows,fmt='%.9f',delimiter=',',header='n,scale,x,y,count,error')
 np.savez_compressed(str(QA/('points_%s_%d.npz'%(q,a))),**detail)
def fetch(part,group):
 return np.vstack([np.loadtxt(str(p),delimiter=',') for p in sorted(QA.glob(part+'_'+group+'_*.csv'))])
def inspect():
 for q in 'ABC':
  data=fetch('rough',q)
  y=data[:,3];x=data[:,2];s=data[:,1]
  for row in data:
   if int(row[0]) in prior() or row[4]<12 or row[5]>2.:
    print(q,int(row[0]),'pose',np.round(row[1:],3),'d',np.round(row[1:4]-parts(hint(q,row[0]))[:3],2))
if __name__=='__main__':
 if len(sys.argv)>1:rough(sys.argv[1],*map(int,sys.argv[2:]))
 else:inspect()
