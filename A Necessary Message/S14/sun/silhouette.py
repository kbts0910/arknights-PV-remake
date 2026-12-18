"""Tracing and occlusion masks for the seven levels of the valley."""
from .rig import *
from scipy.ndimage import map_coordinates
PLATES=A/'range'
PLATES.mkdir(exist_ok=True)
LEFT=-60;TOP=-62;WIDTH=2040;HIGH=774
def fade(p,lo,hi):
 return unit((p-lo)/(hi-lo))
def contour(q,r,name):
 # Search only across the normal to each rough silhouette. A compact
 # dynamic path preserves isolated rocks and avoids cutting passing light.
 axis,height=np.asarray(r).T
 x=np.arange(int(axis[0]),int(axis[-1])+1)
 y=np.interp(x,axis,height)
 temp=q.astype('float32')
 im=c.GaussianBlur(temp,(3,3),.58)
 shade=im[:,:,0]*.1+im[:,:,1]*.28+im[:,:,2]*.62
 # Search for the upper lip of cooler pigments in the ridges.
 v=np.arange(-17.,18.,1.)
 cost=np.zeros((len(x),len(v)))
 x0=c.GaussianBlur(shade,(0,0),1.43)
 for sm,step,fac in [(x0,3,.4),(shade,1.15,1.)]:
  a=map_coordinates(sm,(y[:,None]+v-step,np.tile(x[:,None],(1,len(v)))),order=1,mode='nearest')
  b=map_coordinates(sm,(y[:,None]+v+step,np.tile(x[:,None],(1,len(v)))),order=1,mode='nearest')
  strength=(a-b)/max(1.,step)
  # The front face of the upper ice picks up a little more blue.
  if name=='Snow':strength=np.abs(strength)
  cost-=fac*np.clip(strength,-7,34)
 cost[(x>890)&(x<1085)&(y>415)]=0.
 cost[(x<=3)|(x>1910)]=0.
 wide=(name in ('Low','East'))
 cost+=.038*v[None,:]**2 if wide else .062*v[None,:]**2
 jumps=v[:,None]-v[None,:]
 pen=np.abs(jumps)*.69+(jumps**2)*.31
 backstep=np.zeros_like(cost,dtype='int16')
 value=cost[0]
 for i in range(1,len(x)):
  allcost=pen+value[None,:]
  backstep[i]=allcost.argmin(1)
  value=cost[i]+allcost.min(1)
 idx=np.zeros(len(x),int);idx[-1]=value.argmin()
 for i in range(len(x)-1,0,-1):idx[i-1]=backstep[i,idx[i]]
 y=gaussian_filter1d(y+v[idx],.74)
 return np.array([x,y]).T
def outline():
 q=frame(REF).copy()
 out={};sketch=q.copy()
 for i,(name,r) in enumerate(PARTS):
  if r is None:continue
  z=contour(q,r,name)
  out[name]=z.astype('float32')
  c.polylines(sketch,[np.int32(np.rint(z))],False,[(255,255,255),(130,252,155),(251,201,148),(30,195,252),(225,173,228),(245,166,90),(239,220,100)][i],1,c.LINE_AA)
 np.savez_compressed(D/'profiles.npz',**out)
 save(S/'lithograph.jpg',sketch[156:628])
@lru_cache(1)
def master():
 u=np.load(D/'profiles.npz')
 return {k:u[k] for k in u.files}
def confine(name,x):
 # Cut off only after disappearing far below the next masonry level.
 if name=='North':return (x>=412)&(x<=1500)
 if name=='Distant':return (x>=678)&(x<=1236)
 if name=='West':return x<1013
 if name=='East':return x>=725
 if name=='Low':return x<1083
 return np.ones_like(x,bool)
def top(name,x):
 a=master()[name]
 return np.interp(x,a[:,0],a[:,1])
def field(name,x,y):
 if name=='Cloud':return np.ones(x.shape,'float32')
 return (confine(name,x)*ease(y-top(name,x),-1.32,1.26)).astype('float32')
def order(x,y):
 out=np.zeros_like(x,'int16')
 for j,(name,_) in enumerate(PARTS):
  if j:out[(field(name,x,y)>.5)]=j
 return out
def prior(name,x,y):
 if name=='Cloud':return np.full_like(x,.064,dtype='float32')
 if name=='North':return np.full_like(x,.068,dtype='float32')
 if name=='Distant':return np.full_like(x,.071,dtype='float32')
 if name=='West':return .082+.023*ease(y,375.,500.)
 if name=='East':return .119+.029*ease(x,1130.,1750.)+.019*ease(y,350.,540.)
 if name=='Low':return .127+.012*ease(y,402.,550.)
 if name=='Snow':return (y-py)/(TOE-py)
 raise ValueError(name)
def relief():
 points=np.loadtxt(S/'inverse.csv',delimiter=',')
 X,Y,K,C,P=points.T
 ks=np.clip(K,.035,.193)
 z=order(X,Y)
 # Sample projected stone depth on a regular, 16 px reference lattice.
 x,y=np.meshgrid(np.linspace(LEFT,LEFT+WIDTH,129),np.linspace(TOP,TOP+HIGH,49))
 output={}
 sketch=[]
 for i,(name,_) in enumerate(PARTS[:-1]):
  r=prior(name,x,y)
  mask=(z==i)&(C>55000.)&(np.abs(ks-prior(name,X,Y))<(.048 if i>=3 else .028))
  if mask.sum()>16:
   tree=cKDTree(np.c_[X[mask],Y[mask]])
   distance,index=tree.query(np.stack([x,y],-1),k=min(48,int(mask.sum())))
   theta=distance/(93. if i>2 else 188.)
   diff=ks[mask][index]-prior(name,X[mask],Y[mask])[index]
   factor=np.exp(-theta**2*.74)*ease(C[mask][index],50000.,370000.)*(1.-.68*ease(abs(diff),.011,.044))
   r=r+(factor*diff).sum(2)/(2.7+factor.sum(2))
  r=c.GaussianBlur(r.astype('float32'),(0,0),1.05)
  output[name]=r
  print(name,mask.sum(),np.percentile(r,[1,50,99]).round(4))
  sketch.append(c.applyColorMap(u8((c.resize(r,(592,210))-.036)*1500.),c.COLORMAP_VIRIDIS))
 np.savez_compressed(D/'relief.npz',**output)
 save(S/'distance.jpg',np.vstack([np.hstack(sketch[j:j+2]) for j in (0,2,4)]))
if __name__=='__main__':outline();relief()
