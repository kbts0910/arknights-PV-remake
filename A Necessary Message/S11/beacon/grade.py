"""Calibrate the two emulsions on sparse colour pairs, then set exposure by depth."""
from street import *
from camera import edited
from bronze import palace
from burn import ART
from curvefit import NODES
from functools import lru_cache
PAIR=17
LIMIT=255.
GRID=np.arange(256,dtype='float32')
def exposures(k):return ((A1+1,B0-1),(B1+1,C0-1))[k]
def scenes(k,apply=True):
 pair=(palace(0),palace(1)) if k==0 else (palace(1),Scene([ART/'layers.json']))
 return tuple(edited(p) for p in pair) if apply else pair
def matrices(n):
 return R/('tone%d.npz'%n)
def robust_fit(a,b,target,goal):
 # A and B are lists of colour values, unconnected with image location.
 # Reject moving-geometry outliers by robust reweighting.
 h=PAIR
 x=a*((h-1)/LIMIT);y=b*((h-1)/LIMIT)
 xx=np.clip(x.astype('int32'),0,h-2);yy=np.clip(y.astype('int32'),0,h-2)
 dx=x-xx;dy=y-yy
 ix=(xx+h*yy)
 indices=np.stack([ix,ix+1,ix+h,ix+h+1])
 weights=np.stack([(1.-dx)*(1.-dy),dx*(1.-dy),(1.-dx)*dy,dx*dy])
 D=np.clip(target-goal,-75.,75.)
 C=np.zeros_like(D)
 for j in range(4):
  w=weights/(1.+((C[None,:]-D)/(20.-4.*j))**2)
  mass=np.bincount(indices.ravel(),w.ravel(),minlength=h*h).reshape(h,h)
  value=np.bincount(indices.ravel(),(w*D[None,:]).ravel(),minlength=h*h).reshape(h,h)
  table=np.float32(value/(mass+3.4))
  broad=blur(np.float32(value),1.35)/(blur(np.float32(mass),1.35)+1.7)
  p=fade(mass.astype('float32'),0.,28.)
  table=np.float32(table*p+broad*(1.-p))
  C=(weights*table.ravel()[indices]).sum(axis=0)
 return table
@lru_cache(maxsize=2)
def linearise(k):
 return np.float32(knobs()['linearise'][k])
def simple(rate,k,strength):
 a=GRID[None,:];b=GRID[:,None]
 curve=linearise(k)
 x=np.interp(a,NODES,curve);y=np.interp(b,NODES,curve)
 first=(1.-rate)*a+rate*b
 wanted=np.interp(x+rate*(y-x),curve,NODES)
 return np.float32(first+strength*(wanted-first))
def nominal(n,k):
 # Blue is strongly compressed below the old footage's shadow floor.
 return (.38,.74,.57)[k] if n<B0 else (.6,.85,.88)[k]
def correction(values):
 x,y=np.meshgrid(GRID,GRID)
 q=(PAIR-1)/LIMIT
 return c.remap(values,x*q,y*q,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
def tint(a):
 # Saturation and luminance jointly drive the warm shoulder of the print.
 return [a[:,:,1],u8((a[:,:,2].astype('float32')-a[:,:,1])*1.45+44.),
             u8(a[:,:,0].astype('float32')*2.1),u8((a[:,:,1].astype('float32')-a[:,:,0])*1.3+32.)]
@lru_cache(maxsize=1)
def metering_rig():return Rig(1)
def film(n):
 # Warm wall, bronze and the open sky reflect different light. Keep
 # three independent banks of twelve by five broad illumination controls.
 mesh=metering_rig()
 m=mesh.curb(n,1.8)
 b=mesh.bronze(n,2.5)*(1.-m)
 return [m,b,1.-m-b]
def measure(n,error,sample):
 delta=np.clip(error,-55.,55.)
 result=[];models=[]
 for mask in film(n):
  m=mask[sample].copy()
  def cell(a):return c.resize(a,(12,5),interpolation=c.INTER_AREA)
  value=np.zeros_like(error)
  for j in range(3):
   weight=m[:,:,None]/(1.+((delta-value)/(31.-j*7.))**2)
   amount=cell(weight)
   grade=cell(weight*delta)
   grade=blur(grade,.51)/(blur(amount,.51)+.014)
   grade=np.clip(grade,-29.,29.)
   value=c.resize(grade,(error.shape[1],error.shape[0]),interpolation=c.INTER_LINEAR)
  models.append(grade);result.append(value*m[:,:,None])
 return np.stack(models),np.sum(result,axis=0)
def calibrate(k,chosen=None):
 lo,hi=exposures(k);outgoing,incoming=scenes(k,False)
 for n,pic in frames(range(lo,hi+1) if chosen is None else chosen):
  # Decimation leaves about 17k pairs. The 17 by 17 tone response
  # is a function of the two pigment values only.
  sample=np.s_[6::9,7::10]
  a=outgoing.render(n)[sample].copy()
  b=incoming.render(n)[sample].copy()
  t=pic[sample].copy()
  rate=lookup(n)
  model=[];err=[];dis=[]
  for channel in range(3):
   u,v,g=(v[:,:,channel].ravel() for v in (a,b,t))
   table=simple(rate,channel,nominal(n,channel))
   prior=table[v,u]
   surfaces=[]
   for x,y in [(u,v)]+[(i.ravel(),j.ravel()) for i,j in zip(tint(a),tint(b))]:
    d=robust_fit(x.astype('float32'),y.astype('float32'),g.astype('float32'),prior)
    prior+=correction(d)[y,x]
    surfaces.append(d)
   dis.append((g-prior).reshape(a.shape[:2]))
   err.append(np.abs(g-prior).mean())
   model.append(np.stack(surfaces))
  residual=np.stack(dis,axis=-1)
  banks,translated=measure(n,residual,sample)
  np.savez_compressed(matrices(n),curve=np.stack(model),centre=rate,light=banks)
  print('calibrated',n,'MAE sample',np.round(err,3),np.round(np.abs(residual-translated).mean(axis=(0,1)),3),flush=True)
def colour(n,a,b,q):
 setup=knobs();grade=setup['curveStrength']
 curves=np.load(matrices(n))
 v0=float(curves['centre'])
 factor=min(1.,max(0.,q*(1.-q)/(v0*(1.-v0))))
 target=np.empty(a.shape,'float32')
 tones=list(zip(tint(a),tint(b)))
 table=curves['curve']
 for k in range(3):
  f=simple(q,k,nominal(n,k)*grade)
  transfer=f+factor*grade*correction(table[k,0])
  result=transfer[b[:,:,k],a[:,:,k]]
  for pair,d in zip(tones,table[k,1:]):
   x,y=pair
   result+=factor*grade*correction(d)[y,x]
  target[:,:,k]=result
 if 'light' in curves:
  for mask,bank in zip(film(n),curves['light']):
   target+=factor*grade*c.resize(bank,(1920,816),interpolation=c.INTER_LINEAR)*mask[:,:,None]
 return np.clip(target,0.,255.)
def response_frame(n,a,b):
 # Find a scalar transmittance local to each point of the dissolving
 # scene. The chromatic residual lives in the incoming pigment only.
 q=np.clip(lookup(n)*knobs()['exposure'],0.,1.)
 result=colour(n,a,b,q)
 x=a.astype('float32');delta=b.astype('float32')-x
 m=result-x
 bound=np.max(np.maximum(m/np.maximum(1.,255.-x),-m/np.maximum(1.,x)),axis=2)
 t=(np.sum(m*delta,axis=2)+q*561.)/(np.sum(delta**2,axis=2)+561.)
 t=np.maximum(bound,np.clip(t,q-.185,q+.185))
 t=unit(t)
 shift=m/np.maximum(.018,t)[:,:,None]-delta
 return t,shift,result
if __name__=='__main__':
 for k in (0,1):
  if k==1 and not (ART/'layers.json').exists():continue
  calibrate(k)
