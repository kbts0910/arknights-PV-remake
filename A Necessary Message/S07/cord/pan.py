"""Analyse the two long strips and knot under a nominal paper advance."""
from .calibrate import *
HEIGHT=2432
PAD=123
@functools.lru_cache(1)
def distance():
 v=np.loadtxt(Q/'speed.csv',delimiter=',')
 times={2690:float(PAD)}
 for k,ds,*_ in v:
  n=int(k)
  times[n]=times[n-1]+(ds if ds>.01 else 0.)
 for n in range(2689,2679,-1):
  times[n]=times[n+1]-(7.17 if step(n)!=step(n+1) else 0.)
 for n in range(2870,2881):
  times[n]=times[n-1]+(13.4 if n==2874 else 6.59)
 return times
def offset(n):return distance()[int(n)]
def mask(n):return matte(n)
def stack(F):
 h=HEIGHT
 num=np.zeros((h,1920),'float32');den=num.copy();signal=num.copy()
 rgb=np.zeros((h,1920,3),'float32')
 for n in F:
  u=round(offset(n))
  ss=np.s_[u:u+816]
  a=mask(n)
  num[ss]+=a
  den[ss]+=1.
  rgb[ss]+=src(n)*a[:,:,None]
  signal[ss]+=a**2
 base=num/np.maximum(den,1.)
 curve=signal/np.maximum(den,1.)-base**2
 colour=rgb/np.maximum(num[:,:,None],.01)
 q=u8(colour*base[:,:,None]+255.*(1.-base[:,:,None]))
 heat=u8(base[:,:,None]*np.array([55.,48.,24.])+np.array([61.,344.,474.])*np.sqrt(np.maximum(curve,0.))[:,:,None])
 save(Q/'mean.jpg',q);save(Q/'drift.jpg',heat)
 print('variance coverage',int((curve>.045).sum()),int((base>.5).sum()),flush=True)
 marks=fit(q,.55);scale=.55
 for x in range(0,1920,100):
  c.line(marks,(int(x*scale),0),(int(x*scale),marks.shape[0]),(131,151,177),1,c.LINE_AA)
  for y in [110,1200,2220]:c.putText(marks,str(x),(int(x*scale)+2,int(y*scale)),0,.39,(21,24,28),1,c.LINE_AA)
 for y in range(0,h,100):
  c.line(marks,(0,int(y*scale)),(marks.shape[1],int(y*scale)),(120,131,144),1,c.LINE_AA)
  for x in [8,950,1840]:c.putText(marks,str(y),(int(x*scale),int(y*scale)-3),0,.39,(24,35,42),1,c.LINE_AA)
 save(Q/'chart.jpg',marks)
def plate():
 sequence=[*range(2691,2869,6)]
 frames=[]
 for n in sequence:
  a=mask(n)
  e=c.Canny(u8(a*255.),68,139)
  tile=np.zeros((HEIGHT,1920),'uint8')
  tile[round(offset(n)):round(offset(n))+816]=e
  frames.append(c.dilate(tile,np.ones((2,2),'uint8')))
 result=np.zeros((HEIGHT,1920,3),'uint8')
 for i,t in enumerate(frames):
  result[:,:,i%3]|=t
 save(Q/'pins.jpg',fit(result,.55))
if __name__=='__main__':
 stack(list(range(2690,2870,4)));plate()
