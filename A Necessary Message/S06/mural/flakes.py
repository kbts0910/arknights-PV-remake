"""Measure foreground paper depth from independently tracked flakes on the picture."""
from camera import *
# Centres and clear apertures at F2360. Keep each small scrap independently selectable.
FLAKES={
 'Left_coat':(417,610,20,31),'Companion':(459,628,19,22),
 'Flicker':(145,657,16,22),'Edge':(33,793,31,20),'Spectrum':(307,763,16,20),
 'Red_leaf':(292,840,11,15),'Corner':(49,947,30,26),'Umber':(75,501,38,42),
 'Tip':(56,317,17,16),'Mica':(146,340,32,19),'Sliver':(19,385,39,23),
 'Middle':(287,540,18,14),'Lining':(496,628,18,22),
 'Breeze':(1619,530,33,21),'Pocket':(1586,741,25,25),
 'Lacquer':(1666,722,18,17),'Braid':(1609,816,17,19),'Dart':(1565,574,15,10),
 'Rod':(1828,834,20,13),'Throat':(1771,885,24,39),'Cinder':(1809,428,13,12),
 'Ear':(1859,451,21,29),'Pearl':(1775,517,15,12),'Wing':(1893,432,15,13),
 'Gilt':(1586,312,24,26),'Haze':(1680,250,20,17),'Skew':(1764,339,12,11),
 'Halo':(1348,574,39,34),'Star':(1321,518,23,24),'Small':(1416,844,19,12),
 'Flare':(668,829,18,24),'Taper':(1302,609,12,11),
}
BASES=['Left_coat','Companion','Breeze','Pocket','Ear','Edge','Flicker','Braid','Dart','Sliver','Rod','Pearl']
def image_space(n):
 s,x,y,a=parts(local(n))
 return sr(1.+(s-1.)*1.39,x*1.39,y*1.39)
def track(label,n,img,guide):
 u=image_space(n)
 p,q,rx,ry=FLAKES[label];r=round(6+abs(n-2360)*.41+abs(u[0,0]-1.)*39.)
 if n<=2319:r=round(r*1.25)
 l,t,w,h=p-rx,q-ry,rx*2+1,ry*2+1
 test=warp(guide,move(l,t),(w,h),True)
 m=chain(u,move(l-r,t-r))
 if m[0,2]>=1918 or m[1,2]>=947:return 0.,0.,-1.
 if m[0,2]+(w+2*r)*m[0,0]<2 or m[1,2]+(h+2*r)*m[0,0]<130:return 0.,0.,-1.
 patch=warp(img,m,(w+2*r,h+2*r),True)
 c=cv.matchTemplate(patch,test,cv.TM_CCOEFF_NORMED)
 _,score,_,(x,y)=cv.minMaxLoc(c)
 def sub(a,b,d):return np.clip(.5*(a-d)/min(-.000001,a+d-2*b),-.5,.5)
 dx=sub(*c[y,x-1:x+2]) if 0<x<c.shape[1]-1 else 0.
 dy=sub(*c[y-1:y+2,x]) if 0<y<c.shape[0]-1 else 0.
 a,b=transform(np.array([x+dx+rx,y+dy+ry]),m)
 return a,b,score
def acquire():
 guide=gray(frame(2360));rows=[]
 labels=list(FLAKES)
 for n,v in grab(range(2316,2406)):
  g=gray(v)
  row=[n]
  for label in labels:row.extend(track(label,n,g,guide))
  rows.append(row)
  if n%16==0:print(n,flush=True)
 np.savetxt(str(QA/'flakes.csv'),rows,delimiter=',',fmt='%.6f',header='n,'+','.join(q+'_'+f for q in labels for f in 'xyc'))
@lru_cache(1)
def record():
 return np.loadtxt(str(QA/'flakes.csv'),delimiter=',')[:,1:].reshape(-1,len(FLAKES),3)
def raw(label,n):
 return record()[n-2316,list(FLAKES).index(label)]
def diagnostics():
 for n in [2316,2317,2321,2328,2336,2346,2356,2365,2376,2386,2396,2404]:
  pairs=[];out=[]
  for label in BASES:
   p,q=FLAKES[label][:2];a,b,s=raw(label,n)
   if s<=.5:continue
   p0,q0=transform(np.array([p,q]),local(n))
   pairs.append([[p,q],[a,b]])
   out.append('%s:%d,%d'%(label,a-p0,b-q0))
  if len(pairs)>3:
   m,w=fit(*np.swapaxes(np.array(pairs),0,1),5.)
   s,x,y,a=parts(m);r,u,v,b=parts(local(n))
   print(n,np.round([s,(s-1)/(r-1) if r!=1 else 0.,x-u*1.39,y-v*1.39,a],2),*out[:5])
if __name__=='__main__':
 if len(sys.argv)==1:acquire()
 diagnostics()
