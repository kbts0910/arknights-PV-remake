"""Recover the sky, battlement, and camera heights independently.
Wall motion uses only buttresses and existing lamp pairs."""
from .study import *
PEAK=4855
HOLD=[4834,4859,4883,4885,4893,4894]
def number(n):return n-sum(n>=h for h in HOLD)
def range_(a=4811,b=4895):return [n for n in range(a,b) if n not in HOLD]
def repeat(n):
 while n+1 in HOLD:n+=1
 return n
def tone(q):
 # Green holds shadow detail better, red is sensitive to the lamp highlights.
 b,g,r=c.split(q)
 v=c.addWeighted(b,.55,g,.45,0)
 return v
def paper(n):
 q=frame(n)
 b,g,r=c.split(q)
 if 4858<=n<=4860 or n in (4884,4885) or n<4830:
  red=(r>78)&(r.astype('float32')-g>56.)&(g<139)
 else:red=False
 hot=(g>166)&(b>114)
 marked=(red|hot).astype('uint8')
 return marked
def photogravure(v):
 a=c.resize(v,(960,408),interpolation=c.INTER_AREA).astype('float32')
 b=c.GaussianBlur(a,(0,0),1.)
 y=c.GaussianBlur(b,(0,0),6.)
 h=b-y
 z=h/np.sqrt(1.5+c.GaussianBlur(h*h,(0,0),5.))
 return u8(118.+z*49.)
@lru_cache(4)
def setup(n):
 z=frame(n);foil=paper(n)
 x=photogravure(tone(z))
 foil=c.dilate(c.resize(foil,(960,408),interpolation=c.INTER_NEAREST),np.ones((16,16),'uint8'))
 return x,1-foil
def track(n,m):
 a,g=setup(n);b,h=setup(m)
 yy,xx=np.indices(a.shape)
 region=(yy>16)&(yy<393)&(xx>12)&(xx<943)
 result=[]
 ranges=[
  region&(yy<139),
  region&((xx<263)|(xx>717))&(yy>215),
  region&((xx<197)|(xx>775))&(yy>116)&(yy<260),
  region&(xx>311)&(xx<657)&(yy>60)&(yy<389)]
 for k,part in enumerate(ranges):
  p=c.goodFeaturesToTrack(a,930,.005,3.5,mask=(g*part),blockSize=5)
  if p is None:continue
  q,ok,e=c.calcOpticalFlowPyrLK(a,b,p,None,winSize=(21,21),maxLevel=3)
  v,back,err=c.calcOpticalFlowPyrLK(b,a,q,None,winSize=(21,21),maxLevel=3)
  j=(ok[:,0]>0)&(back[:,0]>0)&(np.linalg.norm(v-p,axis=-1)[:,0]<.84)&(e[:,0]<24)
  pts=p[j,0];nxt=q[j,0]
  active=h[np.clip(nxt[:,1].astype(int),0,407),np.clip(nxt[:,0].astype(int),0,959)]>0
  pts=2.*pts[active]+.5;nxt=2.*nxt[active]+.5
  if len(pts)<4:continue
  M,inliers=c.estimateAffinePartial2D(pts,nxt,ransacReprojThreshold=2.1,confidence=.99)
  if M is None:continue
  filt=inliers[:,0]==1
  d=np.median((nxt-pts)[filt],axis=0)
  x,y=M@np.array([960.,408.,1.])-[960.,408.]
  result.append([n,m,k,len(p),len(pts),filt.sum(),d[0],d[1],x,y,M[0,0],M[0,1]])
 return result
def survey():
 a=[]
 for n in range(4811,4884):
  if n%8==0:print(n,flush=True)
  for m in (n+1,n+3,n+7):
   if m>=4884:continue
   a.extend(track(n,m))
 np.savetxt(S/'features.csv',np.array(a),delimiter=',',fmt='%.6f',header='n,m,part,proposed,tracked,match,dx,dy,offsetX,offsetY,scale,angle')
def regress():
 a=np.loadtxt(S/'features.csv',delimiter=',')
 table=np.arange(4811,4884);L=len(table)
 rows=[]
 for j in range(4):
  box=a[a[:,2]==j]
  A=[];B=[];G=[]
  for n,m,k,num,ok,match,dx,dy,px,py,s,ang in box:
   v=np.zeros(L);v[int(n)-4811]=-1.;v[int(m)-4811]=1.
   A.append(v);B.append([dx,dy,px,py,(s-1.)*1000.,ang*1000.])
   G.append(min(1.,match/28.)*(.29+.71*match/ok)**1.25)
  pin=np.zeros(L);pin[PEAK-4811]=1.
  A.append(pin);B.append(np.zeros(6));G.append(100.)
  for i in range(1,L-1):
   v=np.zeros(L);v[i-1:i+2]=[1.,-2.,1.]
   A.append(v);B.append(np.zeros(6));G.append(.111)
  A=np.array(A);B=np.array(B);G=np.array(G)[:,None]
  w=G.copy()
  for _ in range(6):
   out=np.linalg.lstsq(A*w,B*w,rcond=None)[0]
   err=A@out-B
   raw=np.linalg.norm(err[:,:2],axis=1)
   f=np.sqrt(1./(1+(raw/1.1)**2))[:,None]
   f[len(box):]=1.
   w=G*f
  rows.append(out)
  print(j,len(box),np.median(np.abs(err[:len(box)]),axis=0).round(3),flush=True)
 r=np.column_stack([table,*rows])
 np.savetxt(S/'rail.csv',r,delimiter=',',fmt='%.5f')
if __name__=='__main__':
 if 'solve' not in sys.argv:survey()
 regress()
