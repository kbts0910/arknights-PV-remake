"""Expose the word groups and scrollwork over the projected birds.
The material is lightened by local pressure. Radius is a continuous
per-patch depth of field curve, independent of the camera transform."""
from .recut import *
@lru_cache(2)
def settings(n):return np.load(KEYS/f"reg_{n}.npy").astype("float32")
@lru_cache(2)
def index_map(tag):
 m=read(FORMS/'labels.png')
 assert m.shape==(H,W)
 return m
def brush(n,under):
 k=settings(n)[:,:,2:]
 day=n>=3712
 lvl=k[:,:,0]
 # Sample the paper around each brush patch. All underpainting comes from
 # the animated horizon and the projected wing meshes.
 if day:
  s=pull(aligned(under,n),settings(n)[:,:,:2],inv=True).astype('float32')
  bg=c.resize(s,(W2,H2),interpolation=c.INTER_AREA)
  bg=c.GaussianBlur(bg,(3,3),.55)
 else:bg=np.full((H2,W2,3),9.,'float32')
 strength=k[:,:,1:4]
 if day:
  density=np.max(strength/np.maximum(bg,35.),axis=2)
  density=unit(density*1.135+.045*unit(density*10.))
  ink=bg-strength/np.maximum(density[:,:,None],.01)
 else:
  density=unit(np.max(strength,axis=2)/238.)
  ink=bg+strength/np.maximum(density[:,:,None],.01)
 density[density<.015]=0.
 ink=np.clip(ink,0.,254.)
 mat=c.resize(np.dstack((ink,density)),(W,H),interpolation=c.INTER_LINEAR)
 a=np.zeros((H,W),'float32')
 brush=inks(prefix(n)+"Plate")
 value=enlarge(lvl)
 # Reflected light in the paper touches the fine lines before the thick
 # stems. Defocus grows strongest in the last seven exposures.
 value*=.87 if n<3712 else (.85+ease(n,3892,3901)*.15)
 for j,im in enumerate(brush):
  if j>np.max(lvl)+1.:break
  q=unit(1.-np.abs(value-j));c.add(a,im*q,a)
 core=unit(a)
 # Add tooth to thin serifs. At the rack focus the fixed grain remains
 # visible, but pigment carried by the edge diffuses.
 dr=unit((core-.04)*4.)*unit((1.-core)*3.)
 rng=np.random.default_rng(631+draw_no(n))
 u=rng.standard_normal(a.shape,'float32')
 v=c.resize(rng.standard_normal((H//2,W//2),'float32'),(W,H),interpolation=c.INTER_CUBIC)
 factor=(.72*u+.47*v)
 if day:
  k=ease(n,3890,3906)
  core=unit(core+dr*(.034+.078*factor)*(1.-k))
  core=unit(core+core*(1.-core)*(.085+.092*k))
  mat[:,:,:3]+=factor[:,:,None]*(2.85-k*.81)
  # A few particles survive inside an otherwise dry hatch.
  mat[:,:,3]*=1.+.047*(1.-k)*factor
 else:
  core=unit(core+dr*(.014+.069*factor))
  shine=unit(value*.33)*unit((1.-core)*1.17)
  mat[:,:,0]+=shine*12.
  mat[:,:,2]-=shine*14.
  mat[:,:,3]=unit(mat[:,:,3]*(1.014+factor*.016))
 mat[:,:,3]=unit(mat[:,:,3]*core)
 return mat
@lru_cache(1)
def const():
 Y,X=np.indices((816,1300),'float32')
 return X,Y
def transform(n):
 u,v=306,0
 w,h=1300,H
 m=index(n);m[:,2]+=m[:,0]*X0-[u,v]
 a,b=c.invertAffineTransform(m)
 x,y=const()
 sx=x*a[0]+y*a[1]+a[2]
 sy=x*b[0]+y*b[1]+b[2]
 control=settings(n)[:,:,:2]
 shift=c.remap(control,(sx+.5)*.125-.5,(sy+.5)*.125-.5,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
 return sx+shift[:,:,0],sy+shift[:,:,1]
def projection(n,under):
 q=brush(n,under)
 # Crop only the transparent margins. Project in premultiplied colour.
 u,v=306,0
 w,h=1300,H
 m=index(n);m[:,2]+=m[:,0]*X0-[u,v]
 q[:,:,:3]*=q[:,:,3,None]
 sx,sy=transform(n)
 z=c.remap(q,sx,sy,c.INTER_CUBIC,borderMode=c.BORDER_CONSTANT)
 z[:,:,3]=unit(z[:,:,3])
 z[:,:,:3]/=np.maximum(z[:,:,3,None],.003)
 z[:,:,3]*=255.
 return u,v,u8(z)
def preview(n):
 a=foreground(n)
 ref=frame(n)
 x,y,m=projection(n,a)
 q=a.copy()
 over(q[y:y+m.shape[0],x:x+m.shape[1]],m)
 err=c.absdiff(q,ref)
 actual=np.max(c.absdiff(ref,a),axis=2)>38
 est=np.max(c.absdiff(q,a),axis=2)>38
 hot=actual|est
 print(n,round(err.mean(),2),round(err[hot].mean(),2) if hot.any() else '-',int(actual.sum()),int(est.sum()),int((actual&est).sum()),flush=True)
 save(Q/f'type3_{n}.jpg',np.vstack([ref,q]))
 save(Q/f'error_{n}.jpg',u8(err.astype('float32')*3.))
 save(Q/f'letter_{n}.jpg',q)
 if n in [3688,3691,3699,3710,3712,3839,3857,3894,3907]:
  save(Q/f'loupe3_{n}.jpg',np.vstack([ref[86:467,677:1327],q[86:467,677:1327]]))
if __name__=='__main__':
 ns=list(map(int,sys.argv[1:]))
 for n in ns or [3685,3686,3688,3689,3691,3699,3706,3710,3712,3725,3748,3773,3801,3839,3857,3875,3886,3890,3894,3901,3906,3911]:preview(n)
