from coat import shot as s
import numpy as np,cv2 as c
from pathlib import Path
p=Path('fringe')
def grid(a,t):
 q=a.copy()
 for x in range(0,q.shape[1],50):
  col=(145,112,31) if x%100==0 else (111,147,112)
  c.line(q,(x,0),(x,559),col,1)
  for y in [21,317,549]:c.putText(a,str(x),(x+2,y),0,.36,(160,72,32),1,c.LINE_AA)
 for y in range(0,560,50):
  c.line(q,(0,y),(519,y),(95,103,143),1)
  for x in [4,377]:c.putText(a,str(y),(x,y-3),0,.4,(24,51,185),1,c.LINE_AA)
 c.putText(a,str(t),(381,60),0,.85,(31,17,227),2,c.LINE_AA)
 return c.addWeighted(q,.30,a,.70,0)
def page(a,name):
 while len(a)%3:a.append(np.full_like(a[0],235))
 for i in range(0,len(a),6):
  buf=np.vstack([np.hstack(a[j:j+3]) for j in range(i,min(i+6,len(a)),3)])
  c.imwrite(str(p/f'{name}{i}.jpg'),buf,[c.IMWRITE_JPEG_QUALITY,96])
ims=[]
for t in [465,471,477,484,490,496,502]:
 m=s.get('cloth_'+str(t))[:,900:1330];b=np.full_like(m[:,:,:3],226)
 s.over(b,m)
 ims.append(grid(b,t))
page(ims,'cel')
page([grid(im[:,60:490].copy(),t) for im,t in zip(np.load(p/'ref.npy'),s.TIMES[14:])],'key')