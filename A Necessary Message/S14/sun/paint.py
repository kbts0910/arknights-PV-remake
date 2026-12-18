"""Build the six mountain and sky relief paintings in the level view.
No character, airborne streamers or painted sun is allowed in the plates."""
from .geometry import *
def ramp_fill(base,weights):
 a=base.astype('float32')*weights[:,:,None].astype('float32')
 w=weights.astype('float32')
 state=[]
 while min(w.shape)>3:
  state.append((a,w))
  a=c.pyrDown(a);w=c.pyrDown(w)
 v=a/np.maximum(1.e-8,w[:,:,None])
 for m,q in reversed(state):
  v=m+(1.-q)[:,:,None]*c.pyrUp(v,dstsize=(q.shape[1],q.shape[0]))
 return v
def avoid(x,y,z):
 b=rough(x,y)
 f=b&(z[:,:,1]<64.)
 # Wind-swept filament. Only the narrow path of the filament is absent.
 points=np.int32([[978,497],[1014,484],[1033,483],[1052,463],[1065,458],[1077,442]])
 m=np.zeros(x.shape,'uint8')
 c.polylines(m,[(points-[LEFT,TOP]).astype('int32')],False,1,12,c.LINE_AA)
 pp=np.int32([[917,487],[941,477]])
 c.polylines(m,[(pp-[LEFT,TOP]).astype('int32')],False,1,9,c.LINE_AA)
 focus=c.dilate(f.astype('uint8'),np.ones((11,11),'uint8'))>0
 return (focus|(m>0))&(y>=404)
def rough(x,y):
 points=np.int32([(911,390),(1006,389),(1031,454),(1118,443),(1126,543),(1084,584),(1028,594),(1026,649),
                  (892,650),(885,536),(911,477),(879,457),(910,457)])
 b=np.zeros(x.shape,np.uint8)
 c.fillPoly(b,[points-[LEFT,TOP]],1)
 return b>0
def soften(x):return c.GaussianBlur(x,(0,0),1.35)
def registered(x,y,order0,n):
 # Apply the exact camera once per paint date. Depth is interpolated
 # separately per ridge to preserve parallax at the boundaries.
 rho0=np.zeros_like(x)
 for i,(name,_) in enumerate(PARTS[:-1]):
  cover=(order0==i)
  m=rho(name,x,y)
  rho0[cover]=m[cover]
 u,v=project(n,x,y,rho0)
 return c.remap(frame(n),u.astype('float32'),v.astype('float32'),c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
def solar(x,y):
 # Core diameter 39 px in the level shot. Its peripheral glow diffuses into
 # the adjacent peaks, so the larger lobe is placed in front of the ridges.
 r=np.hypot(x-1152.32,(y-409.13)*1.01)
 a=unit(.51*np.exp(-.5*(r/29.)**2)+.11*np.exp(-.5*(r/68.)**2))
 b=unit(.976*(1.-ease(r,10.,26.5)))
 return r,a,b
def capture():
 x,y=np.meshgrid(np.arange(LEFT,LEFT+WIDTH,dtype='float32'),np.arange(TOP,TOP+HIGH,dtype='float32'))
 k=order(x,y)
 layers=[registered(x,y,k,n) for n in (4955,4963,4968,4984,4994)]
 # Reject passing light before sharpening. A slight preference for the middle
 # exposure preserves the grain on both slopes.
 median=np.partition(np.stack(layers),2,axis=0)[2].copy()
 z=median.astype('float32')
 z+=np.clip(layers[2].astype('float32')-z,-5.,5.)*.56
 del layers
 # Draw out an amber reflection near the frame edge.
 nofire=((x>43)&(x<94)&(y>361)&(y<432))
 keep=~avoid(x,y,z)&~nofire
 keep&=(k!=6)&(y<586)&(y>=3)&(x>=0)&(x<1920)
 r,w,disc=solar(x,y)
 fraction=(1.-w)*(1.-disc)
 tint=np.float32([190.,243.,252.])
 centre=np.float32([241.,247.,249.])
 und=(z-(1.-disc[:,:,None])*w[:,:,None]*tint-disc[:,:,None]*centre)/np.maximum(.1,fraction[:,:,None])
 under=unit((r-13.)/13.)
 z=z+(und-z)*under[:,:,None]
 keep&=(r>=25.5)
 z=np.clip(z,12.,250.)
 # Extend the sky into the headroom revealed at the end of the tilt.
 peek=registered(x,y,k,5015).astype('float32')
 yy=ease(y,-5.,26.)[:,:,None]
 z=z*yy+peek*(1.-yy)
 keep|=(y<6.)&(y>-20)&(x>=0)&(x<1920)
 # The narrow cloud break behind the head is inferred from adjacent levels
 # of the same skyline, without pulling the figure into the mountains.
 save(S/'bare.jpg',u8(z*keep[...,None]))
 save(S/'level.png',u8(z))
 save(S/'known.png',np.uint8(keep)*255)
 save(S/'rank.png',k.astype('uint8'))
def mount():
 st=Stack(D,START,END-1)
 z=read(S/'level.png').astype('float32');keep=read(S/'known.png')>0;k=read(S/'rank.png')
 x,y=np.meshgrid(np.arange(LEFT,LEFT+WIDTH,dtype='float32'),np.arange(TOP,TOP+HIGH,dtype='float32'))
 sample=[]
 # Reconstruct the short stretches of occluded pigment. Carry low spatial
 # frequencies between adjacent planes along their common unexposed seam.
 baseline=ramp_fill(z,keep)
 l1,t1=834-LEFT,350-TOP
 cut=np.s_[t1:629-TOP,l1:1188-LEFT]
 portrait=(~keep[cut])&(y[cut]<575.)&(x[cut]<1117.)
 form=portrait.astype('uint8')*255
 known_stone=np.where(keep[cut][...,None],z[cut],baseline[cut])
 stain=c.inpaint(u8(known_stone),form,5.,c.INPAINT_NS)
 ghost=baseline[cut]
 for j in [7.,5.,4.,3.,2.,1.]:
  layer=c.GaussianBlur(ghost,(0,0),j)
  ghost[portrait]=.885*layer[portrait]+.115*stain[portrait]
 refill=ease(x,827.,865.)*(1.-ease(x,1121.,1157.))*ease(y,360.,400.)
 refill*=1.-ease(y,558.,589.)
 refill*=1.-keep
 # The unseen last foothill continues into the boot overlap. Pull colour
 # from the two flanks, following the inclination of the rock strata.
 u=x[cut];v=y[cut]
 a=c.remap(z,u-136.-LEFT,v-TOP-8.,c.INTER_LINEAR)
 b=c.remap(z,u+128.-LEFT,v-TOP-7.,c.INTER_LINEAR)
 amt=ease(u,892.,1057.)[:,:,None]
 val=c.GaussianBlur(a*(1.-amt)+b*amt,(7,7),2.75)
 amount=(ease(v,508.,559.)*ease(563.-v,-17.,0.)*ease(u,891.,928.)*ease(u,1038.,1011.))[:,:,None]
 ghost[:]=ghost+(val-ghost)*amount
 for i,(name,_) in enumerate(PARTS[:-1]):
  exposed=(k==i)&keep
  opacity=field(name,x,y)
  # Out-of-view extensions overlap a few pixels under the next slope.
  # Expand hidden pixels with colour from their nearest visible neighbours.
  core=exposed.copy()
  if i<5:core&=~(c.dilate((k>i).astype('uint8'),np.ones((3,3),'uint8'))>0)
  a=ramp_fill(z,core)
  a+=np.clip(z-a,-12.,12.)*exposed[:,:,None]*.38
  # Texture inside the cloak cutout comes from the flanking ridges.
  y1=np.float32(np.clip(y+12.*np.sin(x/160.),TOP,TOP+HIGH-1)-TOP)
  x1=np.float32(np.clip(1920.-x+(241 if i%2 else -244),LEFT,LEFT+WIDTH-1)-LEFT)
  noisy=z-soften(z)
  extension=c.remap(noisy,x1,y1,c.INTER_LINEAR)
  w=(~core)&(y>230)&(x>818)&(x<1144)
  a+=np.clip(extension,-6.,6.)*w[:,:,None]*.69
  a+=(baseline-a)*refill[:,:,None]
  # Bound the shine of fine amber grain at the light transition.
  window=(np.hypot(x-1152.,y-409.)<22)
  a[window]=np.maximum(a[window],np.float32([74.,170.,229.]))
  
  if i==0:
   opacity[:]=1.
   opacity*=1.-ease(y,610.,660.)
  else:
   opacity*=1.-ease(y,610.,645.)
  if name=='West':opacity*=1.-ease(x,932.,1007.)
  if name=='East':opacity*=ease(x,790.,927.)
  if name=='Low':opacity*=1.-ease(x,992.,1072.)
  matte=u8(255.*opacity)
  art,l,t=local_patch(u8(a),matte)
  add(st,name,art,name,2.+i*.5,l,t)
  sample.append(fit(u8(a*opacity[...,None]),.316))
  print(name,l,t,art.shape,flush=True)
 save(S/'paintings.jpg',np.vstack([np.hstack(sample[j:j+2]) for j in range(0,len(sample),2)]))
 # Separate the broad illuminated veil from the white core.
 r,halo,disc=solar(x,y)
 for i,(label,w,tint) in enumerate([('Fireball',disc,(241,247,249)),('Corona',halo,(190,243,252))]):
  u=np.zeros((*r.shape,3),'uint8');u[:]=tint
  art,l,t=local_patch(u,u8(w*255.))
  add(st,label,art,'Cloud',2.18 if i==0 else 5.06,l,t,spacing=22)
 st.dump('hills.json')
def judge():
 stack=Scene([D/'hills.json'])
 rows=[]
 for n in [4911,4920,4937,4954,4968,4984,4999,5045,5074,5104]:
  v=stack.render(n,terrain)
  q=frame(n)
  save(S/f'ridge_{n}.jpg',v)
  tile=fit(np.hstack([q,v]),.283);rows.append(tile)
  y=int(min(811.,max(0.,project(n,960.,565.,.15)[1])))
  print(n,y,round(float(c.absdiff(v[:y,:800],q[:y,:800]).mean()),3) if y else 0,flush=True)
 for i in [0,5]:save(S/f'vision_{i}.jpg',np.vstack(rows[i:i+5]))
if __name__=='__main__':
 if 'audit' not in sys.argv:
  if 'mount' not in sys.argv:capture()
  mount()
 judge()
