"""Subpixel motion of VERSE and the two small chorus captions."""
from art import *
from probe import *
REFERENCE=3356
FINE={'Verse':(72,477,235,514),'WhisperLeft':(68,520,485,560),'WhisperRight':(1444,520,1861,560)}
def shift(p,q):
 z=cv.matchTemplate(q,p,cv.TM_CCOEFF_NORMED)
 _,score,_,(x,y)=cv.minMaxLoc(z)
 def estimate(a,b,c):return np.clip(.5*(a-c)/min(-.00001,a+c-2*b),-.5,.5)
 dx=estimate(*z[y,x-1:x+2]) if 0<x<z.shape[1]-1 else 0.
 dy=estimate(*z[y-1:y+2,x]) if 0<y<z.shape[0]-1 else 0.
 return x+dx,y+dy,score
def match(n,label):
 l,t,r,b=FINE[label]
 t-=WHITE_BAND[0];b-=WHITE_BAND[0]
 w,h=r-l,b-t
 p=white(REFERENCE)[t:b,l:r]
 margin=104
 q=warp(white(n),move(l-margin,t-9),(w+2*margin,h+18),True)
 x,y,z=shift(p,q)
 roi=warp(white(n),move(l+x-margin,t+y-9),(w,h),True)
 return x-margin,y-9,z,float(roi.mean()/max(.01,p.mean()))
def acquire():
 rows=[]
 for n in SPAN:
  rows.append([n,*sum([list(match(n,label)) for label in FINE],[])])
 np.savetxt(str(QA/'whispers.csv'),rows,fmt='%.7f',delimiter=',',header='n,'+','.join(l+'_'+c for l in FINE for c in ('x','y','score','ink')))
@lru_cache(1)
def readings():return np.loadtxt(str(QA/'whispers.csv'),delimiter=',')[:,1:].reshape(len(SPAN),3,4)
def report():
 for n,q in zip(SPAN,readings()):
  if 3289<=n<=3301 or n%12==0 or n in (3356,3399):
   print(n,*np.round(q[1],2),*np.round(q[2],2))
if __name__=='__main__':acquire();report()
