"""Measure focus ramps against stable high-contrast silhouette edges."""
from scan import *
from scipy.optimize import minimize
def lock(p):
 # The early zoom is about a fixed, central pivot.
 rows=np.vstack([[k,*parts(m)[:3]] for k,m in p.items() if 4421<=k<=4447])
 line=np.column_stack([rows[:,1],np.ones(len(rows))])
 reg=np.linalg.lstsq(line,rows[:,2:4],rcond=None)[0]
 print('pivot',reg,flush=True)
 return reg
def refine(base,ref,v,n,seed,radius):
 # In each pair the dark ornaments and orange ink are independently timed.
 # Only a free silhouette region is used to infer optical blur.
 cells=(480,270);factor=4.
 z=area(gray(base),cells).astype(U)
 u=area(gray(v),cells).astype(U)
 x,y=np.meshgrid((np.arange(480)+.5)*factor-.5,(np.arange(270)+.5)*factor-.5)
 mask=(x>63)&(x<1810)&(y>62)&(y<1037)
 if n<4442:
  mask&=~((y>216)&(y<509))
  mask&=~((x>262)&(x<770)&(y>176)&(y<925))
  mask&=~((x>1089)&(x<1680)&(y>171)&(y<941))
 else:
  mask&=((y<262)|(y>829))&((x<802)|(x>1085))
 delta=U(u-blur(u,5.5))
 validmask=U(mask[::2,::2])*fade(abs(delta[::2,::2]),1.4,7.4)
 xx=x[::2,::2];yy=y[::2,::2]
 q=u[::2,::2]
 def residual(params):
  ds,dx,dy,sx,sy=params
  s=seed[0,0]+float(ds)*.001
  m=sr(s,*(seed[:,2]+np.array([dx,dy])-ds*np.array([1.786,.648])))
  iw=chain(ref,inv(m))
  xx0=U((xx*iw[0,0]+iw[0,2]+.5)/factor-.5)
  yy0=U((yy*iw[1,1]+iw[1,2]+.5)/factor-.5)
  bx=max(.22,sx*iw[0,0]/4.)
  by=max(.22,sy*iw[1,1]/4.)
  test=cv.GaussianBlur(z,(0,0),bx,sigmaY=by)
  a=cv.remap(test,xx0,yy0,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  err=(a-blur(a,3.))-(q-blur(q,3.))
  weight=validmask*U((xx0>2.)&(xx0<477)&(yy0>2.)&(yy0<267))
  loss=np.sum((np.sqrt(1.+(err*.24)**2)-1.)*weight)/(weight.sum()+1.)
  return float(loss)+.00003*(dx*dx+dy*dy) + .0001*((min(sx,0.))**2+(min(sy,0.))**2)
 start=np.array([0.,0.,0.,radius[0],radius[1]])
 offsets=np.diag([.6,1.4,2.4,max(.45,radius[0]*.18),max(.45,radius[1]*.18)])
 simplex=np.vstack([start,start+offsets])
 res=minimize(residual,start,method='Nelder-Mead',options={'maxiter':96,'xatol':.02,'fatol':.001,'initial_simplex':simplex})
 ds,dx,dy,sx,sy=res.x
 out=sr(seed[0,0]+ds*.001,*(seed[:,2]+np.array([dx,dy])-ds*np.array([1.786,.648])))
 return out,max(.0,sx),max(.0,sy),res.fun
def build():
 raw=fetch('rail','C')
 poses={int(n):sr(s,x,y) for n,s,x,y,*_ in raw}
 matrix=lock(poses)
 rows=[]
 for anchor,trial in [(4427,{4417:15.,4418:8.,4420:5.,4421:3.,4422:2.1,4423:1.5,4424:1.1}), (4500,{4511:1.,4514:1.,4515:1.,4516:1.,4517:1.,4518:1.5,4519:1.5,4520:3.})]:
  base=frame(anchor)
  for n,v in grab(trial):
   r=trial[n]
   seed=poses[n]
   if n==4417:
    def guess(s):return sr(s,*(np.array([s,1.])@matrix))
    opt=[]
    for s in (.781,.798,.812):
     opt.append(refine(base,poses[anchor],v,n,guess(s),(r,r)))
    result=min(opt,key=lambda q:q[-1])
   else:
    result=refine(base,poses[anchor],v,n,seed,(r,r if n<4475 else r*2.7))
   out,sx,sy,err=result
   rows.append([n,*parts(out)[:3],sx,sy,err])
   print(n,np.round(rows[-1][1:],4),flush=True)
   if n==4417 or n==4520:poses[n]=out
 np.savetxt(str(QA/'focus.csv'),rows,fmt='%.8f',delimiter=',')
 np.savetxt(str(QA/'calibration_C.csv'),[[n,*parts(m)[:3]] for n,m in poses.items()],fmt='%.9f',delimiter=',',header='n,scale,x,y')
if __name__=='__main__':build()
