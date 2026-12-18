"""Bake only auxiliary alpha and effect maps used by Blender. No picture track is embedded."""
from .layers import Stack
from .source import *
def burn():
 from S02.verse.player import heat,heat_layer
 from S02.verse.grain import dynamics
 folder=ROOT/'S02'/'optics'
 s=Stack(folder,746,844)
 for n in range(746,845):
  a,ink=heat_layer(n,*heat())
  # Remove invisible pigment in the transparent portion before packing.
  ink[ink[:,:,3]<=1]=0
  box=c.boundingRect(ink[:,:,3])
  x,y,w,h=box
  if w<1 or h<1:continue
  x=max(0,x-3);y=max(0,y-3)
  b=ink[y:y+h+6,x:x+w+6].copy()
  # Quantise invisible grain for the .blend preview; master uses the original floating field.
  b[:,:,:3]=np.round(b[:,:,:3].astype(np.float32)/5.).astype('uint8')*5
  s.still(f'R30_Edge_{n}',b,1,n,n,x=x,y=y)
  if n%6==0:print('Ember',n,flush=True)
 s.dump()
 # An animated dust volume. Blender walks the tile index as the paper rises.
 d,t=dynamics()
 data=np.zeros((16*36,20*82,3),np.uint8)
 for j,tile in enumerate(d):
  r,k=divmod(j,20)
  data[r*36:(r+1)*36,k*82:(k+1)*82]=c.copyMakeBorder(u8(tile*800),1,1,1,1,c.BORDER_REPLICATE)
 save(folder/'grain_mass.png',data)
 rng=np.random.default_rng(881)
 save(folder/'random.png',rng.integers(0,256,(816,1920),dtype=np.uint8))
 np.save(folder/'mass_times.npy',t)
def brush():
 # Each tile is a dry-brush stencil with feathered ends.
 folder=ROOT/'S03/cross'
 a=np.zeros((816*4,1920*4),np.uint8)
 for n in range(1098,1111):
  r,k=divmod(n-1098,4)
  a[816*r:816*(r+1),1920*k:1920*(k+1)]=read(folder/f'brush_{n}.png')
 save(folder/'wipe_atlas.png',a)
def cloth():
 # Forward warp for mesh shape keys. Invert the renderer's pull map.
 from S02.verse.player import mesh,screen,displacement
 m=mesh()
 t=m['t'];samples=[]
 nx,ny=113,167
 Y,X=np.mgrid[0:2816:complex(ny),0:1920:complex(nx)].astype('float32')
 for n in t:
  pos=screen(n)
  y=Y-pos;x=X
  field=displacement(n,m)
  h,w=field.shape[:2]
  xx,yy=x,y
  for i in range(5):
   uv=c.remap(field,(xx+.5)*w/1920-.5,(yy+.5)*h/816-.5,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
   xx=x-uv[:,:,0];yy=y-uv[:,:,1]
  v=unit(np.minimum(1+y/100,1+(816-y)/100))
  samples.append(np.stack([X+(xx-x)*v,Y+(yy-y)*v],axis=-1))
 p=ROOT/'S02/optics';p.mkdir(exist_ok=True,parents=True)
 np.savez_compressed(p/'forward.npz',t=t,p=np.array(samples,dtype=np.float32))
if __name__=='__main__':
 for arg in sys.argv[1:]:{'burn':burn,'brush':brush,'cloth':cloth}[arg]()
