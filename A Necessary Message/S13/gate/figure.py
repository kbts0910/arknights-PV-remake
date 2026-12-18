"""Separate the travelling cloak from the tipped-over wall."""
from .crown import *
@lru_cache(1)
def walk():
 p=np.loadtxt(S/'crown.csv',delimiter=',')
 q=p[:,5:]
 x,y,s=q.T
 x=gaussian_filter1d(x,.84);y=gaussian_filter1d(y,.68)
 # Interpolate the exit from the position of the collar, once the crown
 # is past the upper edge of the frame.
 x[64:]=[951,950,949,948,947,946,946,945,945]
 y[64:]=[115.,87.,48.,7.,-40.,-98.,-161.,-228.,-228.]
 s=gaussian_filter1d(s,2.1)
 s[64:]=[1.036,1.046,1.055,1.061,1.064,1.068,1.073,1.08,1.08]
 path=np.column_stack([x,y,s])
 for n in [4834,4859,4883]:path[n-4811]=path[n-4812]
 return path
def walker(n):return walk()[n-4811]
def position(n):
 x,y,s=walker(n)
 return [x-s*MID,y-s*TOP,s]
def raw(n):
 q=sample(frame(n),walker(n))
 mask=sample(paper(n),walker(n))
 return q,c.dilate(mask,np.ones((9,9),'uint8'))
def drawing(n):
 f,m=raw(n)
 e=f.astype('float32')
 # Accent the edge of the silhouette and hide the overlying text.
 v=c.cvtColor(e,c.COLOR_BGR2GRAY)
 slow=c.GaussianBlur(c.resize(v,(156,215)),(0,0),2.54)
 base=c.resize(slow,(624,860),interpolation=c.INTER_LINEAR)
 im=u8(103.+(v-base)*9.5)
 im[m>0]=40
 return im
def check():
 for n in (4825,4836,4845,4852,4855,4861,4869,4873,4878,4880,4882):
  q,m=raw(n)
  v=u8(q.astype('float32')*3.27)
  for i in range(0,W,50):
   c.line(v,(i,0),(i,H),(94,141,156),1)
   for j in (22,348,680):
    c.putText(v,str(i),(i+1,j),0,.35,(134,187,233),1,c.LINE_AA)
  for i in range(0,H,50):
   c.line(v,(0,i),(W-1,i),(91,105,104),1)
   for j in (9,574):
    c.putText(v,str(i),(j,i-3),0,.47,(166,215,240),1,c.LINE_AA)
  save(S/f'step_{n}.jpg',v)
 for start in [4812,4836,4860]:
  rows=[]
  for n in range(start,start+24,2):
   q=drawing(n)
   c.putText(q,str(n),(32,116),0,1.,199,2)
   rows.append(fit(q,.47))
  save(S/f'edge_{start}.jpg',np.vstack([np.hstack(rows[i:i+4]) for i in range(0,len(rows),4)]))
if __name__=='__main__':check()
