"""A mirror in the horizontal snow plane, contact dents and the penumbra.
World dimensions in mm. The dents outlive the lifted foot. No elements of this
pass sample the finished shot or the moving image of the model."""
from .patina import *
WATER=D/'water'
WATER.mkdir(exist_ok=True)
# Work in the central pool, adding a transparent border so off-frame
# projections remain valid while filtering. Overscan above and below the aperture.
X0,Y0,W,H=445,115,1050,770
K=.60
PW,PH=int(W*K),int(H*K)
@functools.lru_cache(1)
def uv():
 y,x=np.indices((PH,PW),np.float32)
 u=x/K+X0;v=y/K+Y0
 mag=(F*np.sin(level)+(v-CY)*C)/PLANE
 return x,y,(u-CX)/mag,(F*C-(v-CY)*np.sin(level))/mag
@functools.lru_cache(1)
def crystal():return read(DICE/'Grain.png').astype(np.float32)/40.-3.2
def structure(n):
 x,y,gx,gy=uv()
 ox,oy,_=camera(n)
 v=(gx*.5+840.+ox*.5).astype('float32')
 u=(gy*.5+490.+oy*.5).astype('float32')
 def noise(du,dv,scale):
  return c.remap(crystal(),(v+dv)*scale,(u+du)*scale,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
 chips=noise(100.,231.,2.36)
 fine=noise(-132.,-104.,5.9)
 r=noise(0.,0.,1.)
 t=noise(397.,-66.,1.38)
 # Refraction across two intersecting systems of irregular, shallow ridges.
 tx=1.4*t+.62*chips+.15*fine
 ty=r*2.9+chips*1.74+fine*.48
 return tx,ty,r,t,chips,fine
def specular(n,side,p,surf):
 x,y,gx,gy=uv()
 tx,ty,r,t,chips,fine=surf
 m=model(bool(side),True)
 v=deform(m,p)
 gap=max(0.,v[:,2].min()+PLANE)
 v[:,2]=-2.*PLANE-v[:,2]
 pts=project(v)
 ink,Z=raster(pts,m.C,m.T,X0,Y0,K,PW,PH)
 a=ink[:,:,3].astype('float32')/255.
 # Diffusion increases with distance from the reflecting plane.
 col=ink[:,:,:3].astype('float32')
 height=unit((((Y0+y/K-CY)/F*C+S)*Z-PLANE)/370.)
 s=height*a
 dm=diffused(a,9.5)
 extent=diffused(s,9.5)/np.maximum(dm,.015)
 edge=unit(.27+1.35*extent+.021*gap)
 ax=(x+tx*(.64+edge*2.31)).astype('float32')
 ay=(y+ty*(.41+edge*1.54)).astype('float32')
 def roughen(a):return c.remap(a,ax,ay,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
 spread=roughen(diffused(a,1.22))
 deep=roughen(dm)
 mid=roughen(diffused(a,4.3))
 strength=.279+.214*ease(p[3],7.,46.)
 melt=.6+.40*np.exp(-gap*.035)
 alpha=(.48*deep+.18*spread+.34*mid)
 alpha+=unit(1.-2.1*edge)*.08*spread
 alpha*=strength*melt*unit(1.06-extent*.85)
 density=unit(.82+.24*r-.113*chips+.126*t+.048*fine)
 alpha=diffused(alpha*density,2.31)
 # Gouache blue toward the camera, violet closer to the foot.
 brightness=diffused(col[:,:,0]*a,5.1)/np.maximum(.05,diffused(a,5.1))
 color=np.array([113.,86.,29.],np.float32)+(roughen(brightness)-72.)[:,:,None]*.32
 color+=unit(.63-edge)[:,:,None]*np.array([-11.,.5,12.])
 return color,alpha
def glaze(acc,col,a):
 a=unit(a)
 acc[:,:,:3]*=(1.-a[:,:,None])
 acc[:,:,:3]+=np.asarray(col,dtype='float32')*a[:,:,None]
 acc[:,:,3]+=a*(1.-acc[:,:,3])
def shadow(n,side,p,surf):
 # Model the penumbra of the boot against the broad sky by sampling lofts.
 _,_,X,Y=uv()
 tx,ty,r,t,chips,fine=surf
 m=model(bool(side),True);P=deform(m,p)
 gap=max(0.,P[:,2].min()+PLANE)
 contact=xyz(p)
 a=np.zeros_like(X)
 for name,k,l in m.parts[:2]:
  pts=P[k:l].reshape(-1,m.count,3)
  centres=pts.mean(1)
  if name.startswith('01'):
   points=[(centres[0],20.,25.)]
  else:
   points=[]
   for j in (6,8,10,12,14):
    v=pts[j]
    points.append((np.array([v[:,0].mean(),v[:,1].mean(),v[:,2].min()]),np.ptp(v[:,0])*.58,42.))
  for pt,w,h in points:
   x,y,z=pt
   depth=max(0.,z+PLANE)
   g=depth*.47
   d=((X-x+4.+tx)/(w+g))**2+((Y-y-13.+ty*2.1)/(h+g))**2
   a=np.maximum(a,unit(1.-d*.33)**3*np.exp(-depth*.019))
 # The broad reflected pool in front of a shoe is visible even during lift.
 occ=diffused(a.astype('float32'),5.7)
 return np.array([110.,80.,29.]),diffused((.33*occ+.25*a)*unit(.87+.063*chips+.046*t),1.41)
def press(n,v,on,angle,surf):
 _,_,X,Y=uv();tx,ty,r,t,chips,fine=surf
 x,y,_=v
 u=X-x+tx*.43+fine*.26;d=Y-y+ty*1.2+fine*.91
 u=u-d*math.tan(math.radians(angle))
 # Two imprints, the narrow heel isolated from the toe. Keep the outer
 # crescent of the snow ridge, broken up into individual brush dabs.
 a=np.sqrt(((u+4.)/(22.+1.6*t))**2+((d-1.)/28.)**2)
 b=np.sqrt(((u+4.)/(59.+1.1*r))**2+((d-143.)/(77.+1.8*chips))**2)
 e=np.minimum(a,b)
 now=step(n)-step(on)
 opacity=unit((now+1.4)*1.29)
 aged=unit((now-19.)/11.)
 shade=(unit((1.23-e)*2.8)*(.76+.12*t+.09*fine)+.24*np.exp(-.62*e*e))*opacity
 shade=diffused(shade.astype('float32'),.91)
 rim=unit(1.-abs(e-1.15)*5.5)
 rim*=unit(.29-.37*u/53.-.21*t-.42*chips+.26*fine)
 rim=diffused(rim,1.31)*opacity
 return shade*(.28+.09*aged),rim*(.35+.21*aged)
def water(n):
 pair=feet(n)
 surf=structure(n)
 out=np.zeros((PH,PW,4),'float32')
 for j in np.argsort(pair[:,2]):
  glaze(out,*specular(n,j,pair[j],surf))
 for j in (0,1):
  glaze(out,*shadow(n,j,pair[j],surf))
 for mark,on,angle in zip(rig()['marks'],(2398,2414,2437,2463),(-2.2,2.35,-1.8,2.1)):
  v=np.array(mark)-camera(n)
  if n<on-1 or v[1]<980:continue
  impression,light=press(n,v,on,angle,surf)
  glaze(out,[110.,79.,29.],impression)
  glaze(out,[194.,202.,188.],light)
 # Make stroke boundaries breathe with the surface and not the camera.
 Y,X=uv()[1],uv()[0]
 out*=unit(np.minimum.reduce([X,Y,PW-1-X,PH-1-Y])/19.)[:,:,None]
 out=diffused(out,1.28)
 out[:,:,:3]/=np.maximum(.0001,out[:,:,3:])
 out[:,:,3]*=255.
 out[out[:,:,3]<.5]=0.
 return u8(out)
def build(frames):
 s=Stack(WATER,2406,2481)
 for n in frames:
  if step(n-1)==step(n):continue
  a=water(n)
  s.still(f'Thaw_{n}',a,35,n,n+int(step(n)==step(n+1)),x=X0,y=Y0,s=1./K)
  if n%5==2:print('water',n,flush=True)
 s.dump()
def look(frames):
 from Studio.layers import draw,textures
 sky=Scene([DICE/'layers.json',D/'thorns/layers.json',WATER/'layers.json'])
 for n in frames:
  bg=sky.render(n)
  for side in np.argsort(feet(n)[:,2]):
   tag=('R_' if side else 'L_')+str(n)
   path=OUTPUT/(tag+'.png')
   if path.exists():
    x,y=map(int,(Q/(tag+'.txt')).read_text().split())
    draw(bg,read(path),(x,y-124,1.,1.,0))
   else:
    m,x,y=boot(n,int(side),1,False)
    draw(bg,m,(x,y-124,1.,1.,0))
  save(Q/f'water_{n}.jpg',np.hstack([sample(n)[252:,536:1376],bg[252:,536:1376]]))
if __name__=='__main__':
 if len(sys.argv)>1:
  frames=list(map(int,sys.argv[1:]));build(frames);look(frames)
 else:build(range(2406,2482))
