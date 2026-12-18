"""Source registration. Analysis sheets only, no frames are used as assets."""
from Studio.source import *
from pathlib import Path
import json
D=Path(__file__).resolve().parent
R=D/'review'
R.mkdir(exist_ok=True)
def scan():
 frames={}
 stats=[]
 prev=None
 for n,a in grab(range(1094,1232),crop=False):
  a=a[132:948]
  x=c.cvtColor(a,c.COLOR_BGR2GRAY)
  if prev is not None:
   delta=c.absdiff(x,prev)
   stats.append([n,x.mean(),x.std(),delta.mean(),*([i.mean() for i in np.array_split(delta,4,axis=1)]),*([i.mean() for i in np.array_split(delta[:,730:1180],4,axis=0)])])
  prev=x
  if n in [1097,1105,1112,1117,1125,1132,1140,1148,1156,1164,1172,1180,1188,1196,1204,1212,1218,1221,1222,1230]:
   tile=fit(a,.375)
   c.putText(tile,'F'+str(n),(11,28),0,.65,(46,255,220),2,c.LINE_AA)
   frames[n]=tile
  if n in [1117,1140,1164,1196,1212,1221,1222,1229]:save(R/f'center{n}.jpg',a[:,600:1320])
 arr=np.array(stats)
 np.savetxt(R/'deltas.csv',arr,delimiter=',',fmt='%.3f')
 for k in (0,10):
  save(R/f'source{k}.jpg',np.vstack([np.hstack(list(frames.values())[j:j+2]) for j in range(k,k+10,2)]))
if __name__=='__main__':scan()
