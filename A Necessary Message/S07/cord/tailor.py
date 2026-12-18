"""Reconstruct a pair of rails, depth and twist along each section of the cord.
The hand-drawn guides use sheet coordinates. Orthographic projection is vertical
in the sheet. Depth is a reconstruction consistent with the visible openings."""
from .rails import *
from scipy.interpolate import CubicSpline
BANK=D/'strips';BANK.mkdir(exist_ok=True)
@functools.lru_cache(1)
def book():
 with np.load(D/'rails.npz') as f:return dict(f)
def timed(n):
 return int(np.searchsorted(book()['time'],n,side='right'))-1
def phase(n):
 # Camera advances by one or two drawings on every new exposure.
 if step(n)==step(n-1):n-=1
 return float(np.interp(n,book()['time'],ticks()))
@functools.lru_cache(1)
def ticks():
 d=book()['offset']
 return np.r_[0.,np.cumsum(np.where(np.diff(d)>10.,2.,1.))]
@functools.lru_cache(None)
def layout(name):
 ax,u,b,w=stations(name)
 if name=='High_Fly':u=u[u>=297.]
 # Offscreen stations extend the final curve. Never clip a strip longitudinally
 # to the edge of the camera before its cross-section is calculated.
 return ax,u
def true_edges(name):
 g=book()[name].astype('float64')
 ax,u=layout(name)
 if name=='High_Fly':
  g=g[:,-len(u):]
  for t,curve in enumerate(g):
   for j in (0,1):
    v=curve[:,j,0]
    k=np.flatnonzero(v>1908)
    if not len(k):continue
    i=k[0]
    # Estimate the tangent over the last 25 pixels inside the gate.
    dx=(v[i]-v[i-9])/(u[i]-u[i-9])
    v[i:]=v[i]+(u[i:]-u[i])*np.clip(dx,.51,1.71)
   curve[:,1,0]=np.maximum(curve[:,0,0]+2.,curve[:,1,0])
 if name=='Gather':
  # When the last upper fold leaves the shot the pendant crosses x=692.
  # It has its own strip and must not be fitted to this one.
  ix=timed(2845);m=u<724.
  g[ix+1:,m,:,:]=g[ix:ix+1,m,:,:]
 if ax=='x':return g[:,:,:,1]
 if ax=='y':return g[:,:,:,0]
 return (g[:,:,:,0]-g[:,:,:,1])*.5
def inter_keys(m,order=1.):
 return list(range(0,m,6))+([] if (m-1)%6==0 else [m-1])
def insert(t,inx,q):
 target=q[inx]
 return PchipInterpolator(t[inx],target,axis=0,extrapolate=False)(t)
def select(name):
 q=true_edges(name)
 t=ticks();ax,u=layout(name)
 keys=inter_keys(len(t))
 # Retain an extra key where two turns approach one another.
 for iteration in range(22):
  test=insert(t,keys,q)
  d=abs(test-q)
  v=np.percentile(d,97.5,axis=(1,2))
  if np.max(v)<.87:break
  keys=sorted(set(keys+[int(np.argmax(v))]))
 return np.array(keys),q
@functools.lru_cache(None)
def motion(name):
 ax,u=layout(name)
 k,data=select(name)
 x=ticks()[k];v=data[k]
 v=PchipInterpolator(x,v,axis=0)
 return v,k
def axis_values(name,n):
 ax,u=layout(name)
 v,k=motion(name)
 a=v(phase(n))
 # A twist can shrink to one pixel. Keep both outer edges visible.
 a[:,1]=np.maximum(a[:,1],a[:,0]+.67)
 return a
def uv(name,n,num=None):
 ax,u=layout(name)
 v=axis_values(name,n)
 if num is not None:
  samples=np.linspace(u[0],u[-1],num)
  v=PchipInterpolator(u,v,axis=0)(samples)
  u=samples
 g=np.broadcast_to(u[:,None],v.shape)
 x,y=to_xy(ax,g,v)
 return np.stack((x,y),-1).astype('float32')
# Depth in sheet pixels relative to a common plane. A full width of 102 px is
# comparable to the broadest part of the lanyard. Bevels finish the creased edges.
FOLDS={
 'Lanyard':(108.,[(350,41),(650,-40),(790,-55),(990,52),(1165,89)],[]),
 'High_Fly':(102.,[(260,-4),(440,36),(490,69),(581,15),(816,-19),(1103,78)],[490]),
 'Low_Fly':(100.,[(126,-70),(303,33),(452,62)],[296]),
 'Gather':(110.,[(686,72),(891,-45),(999,-28),(1140,24),(1220,64),(1410,88),(1610,8),(1919,-48)],[985,1188,1832]),
 'Pendant':(100.,[(1000,21),(1065,-14),(1129,25),(1200,98),(1335,17)],[1072,1120]),
 'Bottom_Loop':(100.,[(241,-40),(320,-31),(400,46),(660,119),(880,38),(991,6)],[317]),
 'Wisp':(92.,[(1300,5),(1422,32),(1545,-18)],[1530])}
def depth3(name,q):
 ax,u=layout(name)
 width,spline,folds=FOLDS[name]
 a=q.mean(1)
 tangent=smoothing(a,3.,axis=0,order=1)
 tangent/=np.maximum(1.e-6,np.linalg.norm(tangent,axis=1))[:,None]
 span=q[:,1]-q[:,0]
 opening=np.abs(tangent[:,0]*span[:,1]-tangent[:,1]*span[:,0])
 twist=np.sqrt(np.maximum(0.,width**2-smoothing(opening,2.)**2))
 # A band moving nearly edge-on changes face at its narrowest part.
 for t in folds:twist*=np.tanh((u-t)/10.)
 z=PchipInterpolator(*np.asarray(spline).T)(u)
 dz=smoothing(twist,2.5)
 h=np.c_[z-.5*dz,z+.5*dz]
 return np.dstack([q,h]).astype('float32')
def save_controls():
 arg={'description':'Sheet coordinate system, 100 pixels per unit. Last coordinate is depth toward camera.','fps':25,'sections':{}}
 for n in STATIONS:
  _,idx=motion(n)
  frames=book()['time'][idx]
  data=np.stack([depth3(n,uv(n,k)) for k in frames])
  np.savez(BANK/(n+'.npz'),frames=frames,p=data)
  arg['sections'][n]=dict(frames=list(map(int,frames)),axis=layout(n)[0],numberOfStations=len(data[0]))
  print(n,'curves',data.shape,flush=True)
 (BANK/'controls.json').write_text(json.dumps(arg,indent=1),encoding='utf8')
def check():
 rows=[]
 for n in book()['time']:
  errs=[]
  for name in STATIONS:
   y=uv(name,n);x=book()[name][timed(n),-len(y):]
   valid=(x[:,:,0]<1898)&(x[:,:,1]>offset(n)+6)&(x[:,:,1]<offset(n)+808)
   if valid.sum():errs.extend(np.linalg.norm(y-x,axis=2)[valid].tolist())
  v=np.percentile(errs,[50,95,99,100])
  rows.append([n,*v])
 a=np.array(rows)
 np.savetxt(Q/'rail_error.csv',a,delimiter=',',fmt='%.4f',header='n,median,q95,q99,worst')
 print('pixel fitting error',np.round(np.percentile(a[:,1:],[50,95,100],axis=0),2))
if __name__=='__main__':save_controls();check()
