"""Fit the engraved ornaments around a common mirror axis."""
from thorn import *
from scipy.optimize import minimize
def mirror(q):
 # Use the dark ink that is best contrasted against white stock.
 r=q[:,:480][:,::-1]
 return np.maximum(q[:,480:],r*.86)
def stencil(index=4460):
 # Five neighbouring impressions recover the long tail even where the
 # horizontal orange swash fully covers a short piece.
 items=[mirror(ratio(n,v,2)) for n,v in grab(range(index-1,index+2))]
 z=np.maximum.reduce(items)
 z[:54]=0.;z[463:]=0.;z[:,:86]=0.;z[:,377:]=0.
 z[70:163,:141]=0.
 return z
def search(map0,guide,guess):
 ys,xs=np.nonzero(guide>.025)
 points=(U(xs)*2.+.5,U(ys)*2.+.5)
 subset=(xs+ys)%3==1
 x,y=[q[subset] for q in points]
 g=U(guide[ys[subset],xs[subset]])
 def score(p):
  ds,dx,dy=p
  s=ds/800.
  u=(x*s+dx-.5)*.5;v=(y*s+dy-.5)*.5
  observed=cv.remap(map0,U(u),U(v),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT).ravel()
  k=np.maximum(0.,observed)
  return 1.-float((g*k).sum()/(np.sqrt(np.sum(k*k)*np.sum(g*g))+.005))
 best=None
 for s,dx,dy in guess:
  start=np.float64([800*s,dx,dy])
  step=np.diag([2.8,2.1,2.7])
  t=minimize(score,start,method='Nelder-Mead',options=dict(maxiter=54,xatol=.08,fatol=.0001,initial_simplex=np.vstack([start,start+step])))
  if best is None or best.fun>t.fun:best=t
 return [best.x[0]/800.,best.x[1],best.x[2],1.-best.fun]
def register():
 guide=stencil()
 rows=[]
 for n,v in grab(samples(range(4417,4521))):
  ex=mirror(ratio(n,v))
  if n==4417:guess=[(s,-39.,y) for s in (1.,1.08,1.14) for y in (94.,121.,153.)]
  elif n==4418:guess=[(s,x,y) for x in (-19.,0.) for s in (1.,1.05,1.1) for y in (39.,8.,-7.)]
  elif n==4470:guess=[(s,-30.,y) for s in (1.1,1.16,1.2) for y in (-16.,-56.,-26.)]
  else:
   s,x,y=rows[-1][1:4]
   guess=[(s,x,y)]
   if n<=4425:guess.extend([(s,x,y-18.),(1.,-.1,2.),(1.,0.,34.)])
  row=[n,*search(ex,guide,guess)];rows.append(row)
  if n%6==0 or n in (4417,4418,4420,4469,4470,4471,4517,4520):print(n,np.round(row[1:],4),flush=True)
 np.savetxt(str(QA/'ornaments.csv'),rows,delimiter=',',fmt='%.7f',header='n,scale,offsetx,offsety,score')
if __name__=='__main__':register()
