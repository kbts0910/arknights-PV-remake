"""Measure colour, individual fades and last two slates in the supplied cut."""
from Studio.layers import *
from functools import lru_cache
D=ROOT/'S15/coda'
T=D/'study';A=D/'art'
for p in [D,T,A]:p.mkdir(exist_ok=True,parents=True)
FIRST=5625
LAST=5820
def scan():
 stats=[]
 for n,q in grab(range(5613,LAST+1),False):
  value=np.max(q,axis=2)
  rect=c.boundingRect((value>20).astype('uint8'))
  stats.append([n,*q.mean((0,1)),value.max(),*rect, np.count_nonzero(value>70)])
  if n in [5710,5725,5734,5742,5756,5775,5785,5790,5800,5810,5819]:
   save(T/f'card_{n}.png',q[270:810,580:1340])
  if n%8==0 or (n>5695 and n<5717) or 5753<=n<=5788 or n>=5809:
   print(n,[*np.round(q.mean((0,1)),3)],value.max(),rect,flush=True)
 np.savetxt(T/'slates.csv',np.array(stats),delimiter=',',fmt='%.7f',header='frame,b,g,r,peak,x,y,w,h,high')
if __name__=='__main__':scan()
