"""Photometric checks on the second fade below the sharp sculpture."""
from curvefit import *
def response(rows):
 return np.float32([np.interp(RANGE,NODES,r) for r in rows]).T
def residual_alpha(z,a,rows):
 k=np.arange(3)
 a0,z0=(response(rows)[p,k] for p in (a[1::3,1::3],z[1::3,1::3]))
 rate=[]
 for width in (2.,4.,7.,14.):
  ex=[];ey=[]
  for v in [a0,z0]:
   smooth=blur(v,width)
   ex.append(c.subtract(smooth[:,2:],smooth[:,:-2]).ravel())
   ey.append(c.subtract(smooth[2:],smooth[:-2]).ravel())
  d,q=(np.concatenate([r,s]) for r,s in zip(ex,ey))
  good=np.abs(d)>(40./width)
  w=q[good]/d[good]
  rate.extend([len(w),*np.percentile(1.-w,[33,50,67]).round(3)])
 return rate
def unmix(z,a,r,rows):
 table=response(rows)
 k=np.arange(3)
 first=table[a,k]
 second=table[z,k]
 desired=first+(second-first)/r
 return u8(np.dstack([np.interp(desired[:,:,k],row,NODES) for k,row in enumerate(rows)]))
def inspect(rows,rate):
 far=palace(1)
 pages=[]
 for n,z in frames(range(B1+1,C0+1)):
  a=far.render(n if n<C0 else n-1)
  print(n,residual_alpha(z,a,rows),flush=True)
  r=rate[n-B1-1] if n<C0 else 1.
  latent=unmix(z,a,r,rows)
  pages.append(fit(latent,.39))
 save(R/'StreetLatent.jpg',np.vstack([np.hstack(pages[i:i+2]) for i in range(0,len(pages),2)]))
if __name__=='__main__':
 q,rows=build()
 calibration=dict(nearFade=q.tolist(),lampFade=[.123,.248,.377,.511,.646,.778,.908],linearise=np.round(rows,4).tolist(),stops=NODES.tolist())
 (R/'response.json').write_text(json.dumps(calibration,indent=2),encoding='utf8')
 inspect(rows,calibration['lampFade'])
