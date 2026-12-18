"""Compare the decoded views and isolate touches of ink outside the lock."""
from Studio.source import *
D=ROOT/'S01'
dest=D/'review'
def pairs():
 inputs=[]
 for path in [SOURCE,D/'Snowfield_01.mp4',ROOT/'Watch/cuts/f0500_0605.mp4']:
  v=c.VideoCapture(str(path))
  items={}
  start=446 if path!=ROOT/'Watch/cuts/f0500_0605.mp4' else 500
  v.set(1,start if start==446 else 0)
  for n in range(start,500 if path==D/'Snowfield_01.mp4' else 519):
   ok,q=v.read()
   if ok:items[n]=q[256:816,1000:].copy()
  inputs.append(items);v.release()
 return inputs[0],dict(**{})|inputs[1]|inputs[2]
def examine():
 raw,art=pairs()
 shots=[446,449,452,456,459,462,465,468,471,474,477,481,484,487,490,493,496,499,500,502,506,509,512,515]
 tiles=[]
 for n in shots:
  a,b=raw[n],art[n]
  e=(b[:,:,1].astype('float32')-a[:,:,1])
  d=c.cvtColor(u8(110.+1.44*e),c.COLOR_GRAY2BGR)
  d[:,:,2]=np.maximum(d[:,:,2],u8((e-15.)*9.))
  tiles.append(fit(np.hstack([a,b,d]),.302))
  c.putText(tiles[-1],str(n),(7,23),0,.64,(33,53,220),1,c.LINE_AA)
  m=(e>39).astype('uint8')
  k=c.dilate(m,np.ones((7,7),'uint8'))
  _,labels,stats,_=c.connectedComponentsWithStats(k)
  groups=[]
  for p in stats[1:]:
   x,y,w,h,amt=p
   if x<125:continue
   area=m[y:y+h,x:x+w].sum()
   if area>35:groups.append([int(v) for v in [x+1000,y,w,h,area]])
  print(n,sorted(groups,key=lambda k:-k[-1])[:8],flush=True)
 for i in range(0,len(tiles),6):
  save(dest/f'inkstudy_{i}.jpg',np.vstack(tiles[i:i+6]))
if __name__=='__main__':examine()
