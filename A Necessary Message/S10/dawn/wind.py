"""Cloud travel is measured on the blue channel, to avoid following
the static burnt-in grain of the border. Centre the rim of the sun separately."""
from .flight import *
CLIP=D/'cel'
CLIP.mkdir(exist_ok=True)
def time_(n):return draw_no(n)-draw_no(3712)
def light(n):
 im=frame(n)[42:780,1450:1806].astype('float32')
 blue=im[:,:,0]*.88+im[:,:,1]*.12
 a=c.GaussianBlur(blue,(0,0),2.65)
 m=c.GaussianBlur(blue,(0,0),16.)
 return (a-m)/np.maximum(20.,m)**.55
def local_speed(n,m):
 a=light(n);b=light(m)
 # Find the dominant travelling cloud, allowing the white edge to change.
 target=a[147:627,22:-22]
 field=c.matchTemplate(b,target,c.TM_CCOEFF_NORMED)
 _,score,_,(x,y)=c.minMaxLoc(field)
 v=field[y,x]
 def adjust(vx,vy):
  dx=x+vx;dy=y+vy
  if dx<=0 or dy<=0 or dx+1>=field.shape[1] or dy+1>=field.shape[0]:return 0.
  a,b=field[y+vy,x+vx],field[y-vy,x-vx]
  return np.clip((a-b)*.5/np.maximum(.00002,2.*v-a-b),-.5,.5)
 return np.array([n,m,time_(m)-time_(n),score,x-22+adjust(1,0),y-147+adjust(0,1)])
def sun(n):
 im=frame(n)
 # Select the hottest cluster in the lower right part of the frame.
 q=im[628:809,1590:1874,0]
 g=im[628:809,1590:1874,1]
 b=c.GaussianBlur(q,(0,0),2.)
 cx,cy=1735-1590,734-628
 y,x=np.indices(q.shape)
 dist=np.hypot(x-cx,y-cy)
 valid=(b>168)&(dist<128)
 _,labels,stats,cent=c.connectedComponentsWithStats(valid.astype('uint8'))
 label=labels[cy,cx]
 if label:
  p=labels==label
  xc,yc=cent[label]
  w=math.sqrt(p.sum()/np.pi)
 else:xc,yc,w=cx,cy,0.
 d=np.hypot(x-xc,y-yc)
 stats=[np.percentile(q[(d>i)&(d<i+8)],40.) for i in range(0,130,12)]
 return np.array([n,xc+1590,yc+628,w,*stats])
def measure():
 t=exposures(3712,3912)
 speed=[local_speed(n,t[j+min(4,len(t)-1-j)]) for j,n in enumerate(t[:-1]) if j%3==0]
 solar=[sun(n) for n in t if n>=3754 and n%3==0]
 np.savetxt(Q/'travel.csv',np.array(speed),delimiter=',',fmt='%.4f')
 np.savetxt(Q/'solar.csv',np.array(solar),delimiter=',',fmt='%.4f')
 print('sky')
 for k in speed[::2]:print('%d %d %.3f %.2f %.2f'%(k[0],k[2],k[3],k[4]/k[2],k[5]/k[2]))
 print('sun')
 for k in solar[::3]:print(*np.round(k).astype(int))
if __name__=='__main__':measure()
