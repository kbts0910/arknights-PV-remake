"""Solve the boots separately from the wind-blown ribbon.
Use two independent fiducials to test for a planted stance."""
from .optic import *
from scipy.optimize import least_squares
ORIGIN=np.array([962.,518.])
ATLAS=(250,270);ANCHOR=np.array([96.,132.])
def approximate(n):
 a=whole(n)
 if n<4905:
  pitch=np.interp(n,[4895,4899,4902,4904],[-736,-628,-560,-518])
 else:pitch=a[1]
 zoom=np.interp(n,[4895,4911,4930,4950,4968,4995,5025,5050,5075,5113],[.9,.914,.935,.969,1.,1.045,1.095,1.155,1.2,1.286])
 return np.array([962.+.028*(n-4968),418.+100.*zoom+pitch,zoom])
@lru_cache(1)
def rails():return np.loadtxt(S/'fit.csv',delimiter=',')
def whole(n):return rails()[n-START,-5:]
def local(q,pt,wh=ATLAS,base=ANCHOR):
 x,y,s=pt
 return c.warpAffine(q,np.float32([[s,0,x-base[0]*s],[0,s,y-base[1]*s]]),wh,flags=c.INTER_LINEAR|c.WARP_INVERSE_MAP,borderMode=c.BORDER_CONSTANT)
def detail(q):
 b=c.GaussianBlur(q,(5,5),.9)
 bg=c.GaussianBlur(q,(0,0),4.45)
 h=b.astype('float32')-bg
 variance=c.GaussianBlur(h*h,(0,0),4.9)
 return h/np.sqrt(15.+variance)
def measure(n,source,st):
 x0,y0,s=st
 q=grey(frame(n)[:,799:1212])
 field=detail(q)
 v=field.astype('float32')
 x0-=799
 x,y,s=float(x0),float(y0),float(s)
 def at(a,b,k):
  # A small subfield can still be measured when only the boots are visible.
  t=local(v,(a,b,k))
  return t
 field_=at(x,y,s)
 Y,X=np.indices(source.shape,dtype='float32')
 candidate=(np.abs(source)>.34)&(X>23)&(X<216)&(Y>20)&(Y<248)&(Y*s+y-132*s>6.)
 candidate&=(X<120)|(Y>115)
 candidate&=(Y<194)|((X>81)&(X<109))
 if candidate.sum()<28:return list(st)+[0.,0.,0.,0.,0.]
 # Robust pyramid coarse fit. The collar and hem constrain scale, while
 # excluding the free strip and the much faster tip to the right.
 def value(xx,yy,scale,reg=0.):
  img=at(xx,yy,scale)
  delta=img[candidate]-source[candidate]
  return float(np.mean(delta*delta/(1.+.36*delta*delta)))+reg
 best=(value(x,y,s),x,y,s)
 for level,step,z in [(0,2.5,.027),(1,1.1,.011),(2,.45,.0048),(3,.19,.0021)]:
  _,hx,hy,hs=best
  for scale in [hs-z,hs,hs+z]:
   for xx in [hx-step,hx,hx+step]:
    for yy in [hy-step,hy,hy+step]:
     penalty=.021*((scale-s)/.035)**2 if n<4906 else .0001*((scale-s)/.035)**2
     p=(value(xx,yy,scale,penalty),xx,yy,scale)
     if p[0]<best[0]:best=p
 loss,x,y,s=best
 box=at(x,y,s)
 def follow(x1,x2,y1,y2,margin=8):
  r=c.matchTemplate(box[y1-margin:y2+margin,x1-margin:x2+margin],source[y1:y2,x1:x2],c.TM_CCOEFF_NORMED)
  _,_,_,(u,t)=c.minMaxLoc(r)
  return [u-margin,t-margin]
 return [x+799,y,s,loss,*follow(62,126,23,80),*follow(79,113,202,246)]
def solve(start,end):
 ref=local(detail(grey(frame(REF))),ORIGIN.tolist()+[1.])
 out=[]
 for n in range(start,end):
  st=approximate(n)
  result=measure(n,ref,st)
  out.append([n,*st,*result])
  if n%12==0:print(n,np.array(result).round(4),flush=True)
 np.savetxt(S/f'boots_{start}.csv',np.array(out),fmt='%.6f',delimiter=',')
def register():
 raw=np.vstack([np.loadtxt(S/f'boots_{i}.csv',delimiter=',') for i in (4895,)])
 rows=[]
 for n in range(4904,5114,6):
  f=raw[n-START,4:7]
  q=local(frame(n),f)
  c.line(q,(96,8),(96,255),(123,102,103),1)
  for y in [33,233]:
   c.line(q,(0,y),(249,y),(98,105,151),1)
  c.putText(q,str(n),(7,67),0,.6,(92,204,241),1,c.LINE_AA)
  rows.append(q)
 rows.extend([np.zeros_like(rows[0])]*(-len(rows)%6))
 save(S/'stance.jpg',np.vstack([np.hstack(rows[i:i+6]) for i in range(0,len(rows),6)]))
if __name__=='__main__':
 if not sys.argv[1:]:solve(START,END)
 register()
