"""Fit the light flakes to the camera and lift them away from the painted panels."""
from .rack import *
rests=np.array([1490,1514,1539,1563,1587,1612,1636,1661,1685,1709])
centres={'west':1502,'east':1555,'wide':1644}
def step(n):
 return n-int(np.searchsorted(rests,n,side='right'))
def drift(n,k=None):
 if k is None:k=panel(n)
 offset=step(n)-step(centres[k])
 vector=np.array([-.979,.596],np.float64)
 return vector*offset
def wave(n):
 m=motion()[n].copy()
 m[:,2]+=m[:,:2]@drift(n)
 return m
def visibility(n,b,r,dy=132):
 gate=np.zeros(r.shape[:2],'float32')
 gate[140-dy:941-dy]=1.
 if n<1585:
  gate[480-dy:601-dy,87:650]=0.
  gate[450-dy:615-dy,1211:1777]=0.
 if n<1644:
  # The white scrawl has the same screen position for all three panels.
  scrawl=read(R/'chalk.png')
  gate[166-dy:806-dy,:417][c.dilate(scrawl,np.ones((8,8),'uint8'))>13]=0
 else:
  gate[419-dy:613-dy,1236:1748]=0
 if 1585<=n<=1643:
  gate[430-dy:625-dy,1210:1658]=0
  gate[:,992:1682]*=unit((value(r[:,992:1682])-51)/42.)
 if n>1680:gate[398-dy:681-dy]=0
 return gate
def bank(k):
 M,(w,h)=spec(k)
 t=np.zeros((h,w,3),'float32')
 rgb=np.zeros((h,w,4),'float32')
 a,b=sequence[k]
 ns=range(a,min(b,1693),2 if k!='wide' else 3)
 for n in ns:
  if n==1584:continue
  m=wave(n);m[1,2]-=132.
  pose=M@np.linalg.inv(hom(m))
  under,ref=field(n,(0,132,1920,816))
  gate=visibility(n,under,ref)
  orig=value(ref);base=value(under)
  delta=orig-base
  amount=unit((delta-3.)/np.maximum(14.,231.-base))
  support=unit((delta-11.)/24.)*unit((orig-76.)/43.)
  a=gate*unit((213.-base)/58.)
  # Bright deposits only. Dark moving title strokes cannot print onto this layer.
  data=c.merge([a,amount*a*support,a*support])
  t+=c.warpAffine(data,pose,(w,h))
  mask=(a*support)[:,:,None]
  rgba=np.concatenate((mask*ref,mask),axis=2)
  rgb+=c.warpAffine(rgba,pose,(w,h))
 denom=np.maximum(1.,t[:,:,0])
 support=t[:,:,2]/denom
 alpha=unit(t[:,:,1]/denom*1.17)*unit((support-.14)/.39)*unit((denom-1)/4.)
 colour=rgb[:,:,:3]/np.maximum(rgb[:,:,3:],.02)
 rgb=np.clip(np.array([220,229,237])+(.17*(colour-199)),151,255)
 art=u8(np.dstack((rgb,alpha*255)))
 save(R/f'blown_{k}.png',art)
 save(R/f'wind_{k}.jpg',fit(art[:,:,3],.45))
 print(k,len(ns),(alpha>.2).sum(),(alpha>.56).sum(),flush=True)
def lay():
 s=Stack(D/'wind',1477,1715,0,(1920,1080))
 for k,(a,b) in sequence.items():
  M,_=spec(k)
  mat=read(R/f'blown_{k}.png')
  alpha=mat[:,:,3].copy()
  count,tags,stats,loc=c.connectedComponentsWithStats(c.dilate((alpha>19).astype('uint8'),np.ones((9,9),'uint8')),8)
  i=0
  for j in np.argsort(-stats[:,4]):
   x,y,w,h,area=stats[j]
   if j==0 or area<85:continue
   sl=np.s_[y:y+h,x:x+w]
   if (alpha[sl]*(tags[sl]==j)).sum()<910:continue
   q=mat[sl].copy()
   q[tags[sl]!=j,3]=0
   q[:,:,3]=u8(unit((q[:,:,3].astype('float32')-6.)/248.)*255.)
   keys=[]
   for n in range(a,b):
    X,Y,m,r=place(wave(n),M,x,y)
    amp=1.-unit((n-1701.)/11.)
    keys.append([n,X,Y,m,amp,r])
   s.track('P_Ash_'+k+f'_{i:03d}',q,46+i/400.,keys);i+=1
  print(k,i,flush=True)
 s.dump()
if __name__=='__main__':
 if 'lay' not in sys.argv:
  for k in centres:bank(k)
 lay()
