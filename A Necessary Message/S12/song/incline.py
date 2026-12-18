"""Measure the extra angular advance during the first blurred exposures."""
from ornament import *
def mapper(off):
 dx,dy,a,s=off;theta=a/8.
 return chain(move(1390.+dx,505.+dy),sr(s/800.,theta=theta),move(-1390.,-505.))
def adjust_curve(n,v):
 g=blur(repeated(),2.8)[::3,::3]
 zone=cv.dilate(np.uint8(g>.1),None,iterations=5)
 y0,x0=np.nonzero(zone)
 x=U(x0*3+LOOP[0]);y=U(y0*3+LOOP[1])
 shade=g[y0,x0]
 wanted=U(mirror(ratio(n,v)))
 def score(args):
  m=U(mapper(args))
  u=(x*m[0,0]+y*m[0,1]+m[0,2]-960.5)*.5
  w=(x*m[1,0]+y*m[1,1]+m[1,2]-.5)*.5
  sensed=cv.remap(wanted,u,w,cv.INTER_LINEAR).ravel()
  return 1.-float((sensed*shade).sum()/np.sqrt(np.sum(sensed*sensed)*np.sum(shade*shade)+.01))
 guess=transform(U([1390.,505.]),mirrorpose(n))
 dx,dy=guess-U([1390.,505.])
 starts=[(dx,dy,0.,mirrorpose(n)[0,0]*800.)]
 if n==4417:starts.extend([(7.,181.,-75.,800.),(1.,179.,-95.,804.)])
 if n==4418:starts.extend([(-8.,76.,-31.,800.),(2.,78.,-42.,804.)])
 if n==4420:starts.append((-3.,43.,-18.,800.))
 best=None
 for start in starts:
  initial=np.asarray(start,float)
  step=np.diag([2.6,2.1,3.,3.1])
  t=minimize(score,initial,method='Nelder-Mead',options=dict(maxiter=88,xatol=.06,fatol=.0001,initial_simplex=np.vstack([initial,initial+step])))
  if best is None or t.fun<best.fun:best=t
 print(n,np.round(best.x,2),round(1.-best.fun,3),'before',round(1.-score(starts[0]),3),flush=True)
 return list(best.x)
def make():
 tests=[4417,4418,4420,4421,4422,4423,4430,4439,4458,4470,4474,4489,4503,4516,4518,4520]
 for n,v in grab(tests):adjust_curve(n,v)
if __name__=='__main__':make()
