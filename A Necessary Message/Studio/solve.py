"""Multiplane camera solve based on matched pigment features. Coordinates are active aperture pixels."""
from .source import *
def tracks(old,new,mask=None,sz=27,step=10):
 pts=c.goodFeaturesToTrack(old,420,.005,step,mask=mask,blockSize=5)
 if pts is None or len(pts)<4:return np.empty((0,4))
 args=dict(winSize=(sz,sz),maxLevel=4,criteria=(3,29,.04))
 q,ok,loss=c.calcOpticalFlowPyrLK(old,new,pts,None,**args)
 r,ok2,loss2=c.calcOpticalFlowPyrLK(new,old,q,None,**args)
 take=(ok*ok2).ravel()&((np.linalg.norm((r-pts).reshape(-1,2),axis=1)<1.5)&(loss.ravel()<32))
 return np.hstack((pts.reshape(-1,2),q.reshape(-1,2)))[take>0]
def modes(p,maxmode=4,tol=1.7):
 answers=[]
 for _ in range(maxmode):
  if len(p)<3:break
  a,hit=c.estimateAffinePartial2D(p[:,:2].copy(),p[:,2:].copy(),ransacReprojThreshold=tol,confidence=.995)
  if a is None or hit.sum()<3:break
  r=p[hit.ravel()>0,:2]
  median=np.median(r,axis=0)
  spread=np.ptp(r,axis=0)
  answers.append((a,len(r),median,spread))
  p=p[hit.ravel()==0]
 return answers
def simplify(a,m=(960,280)):
 scale=np.linalg.norm(a[0,:2])
 angle=np.degrees(np.arctan2(a[0,1],a[0,0]))
 return [*(a@np.r_[m,1]-m),scale,angle]
def analyse():
 imgs=footage(740,1125)
 colors=[];columns=[]
 for n in range(812,1118):
  fr=imgs[n-740]
  red=flags(fr)
  L=c.cvtColor(fr,c.COLOR_BGR2GRAY)
  if n>812:
   modes1=modes(tracks(bef,red),1)
   msk=c.compare(bef,22,c.CMP_LT)
   q=tracks(gray,L,msk,step=15)
   modes2=modes(q)
   describe=lambda v:(' '.join([str(round(x,3)) for x in simplify(v[0])])+f' | {v[1]} xy'+' '.join(str(round(float(s))) for s in v[2]))
   if n%5==0 or n<825 or not modes1:print(n,'R',describe(modes1[0]) if modes1 else 'none','--', ' ; '.join(map(describe,modes2[:3])),flush=True)
   colors.append([n,*simplify(modes1[0][0]),modes1[0][1]] if modes1 else [n,0,0,1,0,0])
   columns.append(q)
  bef=red;gray=L
 np.savetxt(ROOT/'Session08/ribbon.csv',colors,fmt='%.6f',delimiter=',')
 np.savez(ROOT/'Session08/points.npz',**{str(n):p for n,p in enumerate(columns,813)})
if __name__=='__main__':analyse()