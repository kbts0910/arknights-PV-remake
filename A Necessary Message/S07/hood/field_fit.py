"""Subpixel registration of the independently moving foreground weapon and field."""
from survey import *
# Initial registration windows for the near and far elements at F2482.
PATCHES={
 'wood':(1495,448,80,117,56.,3.,1.121,36),
 'burial':(185,434,111,77,-36.,1.,1.062,25),
 'reed':(1464,612,190,108,124.,78.,1.25,49),
 'straw':(407,637,109,87,-106.,64.,1.26,33),
 'drift':(88,646,253,95,-75.,70.,1.22,30),
 'guard':(1591,535,126,119,221.,87.,1.261,68),
 'point':(1565,416,69,57,187.,-5.,1.272,36)}
def normalized(a):
 return c.GaussianBlur(a[:,:,1].astype('float32'),(5,5),.8)
def match(base,b,q,p):
 x,y,w,h,du,dv,zoom,border=p
 cx=x+w*.5;cy=y+h*.5
 px=cx+q*du;py=cy+q*dv
 sc=1+q*(zoom-1.)
 low=max(0,int(px-border-w*sc/2));top=max(0,int(py-border-h*sc/2))
 high=min(1920,int(px+border+w*sc/2));bottom=min(816,int(py+border+h*sc/2))
 search=b[top:bottom,low:high]
 raw=base[y:y+h,x:x+w]
 best=[-2.,1.,0.,0.]
 for s in np.arange(sc-.12,sc+.13,.02):
  patch=c.resize(raw,None,fx=s,fy=s,interpolation=c.INTER_LINEAR)
  ph,pw=patch.shape
  if search.shape[0]<=ph or search.shape[1]<=pw:continue
  scores=c.matchTemplate(search,patch,c.TM_CCOEFF_NORMED)
  v,u=np.unravel_index(np.argmax(scores),scores.shape)
  z=float(scores[v,u])
  def peak(row):
   a,b,d=row
   return .5*(a-d)/(a-2*b+d) if abs(a-2*b+d)>.00001 else 0.
  dx=peak(scores[v,u-1:u+2]) if 0<u<scores.shape[1]-1 else 0.
  dy=peak(scores[v-1:v+2,u]) if 0<v<scores.shape[0]-1 else 0.
  if z>best[0]:best=[z,s,float(u+dx+low+pw*.5-cx),float(v+dy+top+ph*.5-cy)]
 return best
def calibration():
 ref=normalized(frame(2482))
 rows=[]
 for n,a in active([*range(2482,2549,3),2552,2555,2560,2565,2570,2580,2590,2593]):
  b=normalized(a)
  t=unit((n-2482)/74.)
  q=1.-(1.-t)**1.82
  values=[]
  for name,p in PATCHES.items():values+=match(ref,b,q,p)
  rows.append([n,*values])
  print(n,' '.join('%s %.3f %.2f %.1f %.1f'%(key,*val) for key,val in zip(PATCHES,np.array(values).reshape(-1,4))),flush=True)
 np.savetxt(R/'parallax.csv',rows,delimiter=',',fmt='%.6f')
if __name__=='__main__':calibration()
