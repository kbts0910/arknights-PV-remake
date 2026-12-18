"""A ground plane, two boots and one ink wash. 1920 x 816 aperture, 25 fps."""
from Studio.source import *
from Studio.layers import Stack,Scene
import math, json, functools
from scipy import ndimage as nd
D=ROOT/'S06/steps'
Q=D/'measure'
Q.mkdir(exist_ok=True,parents=True)
@functools.lru_cache(1)
def scan():return footage(2350,2482,(0,-124,1920,816))
def sample(n):return scan()[n-2350]
def step(n):return n-(n>=2393)-(n>=2417)-(n>=2442)-(n>=2466)
def exposures():
 s=np.loadtxt(ROOT/'Session08/trace.csv',delimiter=',')
 return [n for n in range(2390,2482) if s[n,1]<.35]
def contact(name,F,box,fac=.4,cols=5,func=sample):
 x,y,w,h=box
 rows=[]
 for n in F:
  img=func(n)
  frame=fit(img[y:y+h,x:x+w],fac)
  if frame.ndim==2:frame=c.cvtColor(frame,c.COLOR_GRAY2BGR)
  frame=c.copyMakeBorder(frame,0,20,0,0,c.BORDER_CONSTANT,value=(17,17,20))
  c.putText(frame,'F'+str(n),(6,frame.shape[0]-5),0,.45,(195,230,253),1,c.LINE_AA)
  rows.append(frame)
 while len(rows)%cols:rows.append(rows[-1]*0)
 save(Q/(name+'.jpg'),np.vstack([np.hstack(rows[i:i+cols]) for i in range(0,len(rows),cols)]))
def printref():
 print(exposures())
 contact('inkon',list(range(2392,2416)),(513,0,694,816),.298,6)
 contact('roll',list(range(2416,2482,2)),(599,0,680,816),.333,6)
 for n in [2396,2407,2413,2418,2421,2427,2432,2440,2444,2449,2455,2463,2470,2481]:save(Q/f'frame{n}.png',sample(n))
if __name__=='__main__':printref()
