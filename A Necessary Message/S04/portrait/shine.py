"""A travelling warm caustic. Estimate its envelope in the local tangent frame."""
from check import *
from headline import raster
NS=[1335,1348,1358,1365,1370,1379,1386,1393,1399,1405,1412,1419,1427,1437,1445,1454]
def predict(n):
 f=n-sum(n>=k>1370 for k in HOLD)+sum(n<k<=1370 for k in HOLD)
 return 977.-11.50*(f-1370),353.+5.72*(f-1370)
def panel(n,layers,clean,im,margin=218):
 x0,y0=predict(n)
 x0,y0=int(round(x0)),int(round(y0))
 l=x0-margin;t=y0-margin
 r=x0+margin;b=y0+margin
 bg=warp(clean,matrix(n,ORIGIN,(-l,-t)),(2*margin,2*margin)).astype(U)
 ref=np.zeros_like(bg);valid=np.zeros(ref.shape[:2],U)
 L,R,T,B=max(0,l),min(W,r),max(t,136),min(b,944)
 if L>=R or T>=B:return None
 sel=np.s_[T-t:B-t,L-l:R-l]
 ref[sel]=im[T:B,L:R]
 valid[sel]=1.
 for ly in frames(layers,n):
  tex,k=raster(ly,n,(l,t,r,b));a=U(tex[:,:,3])*U(k/255.)
  if ly['z']<20:bg+=(U(tex[:,:,:3])-bg)*a[:,:,None]
  if ly['z']>20:valid*=clip(1.-a*3.)
 return bg,ref,valid,l,t
def measure():
 clean=load('clean.png')
 layers=collect(['petal','screen','captions'])
 near=[];segments=[]
 for n,im in grab(NS):
  b,v,ok,l,t=panel(n,layers,clean,im)
  d=(v-b)*ok[:,:,None]
  q=area(np.clip(d,0,160),(218,218))
  w=blur(q[:,:,1],6)
  peak=np.unravel_index(np.argmax(w),w.shape)
  mask=(w>=w.max()*.6)
  pix=up(U(mask),(436,436))>.65
  p=np.int32(np.mean(b[pix],axis=0))
  f=np.int32(np.mean(v[pix],axis=0))
  print(n,int(w.max()),[int(peak[1]*2+l),int(peak[0]*2+t)],p,f,flush=True)
  near.append(u8(3.*q))
  segments.append(area(v,(218,218)).astype('uint8'))
 dump('specular',np.vstack([np.hstack(near[i:i+4]) for i in range(0,len(near),4)]))
 dump('optic',np.vstack([np.hstack(segments[i:i+4]) for i in range(0,len(near),4)]))
LAMP=U([201.,235.,255.])
def estimate(bg,obs,ok,n,l,t,letters):
 v=(LAMP-bg)
 d=np.sum(v*v,axis=2)
 raw=np.sum((obs-bg)*v,axis=2)/np.maximum(850.,d)
 # The slide lettering stays in front of the light. Its dark strokes must not
 # skew the width when the spot crosses the lettering.
 valid=ok*fade(d,2450.,13100.)*fade(raw,-.145,-.03)*fade(raw,.86,.65)
 if n<1333:valid*=fade(np.abs(obs[:,:,1]-bg[:,:,1]),119,20)
 if (1333<=n<=1407 or 1426<=n<=1476):
  from headline import active,WORDS,TOP,END
  for word in active(n):
   start,end,x0,x1,_=WORDS[word]
   L=max(x0,l);R=min(x1,l+ok.shape[1]);T=max(TOP,t);B=min(END,t+ok.shape[0])
   if L>=R or T>=B:continue
   mask=letters[word][n-start,T-TOP:B-TOP,L-x0:R-x0]
   valid[T-t:B-t,L-l:R-l]*=fade(mask.astype(U),126.,20.)
 w=area(valid,(48,48))
 a=area(valid*np.clip(raw,-.10,.78),(48,48))/np.maximum(.001,w)
 return a,w
def ellipse(par,x,y):
 cx,cy,wx,wy,slant,amp=par
 dx=(x-cx-slant*(y-cy))/wx
 dy=(y-cy)/wy
 return amp*np.exp(-.5*(dx*dx+dy*dy))
def solve(m,w,s=436):
 from scipy.optimize import least_squares
 x,y=np.meshgrid(np.arange(48),np.arange(48))
 x=(x+.5)/48*s-s*.5;y=(y+.5)/48*s-s*.5
 init=np.array([0.,0.,53.,86.,-.41,.47])
 weight=np.sqrt(w)
 def fun(par):
  d=(ellipse(par,x,y)-m)*weight
  prior=(par-init)/[340,340,108,150,2.1,.74]
  return np.r_[d.ravel(),prior]
 result=least_squares(fun,init,bounds=([-135,-170,16,34,-1.80,.08],[130,145,135,215,.45,.81]),loss='soft_l1',f_scale=.085,max_nfev=28)
 p=result.x
 return p,np.mean(np.abs(fun(p)))
def estimates():
 clean=load('clean.png');layers=collect(['petal','screen','captions'])
 masks={k:np.load(str(QA/(k+'.npz')))['a'] for k in ['One','Blade','The','Earth']}
 steps=list(range(1327,1477,3))+[1476]
 rows=[]
 for n,im in grab(steps):
  x=panel(n,layers,clean,im)
  if x is None:continue
  b,v,ok,l,t=x
  a,w=estimate(b,v,ok,n,l,t,masks)
  p,e=solve(a,w)
  rows.append([n,l+218+p[0],t+218+p[1],*p[2:],e])
  if n%12==7:print(n,np.round(rows[-1],2),flush=True)
 np.savetxt(str(QA/'glint.csv'),rows,fmt='%.5f',delimiter=',',header='n,x,y,width,height,shear,alpha,mae')
def light():
 from scipy.ndimage import gaussian_filter1d
 from scipy.interpolate import PchipInterpolator
 data=np.loadtxt(str(QA/'glint.csv'),delimiter=',')
 mid=np.array([r for r in data if 1338<=r[0]<=1455])
 q=np.arange(1327,1477)
 def tick(n):return n-sum(1 for k in HOLD if n>=k)
 t=np.array([tick(n) for n in q])
 def fit(j,before,after,r):
  xx=np.r_[1327.,[tick(n) for n in mid[:,0]],tick(1476)]
  yy=np.r_[before,mid[:,j],after]
  yy[1:-1]=gaussian_filter1d(yy,r,mode='nearest')[1:-1]
  return PchipInterpolator(xx,yy)(t)
 x=fit(1,1476.,-166.,1.1)
 y=fit(2,99.,923.,1.15)
 brightness=fit(6,.51,.51,1.5)
 width=fit(3,61.,57.,1.6)
 xx,yy=np.meshgrid((np.arange(321,dtype=U)-160)*2.,(np.arange(385,dtype=U)-192)*2.)
 a=ellipse((0,0,57.,97.,-.527,1.0),xx,yy)
 glow=Plan()
 stamp=save('P19_Glint',paint(LAMP,a))
 keys=[]
 for i,n in enumerate(q):
  s=2.*np.clip(.61+.39*width[i]/57.,.9,1.13)
  keys.append(key(n,x[i]-160*s,y[i]-192*s,s,min(float(brightness[i]),.65)))
 glow.place('P19_Glint',stamp,14.27,keys)
 glow.finish('light')
if __name__=='__main__':
 if '--reuse' not in sys.argv:estimates()
 light()
