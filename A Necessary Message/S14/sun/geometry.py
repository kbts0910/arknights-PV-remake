"""Real-space meshes and pinhole projections for the ridge paintings."""
from .silhouette import *
SHAPE=D/'surfaces';SHAPE.mkdir(exist_ok=True)
@lru_cache(1)
def depth():
 f=np.load(D/'relief.npz')
 return dict(f)
def rho(name,u,v):
 if name=='Bank':
  # The far lip of the glacier is set back from the field under the feet.
  # Estimate the stride in each visible band from the coplanar edge samples.
  return np.interp(u,[-66.,301.,358.,416.,464.,520.,663.,782.,856.,1100.,1305.,1435.,1580.,1624.,1730.,1830.,1990.],
   [.27,.38,.415,.513,.384,.234,.217,.29,.283,.273,.287,.263,.302,.231,.246,.30,.32]).astype('float32')
 p=depth()[name];rows,cols=p.shape
 x=(u-LEFT)*((cols-1.)/WIDTH);y=(v-TOP)*((rows-1.)/HIGH)
 return c.remap(p,x.astype('float32'),y.astype('float32'),c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
def projection(n,name,u,v):
 k=rho(name,u,v)
 return project(n,u,v,k)
def surface(key,nodes,xyz,uv,first=START,last=END-1):
 # Keep the actual vertices as well as projected positions. The ortho
 # version is used to overlay character and print effects on the same
 # timeline as the other two cuts. The depth study uses metric vertices.
 frames=np.arange(first,last+1)
 x,y,z=xyz
 track=[]
 for n in frames:
  tilt,d,h=eye(n)
  vx=x;vy=y-d*RANGE;vz=LENS_Z+h*RANGE/F-z
  cos=1./math.sqrt(1.+(tilt/F)**2)
  sin=-tilt/F*cos
  distance=vy*cos+vz*sin
  u=F*vx/distance+px
  v=F*(vz*cos-vy*sin)/distance+py
  track.append(np.dstack([u,v]).astype('float32'))
 name=SHAPE/(key+'.npz')
 np.savez_compressed(name,vertices=np.dstack(xyz).astype('float32'),uv=np.dstack(uv).astype('float32'),frames=frames,views=np.array(track))
 return name.relative_to(ROOT).as_posix()
def surface_at(key,field_name,l,t,w,h,spacing=32):
 # u and v are texel centres. The four boundary vertices run along the
 # outside of the painting, one half pixel beyond its first/last sample.
 nx=int(np.ceil(w/spacing))+1;ny=int(np.ceil(h/spacing))+1
 u,v=np.meshgrid(np.linspace(0.,1.,nx),np.linspace(0.,1.,ny))
 x=l+u*w-.5;y=t+v*h-.5
 return surface(key,(ny,nx),xyz(x,y,rho(field_name,x,y)),(u,1.-v))
def add(st,name,bgr,group,z,l,t,alpha=1.,spacing=32):
 h,w=bgr.shape[:2]
 path=save(PLATES/f'{name}.png',bgr)
 shape=surface_at(name,group,l,t,w,h,spacing)
 st.still(name,path,z,x=0,y=0,alpha=alpha,mesh='valley',relief=group,source_xy=[l,t],surface=shape)
def local_patch(p,alpha):
 x,y,w,h=c.boundingRect(alpha)
 l=max(0,x-5);t=max(0,y-5)
 m=np.s_[t:y+h+5,l:x+w+5]
 return np.dstack((p[m],alpha[m])),int(l+LEFT),int(t+TOP)
def field_grid(n,key,bounds=(0,0,1920,816),step=8):
 x0,y0,x1,y1=bounds
 cols=int(np.ceil((x1-x0)/step));rows=int(np.ceil((y1-y0)/step))
 x,y=np.meshgrid(np.linspace(x0-.5,x1-.5,cols,endpoint=False)+(x1-x0)/(2.*cols),
                  np.linspace(y0-.5,y1-.5,rows,endpoint=False)+(y1-y0)/(2.*rows))
 # Iterate the inverse depth at a sparse set of ray samples.
 u=x;v=y
 for _ in range(4):
  k=rho(key,u,v)
  u,v=recover_xy(n,x,y,k)
 return u-x,v-y
def window(n,key,ox,oy,w,h,pad=10):
 v=SHAPE/(key+'.npz')
 a=surface_cache(str(v))
 q=a[n-START]
 x,y=np.floor(q.min((0,1))).astype(int)-pad
 u,v=np.ceil(q.max((0,1))).astype(int)+pad
 return tuple(map(int,(max(0,x),max(0,y),min(1920,u),min(816,v))))
@lru_cache(14)
def surface_cache(v):
 with np.load(v) as f:return f['views']
@lru_cache(3)
def grid_uv(w,h):
 x=np.arange(w,dtype='float32')[None,:]
 y=np.arange(h,dtype='float32')[:,None]
 return x,y
def terrain(dst,o,p,n,origin=132):
 tex=textures.get(o['file'])
 h,w=tex.shape[:2]
 x0,y0=o['source_xy']
 x,y,r,b=window(n,o.get('base',o['name']),x0,y0,w,h)
 if b<=y or r<=x:return True
 dim=(r-x,b-y)
 sx,sy=grid_uv(*dim)
 du,dv=field_grid(n,o['relief'],(x,y,r,b),step=8)
 mapx=c.resize(du.astype('float32'),dim,interpolation=c.INTER_CUBIC)+sx+(x-x0)
 mapy=c.resize(dv.astype('float32'),dim,interpolation=c.INTER_CUBIC)+sy+(y-y0)
 # The edge outside a masked painting is real transparency.
 bg=c.BORDER_CONSTANT if tex.shape[2]==4 else c.BORDER_REPLICATE
 card=c.remap(tex,mapx.astype('float32',copy=False),mapy.astype('float32',copy=False),c.INTER_LINEAR,borderMode=bg)
 over(dst[y+132-origin:b+132-origin,x:r],card,p[3])
 return True
