"""Layered snow with falling trajectories at three depths and measured accents."""
from stage import *
from functools import lru_cache
RATE=2./3.
@lru_cache(None)
def raster(radius):
 v,u=np.mgrid[-radius:radius+1,-radius:radius+1].astype('float32')
 return u,v
def flake(m,x,y,r,h,angle,pigment):
 x*=RATE;y*=RATE
 r=max(.52,r*RATE);h=max(.65,h*RATE)
 i=int(round(x));j=int(round(y))
 radius=max(3,int(np.ceil(max(r,h)*2.63)))
 x0=max(0,i-radius);y0=max(0,j-radius)
 x1=min(m.shape[1],i+radius+1);y1=min(m.shape[0],j+radius+1)
 if x1<=x0 or y1<=y0:return
 col,row=raster(radius)
 sl=np.s_[y0-j+radius:y1-j+radius,x0-i+radius:x1-i+radius]
 u=col[sl]+i-x
 v=row[sl]+j-y
 a=np.deg2rad(angle)
 tangent=np.sin(a)*u+np.cos(a)*v
 normal=np.cos(a)*u-np.sin(a)*v
 tip=np.maximum(np.abs(tangent)-h*.79,0.)
 value=np.exp(-.5*((normal/r)**2+(tip/max(.48,.69*h))**2))
 value*=pigment*(1.+.11*np.clip(tangent/h,-1.,1.))
 np.maximum(m[y0:y1,x0:x1],value,out=m[y0:y1,x0:x1])
def particles():
 rng=np.random.default_rng(7295)
 result=[]
 for count,fall,size,opacity in [(179,6.3,.58,.093),(71,23.,1.18,.118),(19,64.,2.64,.119)]:
  for i in range(count):
   speed=fall*rng.uniform(.62,1.49)
   phase=rng.uniform(0,6.28)
   length=max(.77,size*(1.74+rng.random()*2.64))
   result.append((rng.uniform(0.,2180.),rng.uniform(0.,1000.),speed,rng.uniform(-.38,.32),size*rng.uniform(.65,1.44),length,opacity*rng.uniform(.38,1.4),phase))
 return result
def build():
 st=Stack(D,FIRST,LAST)
 data=json.loads((R/'snow_centres.json').read_text())
 drift=particles()
 for n in range(FIRST,LAST+1):
  if n in HOLDS:continue
  q=tick(n)
  m=np.zeros((544,1280),np.float32)
  stops=data.get(str(n),[])
  for x,y,r,h,theta,peak in stops:
   gust=np.clip((peak+1.1)/158.,.028,.51)
   if h<1.44:gust*=1.24
   flake(m,x,y,r*1.13,h,theta,gust)
  for u,v,speed,tilt,width,length,intensity,phase in drift:
   # Independent phases prevent the entire field from translating as a slab.
   wobble=np.sin(q*.093+phase)
   x=((u+q*speed*tilt+speed*.32*wobble)%2180.)-130.
   y=((v+q*speed+12.*np.cos(q*.046+phase))%1000.)-95.
   if y<-30 or y>848 or x<-28 or x>1945:continue
   opacity=intensity*(.73+.27*np.sin(q*.31+phase))
   if stops and (y<320 and (x>671 or n>1188) or y<112):opacity*=.38
   if y>550:opacity*=.79
   flake(m,x,y,width,length,np.rad2deg(tilt)+wobble*4.,opacity)
  a=np.interp(n,[1097,1214,1217,1220,1221],[1.,1.,.82,.31,.31])
  if n>=1215:m=c.GaussianBlur(m,(0,0),min(2.8,.45*(n-1214)))
  m[m<.011]=0.
  y,x=np.where(m>0.)
  if not len(x):continue
  x0=max(0,x.min()-1);x1=min(m.shape[1],x.max()+2)
  y0=max(0,y.min()-1);y1=min(m.shape[0],y.max()+2)
  img=rgba((233.,220.,213.),m[y0:y1,x0:x1])
  st.still(f'Frost{n}',img,52.,n,n+int(n+1 in HOLDS),x0/RATE,y0/RATE,a,s=1/RATE)
  if n%30==0:print('Frost',n,len(stops),flush=True)
 st.dump('snow.json')
 print(len(st.layers),'snow exposures')
if __name__=='__main__':build()
