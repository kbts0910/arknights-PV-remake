"""Streaks in three focal planes and one gust crossing the lens.
Each particle has a birth frame, an arc, a shutter interval and a focus distance."""
from .patina import *
SNOW=D/'sleet'
SNOW.mkdir(exist_ok=True)
def stroke(a,x,y,dx,dy,r,soft,strength):
 b=int(np.ceil(r+soft*3.4+2))
 xl=int(max(0,np.floor(min(x,x+dx))-b));yl=int(max(0,np.floor(min(y,y+dy))-b))
 xh=int(min(a.shape[1],np.ceil(max(x,x+dx))+b));yh=int(min(a.shape[0],np.ceil(max(y,y+dy))+b))
 if xl>=xh or yl>=yh:return
 Y,X=np.mgrid[yl:yh,xl:xh].astype('float32')
 length=max(1.,dx*dx+dy*dy)
 p=unit(((X-x)*dx+(Y-y)*dy)/length)
 d=((X-x-dx*p)**2+(Y-y-dy*p)**2)**.5
 g=np.exp(-.65*(np.maximum(.0,d-r*.67)/soft)**2)
 g*=strength*(.66+.31*np.sin(np.pi*p)+.04*np.cos(p*13.7))
 s=a[yl:yh,xl:xh]
 s+=(1-s)*g
def swirls():
 rng=np.random.default_rng(5927)
 p=[]
 for i in range(245):
  # Most streaks become visible only against the dark boots.
  birth=rng.integers(step(2400),step(2482))
  x=np.clip(rng.normal(953.,299.),50.,1870.) if i%5 else rng.uniform(25.,1890.)
  y=rng.uniform(-222.,760.)
  fall=rng.uniform(21.,65.)
  wind=np.sin(birth*.085+i*.329)*.33
  length=rng.uniform(.2,.55)
  wobble=rng.uniform(3.,18.)
  speed=rng.uniform(.11,.36)
  depth=rng.uniform(0.,1.)
  kernel=interp(depth,0.,.78,.32,.56,.59,1.12,.85,2.9,1.,5.3)
  r=interp(depth,0.,.32,.42,.78,.85,1.22,1.,2.6)
  opacity=rng.uniform(.16,.79)*interp(depth,0.,.64,.32,1.,.68,.78,1.,.46)
  life=int(rng.integers(6,17))
  p.append((birth,x,y,fall,wind,length,wobble,speed,depth,kernel,r,opacity,life))
 return p
def drifting(n,particles):
 a=np.zeros((816,1920),'float32')
 for m,x,y,fall,wind,length,wobble,speed,depth,kernel,r,opacity,life in particles:
  at=step(n)-m
  if at<0 or at>=life:continue
  gain=ease(at,-.1,2.5)*ease(at,life,life-2.8)*ease(n,2407,2416)
  X=x+at*wind*fall+np.cos(at*speed)*wobble
  Y=y+at*fall+.12*at**2
  dx=(wind*fall-wobble*speed*np.sin(at*speed))*length
  dy=length*fall
  stroke(a,X,Y,dx,dy,r,kernel,gain*opacity)
 return a
# Sudden out-of-focus snow crossing the two insteps, with a few much larger flakes.
GUST=[
 (2421,1062,443,2.,43.,2.,22.,1.,1.4,.53,5),
 (2420,933,206,-4.,29.,2.,11.,.67,.82,.69,6),
 (2429,919,331,-2.,19.,3.,20.,2.,3.7,.32,8),
 (2433,956,320,-16.,-25.,-9.,25.,3.,3.6,.37,8),
 (2443,784,442,3.,-29.,1.,23.,1.5,1.64,.66,5),
 (2441,915,90,-6.,26.,-3.,11.,.76,.72,.67,8),
 (2454,1093,235,-11.,23.,6.,24.,3.,6.2,.32,10),
 (2456,988,430,-17.,-27.,-4.,31.,4.,8.1,.35,9),
 (2459,1030,30,-14.,23.,-13.,24.,4.,8.6,.43,13),
 (2460,870,63,-11.,27.,-8.,26.,3.,6.7,.35,10),
 (2461,812,218,16.,-24.,-4.,17.,2.,5.4,.34,7),
 (2461,944,310,23.,-20.,-10.,31.,5.,7.5,.42,9),
 (2463,910,489,11.,-41.,-7.,24.,3.,7.4,.27,11),
 (2463,968,38,-8.,22.,-3.,9.,1.8,2.1,.65,8),
 (2466,1045,369,-19.,-35.,12.,18.,6.,9.1,.35,9),
 (2469,1021,256,25.,-25.,8.,25.,3.,7.4,.37,10),
 (2471,1080,174,17.,-25.,5.,28.,7.,9.4,.39,6),
 (2472,896,304,3.,23.,-3.,25.,1.,1.45,.58,6),
 (2474,1016,147,16.,-21.,5.,21.,5.,9.2,.42,8),
 (2476,1158,300,28.,-35.,6.,31.,6.,9.8,.37,9)]
def gust(n):
 a=np.zeros((816,1920),'float32')
 for first,x,y,sx,sy,dx,dy,r,blur,amt,duration in GUST:
  t=step(n)-step(first)
  if t<0 or t>=duration:continue
  alpha=ease(t,-1.,1.7)*ease(t,duration,duration-2.8)*amt
  stroke(a,x+sx*t,y+sy*t,dx,dy,r,blur,alpha)
 return a
def pack(s,n,tag,a,z,bgr):
 y,x=np.where(a>.0029)
 if not len(x):return
 x0,x1=x.min(),x.max()+1;y0,y1=y.min(),y.max()+1
 cut=a[y0:y1,x0:x1]
 out=np.empty((*cut.shape,4),'uint8')
 out[:,:,:3]=bgr;out[:,:,3]=u8(cut*255.)
 out[out[:,:,3]==0]=0
 s.still(tag+'_'+str(n),out,z,n,n+int(step(n)==step(n+1)),x=int(x0),y=int(y0))
def build():
 s=Stack(SNOW,2408,2481);p=swirls()
 for n in range(2408,2482):
  if step(n)==step(n-1):continue
  pack(s,n,'Flurry',drifting(n,p),61,[226,230,216])
  pack(s,n,'Blue_Sleet',gust(n),62,[207,228,210])
 s.dump()
 print(len(s.layers),flush=True)
if __name__=='__main__':build()
